"""exp14 · Chuẩn bị đầu vào và khoá. Chạy một lần trước khi gọi API."""
from common import *
from collections import Counter

FILES = ['common.py', 'prompts.py', 'prepare.py', 'extract.py', 'merge.py', 'relate.py',
         'graph.py', 'score.py', 'units.json', 'seed.json', 'docfreq.json',
         '../exp12/retrieve.py', '../exp12/cases.json', '../exp12/layer1.json',
         '../exp12/layer2.json', '../exp12/results.json', '../exp13/auto.json']

if __name__ == '__main__':
    assert not (root / 'lock.json').exists(), 'Đã khoá. Không chuẩn bị lại.'
    units = json.loads((exp / 'exp13/review-sources.json').read_text())
    assert len(units) == 240 and len({u.split('.')[0] for u in units}) == 17
    save('units.json', {u: dict(text=v['text'], lines=v['lines']) for u, v in units.items()})
    seed = {c['id']: [c['name'], c['type']] for c in
            json.loads((exp / 'exp04/seed-rc1.json').read_text())['concepts'] if c['id'].startswith('C')}
    assert len(seed) == 24
    save('seed.json', seed)
    # Tần suất cụm từ trên toàn bộ đơn vị BLHS còn hiệu lực, dùng cho quy tắc lọc gợi ý quá chung.
    l1 = json.loads((exp / 'exp12/layer1.json').read_text())['units']
    texts = [' ' + ' '.join(words(v['text'])) + ' ' for v in l1.values() if not v['retired']]
    save('docfreq.json', dict(n=len(texts), texts_sha256=hashlib.sha256('\n'.join(texts).encode()).hexdigest()))
    save('lock.json', {p: digest(p) for p in FILES})
    print('units', len(units), 'seed', len(seed), 'blhs units', len(texts))
