"""exp14 · Bước 2: kiểm cụm nguồn, gom theo khoá, embedding tìm cặp gần, LLM xét CÙNG/KHÁC.

Gộp chỉ khi LLM trả SAME và hai cụm cùng dấu hiệu phủ định. Gọi API có phí cho bước xét cặp.
"""
from common import *
from prompts import TYPES, RELS, judge_prompt
from extract import responses
from collections import Counter, defaultdict

COSINE = 0.85          # ngưỡng tìm cặp ứng viên, chốt trước khi chạy
MAX_WORDS = 10         # cụm dài hơn coi là mệnh đề, loại
POLARITY = {'không', 'chưa', 'đã', 'được', 'bị'}
BATCH = 30
RETRY_NOTE = '\n\nLưu ý: lần trước trả lời không dùng được. Chỉ trả JSON object, không có chữ nào khác.'


def clean(span):
    return norm(span).strip(' ,.;:“”"()')


def mentions():
    units = load('units.json')
    rows, issues, used = [], [], {}
    for a, (via, data) in sorted(responses().items()):
        used[a] = via
        for u, items in data.items():
            for it in items if isinstance(items, list) else []:
                span = it.get('span') if isinstance(it, dict) else None
                if not isinstance(span, str) or not clean(span):
                    issues.append(['format', u, it]); continue
                key = clean(span)
                if key not in norm(units[u]['text']):
                    issues.append(['not_in_source', u, span]); continue
                if len(key.split()) > MAX_WORDS:
                    issues.append(['clause', u, span]); continue
                t = it.get('type') if it.get('type') in TYPES else 'UNKNOWN'
                r = it.get('rel') if it.get('rel') in RELS else 'MENTIONS'
                al = [x for x in it.get('aliases', []) if isinstance(x, str) and clean(x)]
                rows.append(dict(unit=u, key=key, span=span.strip(), type=t, rel=r, aliases=al,
                                 lines=units[u]['lines']))
    return rows, issues, used


def polarity(key):
    return frozenset(set(key.split()) & POLARITY)


def candidates(keys):
    sys.path.insert(0, str(exp / 'exp04'))
    import os
    os.environ['HF_HUB_OFFLINE'] = '1'
    import numpy as np
    from lookup import encode
    v = np.concatenate([encode(keys[i:i + 16]) for i in range(0, len(keys), 16)])
    sim = v @ v.T
    pairs, blocked = [], []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if sim[i, j] >= COSINE:
                row = [keys[i], keys[j], round(float(sim[i, j]), 4)]
                (pairs if polarity(keys[i]) == polarity(keys[j]) else blocked).append(row)
    return pairs, blocked


def judge(pairs, context):
    decisions = {}
    for n in range(0, len(pairs), BATCH):
        chunk = pairs[n:n + BATCH]
        data = {str(i): [a, b, context[a][:220], context[b][:220]] for i, (a, b, _) in enumerate(chunk, 1)}
        prompt = judge_prompt(data)
        result = None
        for path, text in ((f'raw/judge-v2/{n // BATCH}.json', prompt),
                           (f'raw/judge-v2-retry/{n // BATCH}.json', prompt + RETRY_NOTE)):
            resp = call(path, text, max_tokens=2000)
            try:
                result = parse_json(resp['content']) if resp['finish'] == 'stop' else None
            except ValueError:
                result = None
            if isinstance(result, dict):
                break
        for i, (a, b, s) in enumerate(chunk, 1):
            d = result.get(str(i)) if isinstance(result, dict) else None
            decisions[a + ' || ' + b] = dict(a=a, b=b, cosine=s, decision=d if d in ('SAME', 'DIFFERENT', 'UNSURE') else 'MISSING')
    return decisions


if __name__ == '__main__':
    verify()
    units = load('units.json')
    rows, issues, used = mentions()
    keys = sorted({r['key'] for r in rows})
    context = {}
    for r in rows:
        context.setdefault(r['key'], units[r['unit']]['text'])
    pairs, blocked = candidates(keys)
    decisions = judge(pairs, context)
    save('merge.json', dict(responses=used, keys=len(keys), mentions=len(rows), issues=issues,
                            pairs=list(decisions.values()), blocked=blocked))
    print('mentions', len(rows), 'keys', len(keys), 'issues', Counter(i[0] for i in issues),
          'pairs', len(pairs), 'blocked', len(blocked),
          Counter(d['decision'] for d in decisions.values()))
