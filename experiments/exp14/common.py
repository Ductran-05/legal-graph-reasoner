"""exp14 · Hàm dùng chung. Code thực nghiệm, không phải code sản phẩm."""
from pathlib import Path
import json, re, sys, time, hashlib, unicodedata

root = Path(__file__).resolve().parent
exp = root.parent
sys.path.insert(0, str(exp / 'exp12'))


def load(p):
    return json.loads((root / p).read_text())


def save(p, obj):
    path = root / p
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()


# Kiểu bỏ dấu cũ và mới: "xoá" và "xóa" phải về cùng một khoá.
TONE = {'oá': 'óa', 'oà': 'òa', 'oả': 'ỏa', 'oã': 'õa', 'oạ': 'ọa',
        'oé': 'óe', 'oè': 'òe', 'oẻ': 'ỏe', 'oẽ': 'õe', 'oẹ': 'ọe',
        'uý': 'úy', 'uỳ': 'ùy', 'uỷ': 'ủy', 'uỹ': 'ũy', 'uỵ': 'ụy'}


TONE_RE = re.compile('(' + '|'.join(TONE) + r')(?![^\W\d_])')


def norm(s):
    """NFC, chữ thường, gộp khoảng trắng. Đổi kiểu bỏ dấu cũ sang mới chỉ khi nguyên âm
    đứng cuối âm tiết ("xoá" → "xóa"), không đổi "đoạn", "đoạt" (v2, sửa lỗi của v1)."""
    s = ' '.join(unicodedata.normalize('NFC', str(s)).casefold().split())
    return TONE_RE.sub(lambda m: TONE[m[1]], s)


def words(s):
    return re.findall(r'[^\W_]+', norm(s))


def verify():
    for p, h in load('lock.json').items():
        assert digest(p) == h, 'Đã thay đổi sau khi khoá: ' + p


def parse_json(content):
    t = content.strip()
    blocks = re.findall(r'```(?:json)?\s*(.*?)```', t, re.S)
    if len(blocks) == 1:
        t = blocks[0]
    start = min([i for i in (t.find('{'), t.find('[')) if i >= 0], default=0)
    return json.loads(t[start:])


def call(path, prompt, max_tokens=6000):
    """Gọi API có phí. Không gọi lại nếu đã có tệp phản hồi."""
    path = root / path
    if path.exists():
        return json.loads(path.read_text())
    import requests
    env = dict(l.split('=', 1) for l in (exp.parent / '.env').read_text().splitlines()
               if l.startswith('TROLLLLM_'))
    clean = lambda v: v.strip().strip('"').strip("'")
    start = time.monotonic()
    r = requests.post(clean(env['TROLLLLM_BASE_URL']) + '/chat/completions',
                      headers={'Authorization': 'Bearer ' + clean(env['TROLLLLM_API_KEY'])},
                      json=dict(model='gpt-6-luna', messages=[dict(role='user', content=prompt)],
                                reasoning_effort='minimal', max_tokens=max_tokens),
                      timeout=240, allow_redirects=False)
    r.raise_for_status()
    d = r.json()
    c = d['choices'][0]
    out = dict(model=d.get('model'), seconds=round(time.monotonic() - start, 1),
               prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
               finish=c['finish_reason'], usage=d.get('usage'), content=c['message']['content'])
    save(path.relative_to(root), out)
    return out
