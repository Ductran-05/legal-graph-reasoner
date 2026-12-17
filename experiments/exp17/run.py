"""exp17 · Kiểm thử mù pipeline exp16 (đóng băng) trên Chương XIV BLHS (Điều 123–156).

  python3 run.py label   gán nhãn bằng quy tắc cố định, khoá nhãn (không gọi API, không in câu hỏi)
  python3 run.py lock    khoá mã exp16 đã đóng băng và đầu vào
  python3 run.py build   dựng lớp 2 cho Điều 123–156 và 9 điều phần chung (gọi API có phí)
  python3 run.py rewrite viết lại câu hỏi (gọi API có phí)
  python3 run.py score   chấm ngoại tuyến
"""
import sys, re, json, random, hashlib
from statistics import mean
from pathlib import Path

root = Path(__file__).resolve().parent
EXP = root.parent
sys.path.insert(0, str(EXP / 'exp16'))
import pipeline as P
sys.path.insert(0, str(EXP / 'exp12'))
import retrieve
from run import metrics
from data import questions, mentions

CLUSTER = range(123, 157)
GENERAL = '9 12 17 51 52 53 69 70 71'.split()
OTHER = re.compile(r'tố tụng hình sự|bộ luật dân sự|luật xử lý vi phạm|nghị định|luật đất đai|luật hôn nhân|bộ luật lao động')
FROZEN = ['../exp16/pipeline.py']


def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()


def save(p, obj):
    (root / p).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def load(p):
    return json.loads((root / p).read_text())


def verify(name='lock.json'):
    for p, h in load(name).items():
        assert digest(p) == h, 'Đã thay đổi sau khi khoá: ' + p


def units():
    l1 = json.loads((EXP / 'exp12/layer1.json').read_text())['units']
    keep = {str(a) for a in CLUSTER} | set(GENERAL)
    return {k: dict(text=v['text'], lines=v['lines']) for k, v in l1.items()
            if '/' not in k and k.split('.')[0] in keep and not v['retired']}


def boot(d, n=10000, seed=17):
    rnd = random.Random(seed)
    ms = sorted(mean(rnd.choice(d) for _ in d) for _ in range(n))
    return [round(mean(d), 4), round(ms[int(.025 * n)], 4), round(ms[int(.975 * n)], 4)]


def score():
    verify('labels-lock.json'); verify()
    q = questions()
    cases = load('cases.json')
    rw = load('rewrite.json')
    g = json.loads((root / 'layer2.json').read_text())
    runs = {}
    for i, v in cases.items():
        text = q[i][1]
        q2 = text + ' . ' + ' . '.join(rw[i])
        retrieve.l2 = g
        rb = retrieve.rank(q2)
        a, b = retrieve.rank(text)['top'], rb['top']
        c = retrieve.rank(' . '.join(rw[i]) or text)['top']
        top = dict(B=a['B'], auto_D=a['D'], rewrite_B=b['B'], rewrite_auto_C=b['C'], rewrite_auto_D=b['D'],
                   rewrite_only_B=c['B'], rewrite_only_auto_D=c['D'])
        runs[i] = dict(gold=v['gold'], rewrite=rw[i], top=top, active=sorted({x[1] for x in rb['active'].values()}),
                       metrics={k: metrics(t, set(v['gold'])) for k, t in top.items()})
    names = list(next(iter(runs.values()))['top'])
    summary = {k: {m: round(mean(x['metrics'][k][m] for x in runs.values()), 4) for m in ('recall5', 'recall10', 'mrr10')}
               for k in names}
    d = lambda a, b: boot([x['metrics'][a]['recall5'] - x['metrics'][b]['recall5'] for x in runs.values()])
    ci = {f'{a} − {b}': d(a, b) for a, b in (('auto_D', 'B'), ('rewrite_B', 'B'), ('rewrite_auto_D', 'B'),
                                             ('rewrite_auto_D', 'rewrite_B'), ('rewrite_only_auto_D', 'rewrite_only_B'))}
    save('results.json', runs)
    build = {k: v for k, v in load('build-report.json').items() if not k.endswith('detail') and k not in ('decisions', 'blocked')}
    save('summary.json', dict(n=len(runs), recall=summary, ci95=ci, build=build, api=P.usage(root)))
    for k, v in summary.items():
        print(k, v)
    for k, v in ci.items():
        print('CI95', k, v)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'label':
        from label import label
        label(globals())
    elif cmd == 'lock':
        assert not (root / 'lock.json').exists()
        frozen = json.loads((EXP / 'exp16/lock.json').read_text())
        assert digest('../exp16/pipeline.py') == frozen['pipeline.py'], 'pipeline exp16 khác bản đã khoá'
        save('units.json', units())
        save('lock.json', {p: digest(p) for p in FROZEN + ['units.json', '../exp14/seed.json', '../exp12/retrieve.py']})
    elif cmd == 'build':
        verify('labels-lock.json'); verify()
        g, report = P.build(root, load('units.json'), json.loads((EXP / 'exp14/seed.json').read_text()))
        print(json.dumps(report, ensure_ascii=False))
    elif cmd == 'rewrite':
        verify('labels-lock.json'); verify()
        q = questions()
        rw, status = P.rewrite(root, {i: q[i][1] for i in load('cases.json')})
        save('rewrite.json', rw)
        print(status)
    elif cmd == 'score':
        score()
