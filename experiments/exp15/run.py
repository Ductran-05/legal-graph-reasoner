"""exp15 · LLM viết lại câu hỏi lúc truy vấn, so với lớp 2. Code thực nghiệm.

  python3 run.py lock     khoá mã, prompt và đầu vào (một lần, trước khi gọi API)
  python3 run.py collect  gọi API có phí cho lượt chưa có tệp phản hồi
  python3 run.py score    chấm ngoại tuyến
"""
import sys, re, json, random
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent
exp = root.parent
sys.path.insert(0, str(exp / 'exp14'))
import common as c14          # call, parse_json, save, load dùng thư mục exp14
from common import parse_json, norm
sys.path.insert(0, str(exp / 'exp12'))
import retrieve
from run import metrics
from data import questions
import hashlib

BATCH = 8
REWRITE = """Viết lại câu hỏi để tra cứu Bộ luật Hình sự Việt Nam (BLHS). Mỗi câu hỏi dưới đây do người dân viết. Xử lý ngay dữ liệu.

Với từng câu, viết lại thành danh sách cụm từ tìm kiếm bằng THUẬT NGỮ PHÁP LÝ như trong BLHS: tội danh, hành vi phạm tội, thủ đoạn, tình tiết, khái niệm pháp lý có thể liên quan. Ví dụ: "trộm cắp tài sản", "chưa được xóa án tích", "tình tiết giảm nhẹ", "đồng phạm".

Quy tắc: tối đa 12 cụm mỗi câu. KHÔNG ghi số điều, khoản, điểm. Không trả lời câu hỏi. Không giải thích.

Trả về DUY NHẤT một JSON object: khoá là mã câu, giá trị là mảng cụm từ.

Các câu hỏi:
{items}"""
GUESS = """Tra cứu Bộ luật Hình sự Việt Nam 2015 (sửa đổi, bổ sung). Xử lý ngay dữ liệu. Với từng câu hỏi dưới đây, liệt kê tối đa 5 điều của BLHS cần dùng để trả lời, xếp theo mức liên quan giảm dần. Chỉ ghi số điều của BLHS.

Trả về DUY NHẤT một JSON object: khoá là mã câu, giá trị là mảng số điều dạng chuỗi, ví dụ ["173", "51"]. Không giải thích.

Các câu hỏi:
{items}"""
RETRY = '\n\nLưu ý: lần trước trả lời không dùng được. Chỉ trả JSON object, không có chữ nào khác.'


def load(p):
    return json.loads((root / p).read_text())


def save(p, obj):
    (root / p).parent.mkdir(parents=True, exist_ok=True)
    (root / p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()


def cases():
    q = questions()
    cs = json.loads((exp / 'exp12/cases.json').read_text())
    return {i: dict(group=v['group'], gold=v['gold'], text=v.get('question') or q[i][1]) for i, v in cs.items()}


def batches():
    items = list(cases().items())
    for n in range(0, len(items), BATCH):
        yield n // BATCH, {i: v['text'] for i, v in items[n:n + BATCH]}


def ask(kind, n, data):
    template = REWRITE if kind == 'rewrite' else GUESS
    prompt = template.format(items=json.dumps(data, ensure_ascii=False, indent=0))
    for path, text in ((f'raw/{kind}/{n}.json', prompt), (f'raw/{kind}-retry/{n}.json', prompt + RETRY)):
        p = root / path
        if not p.exists():
            out = c14.call('../exp15/' + path, text, max_tokens=3000)
        else:
            out = json.loads(p.read_text())
        try:
            res = parse_json(out['content']) if out['finish'] == 'stop' else None
        except ValueError:
            res = None
        if isinstance(res, dict):
            return res, path
    return {}, 'failed'


NUM = re.compile(r'\b(điều|khoản|điểm)\s+\d+\w*', re.I)


def answers(kind):
    out, status = {}, {}
    for n, data in batches():
        res, path = ask(kind, n, data)
        status[n] = path
        for i in data:
            v = res.get(i, [])
            v = [str(x) for x in v] if isinstance(v, list) else []
            if kind == 'rewrite':
                v = [NUM.sub('', x).strip() for x in v if NUM.sub('', x).strip()]
            out[i] = v
    return out, status


def boot(d, n=10000, seed=15):
    rnd = random.Random(seed)
    ms = sorted(mean(rnd.choice(d) for _ in d) for _ in range(n))
    return [round(mean(d), 4), round(ms[int(.025 * n)], 4), round(ms[int(.975 * n)], 4)]


def score():
    for p, h in load('lock.json').items():
        assert digest(p) == h, p
    cs = cases()
    rw, s1 = answers('rewrite')
    gs, s2 = answers('guess')
    hand = json.loads((exp / 'exp12/layer2.json').read_text())
    auto = json.loads((exp / 'exp14/layer2-full.json').read_text())
    prev = json.loads((exp / 'exp12/results.json').read_text())
    runs = {}

    def rank(l2, text):
        retrieve.l2 = l2
        return retrieve.rank(text)['top']
    for i, v in cs.items():
        q2 = v['text'] + ' . ' + ' . '.join(rw[i])
        r = dict(
            B=rank(hand, v['text'])['B'],
            hand_D=rank(hand, v['text'])['D'],
            auto_D=rank(auto, v['text'])['D'],
            rewrite_B=rank(hand, q2)['B'],
            rewrite_only_B=rank(hand, ' . '.join(rw[i]) or v['text'])['B'],
            rewrite_hand_D=rank(hand, q2)['D'],
            rewrite_auto_D=rank(auto, q2)['D'],
            guess=[a for a in gs[i] if a in retrieve.articles][:10])
        assert r['B'] == prev[i]['top']['B'] and r['hand_D'] == prev[i]['top']['D']
        runs[i] = dict(group=v['group'], gold=v['gold'], rewrite=rw[i], top=r,
                       metrics={k: metrics(t, set(v['gold'])) for k, t in r.items()})
    names = list(next(iter(runs.values()))['top'])
    summary = {g: {k: {m: round(mean(x['metrics'][k][m] for x in runs.values() if x['group'] == g), 4)
                       for m in ('recall5', 'recall10', 'mrr10')} for k in names}
               for g in ('core', 'general', 'synthetic')}

    def diff(a, b, g='core'):
        return boot([x['metrics'][a]['recall5'] - x['metrics'][b]['recall5'] for x in runs.values() if x['group'] == g])
    ci = {f'{a} − {b} ({g})': diff(a, b, g) for g in ('core', 'general') for a, b in (
        ('rewrite_B', 'B'), ('rewrite_B', 'hand_D'), ('rewrite_B', 'auto_D'),
        ('rewrite_auto_D', 'rewrite_B'), ('rewrite_hand_D', 'rewrite_B'), ('guess', 'B'))}
    raw = [json.loads(p.read_text()) for p in (root / 'raw').rglob('*.json')]
    usage = {}
    for x in raw:
        for k, v in (x.get('usage') or {}).items():
            if isinstance(v, int):
                usage[k] = usage.get(k, 0) + v
    save('results.json', runs)
    save('summary.json', dict(recall=summary, ci95=ci, status=dict(rewrite=s1, guess=s2),
                              api=dict(calls=len(raw), usage=usage)))
    for g, rows in summary.items():
        print(g, {k: rows[k]['recall5'] for k in names})
    for k, v in ci.items():
        print('CI95', k, v)
    print(s1, s2, len(raw), usage)


FILES = ['run.py', '../exp14/common.py', '../exp14/layer2-full.json', '../exp12/retrieve.py',
         '../exp12/cases.json', '../exp12/layer1.json', '../exp12/layer2.json', '../exp12/results.json']

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'lock':
        assert not (root / 'lock.json').exists()
        save('lock.json', {p: digest(p) for p in FILES})
    elif cmd == 'collect':
        for p, h in load('lock.json').items():
            assert digest(p) == h, p
        from concurrent.futures import ThreadPoolExecutor
        jobs = [(k, n, d) for k in ('rewrite', 'guess') for n, d in batches()]
        with ThreadPoolExecutor(3) as pool:
            for (k, n, _), (_, path) in zip(jobs, pool.map(lambda j: ask(*j), jobs)):
                print(k, n, path, flush=True)
    elif cmd == 'score':
        score()
