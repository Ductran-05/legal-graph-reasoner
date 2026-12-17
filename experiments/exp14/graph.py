"""exp14 · Bước 3: dựng concept và lớp 2 theo định dạng exp12/layer2.json.

Biến thể (đều chốt trước khi chạy):
- full: gộp theo LLM, gợi ý đời thường, liên kết LLM đề xuất
- nomerge: chỉ gom theo khoá chuẩn hoá, không gộp theo embedding/LLM
- nohints: như full nhưng bỏ gợi ý đời thường
"""
from common import *
from merge import mentions, clean
from collections import Counter, defaultdict

GENERIC = 0.05   # cụm xuất hiện ở hơn 5% đơn vị BLHS thì không dùng để kích hoạt


def blhs_texts():
    l1 = json.loads((exp / 'exp12/layer1.json').read_text())['units']
    return [' ' + ' '.join(words(v['text'])) + ' ' for v in l1.values() if not v['retired']]


def concepts(merge=True):
    rows, _, _ = mentions()
    seed = {norm(n): cid for cid, (n, t) in load('seed.json').items()}
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x
    if merge:
        for p in load('merge.json')['pairs']:
            if p['decision'] == 'SAME':
                a, b = find(p['a']), find(p['b'])
                if a != b:
                    parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for r in rows:
        groups[find(r['key'])].append(r)
    out = {}
    for root_key, items in groups.items():
        keys = sorted({r['key'] for r in items})
        sid = next((seed[k] for k in keys if k in seed), None)
        cid = sid or 'X' + hashlib.sha256(root_key.encode()).hexdigest()[:8]
        out[cid] = dict(
            name=Counter(r['span'] for r in items).most_common(1)[0][0],
            types=dict(Counter(r['type'] for r in items)),
            seed=bool(sid), terms=keys,
            aliases=sorted({clean(a) for r in items for a in r['aliases']}),
            mentions=[dict(unit=r['unit'], match=r['span'], rel=r['rel'], lines=r['lines']) for r in items])
    return out


def layer2(cs, links, hints=True):
    texts = blhs_texts()
    limit = GENERIC * len(texts)
    freq = lambda p: sum(' ' + ' '.join(words(p)) + ' ' in t for t in texts)
    term_owner = defaultdict(set)
    alias_owner = defaultdict(set)
    for cid, c in cs.items():
        for t in c['terms']:
            term_owner[t].add(cid)
        for a in c['aliases']:
            alias_owner[a].add(cid)
    nodes, dropped = {}, []
    for cid, c in cs.items():
        terms = [t for t in c['terms'] if freq(t) <= limit]
        dropped += [['generic_term', cid, t] for t in c['terms'] if t not in terms]
        hs = []
        if hints:
            for a in c['aliases']:
                if len(a) < 3 or a in c['terms']:
                    continue
                if term_owner[a] - {cid} or len(alias_owner[a]) > 1:
                    dropped.append(['alias_collision', cid, a]); continue
                if freq(a) > limit:
                    dropped.append(['generic_alias', cid, a]); continue
                hs.append(a)
        units = {}
        for m in c['mentions']:
            units.setdefault(m['unit'], dict(unit=m['unit'], match=m['match'], lines=m['lines']))
        if terms or hs:
            nodes[cid] = dict(terms=terms, hints=hs, mentions=list(units.values()))
    ls = [dict(source=a, target=b, relation='related_for_retrieval', status='cần xác nhận')
          for a, b in links if a in nodes and b in nodes and a != b]
    return dict(nodes=nodes, links=ls), dropped


def llm_links():
    p = root / 'raw/relate-v2.json'
    if not p.exists():
        return []
    try:
        data = parse_json(json.loads(p.read_text())['content'])
    except ValueError:
        return []
    return sorted({(d['source'], d['target']) for d in data
                   if isinstance(d, dict) and isinstance(d.get('source'), str) and isinstance(d.get('target'), str)})


if __name__ == '__main__':
    verify()
    full = concepts(True)
    save('concepts.json', full)
    links = llm_links()
    out = {}
    for name, cs, h in (('full', full, True), ('nomerge', concepts(False), True), ('nohints', full, False)):
        g, dropped = layer2(cs, links, h)
        save(f'layer2-{name}.json', g)
        out[name] = dict(nodes=len(g['nodes']), links=len(g['links']), dropped=dropped)
        print(name, len(g['nodes']), 'nodes', len(g['links']), 'links', Counter(d[0] for d in dropped))
    save('graph-report.json', out)
