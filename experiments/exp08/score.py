from extract import base, read, save, units, unicodedata
from collections import Counter,defaultdict

gold=read(base.parent/'exp05/graph.json')
import sys
out=base/'baseline' if '--baseline' in sys.argv else base
graph=read(out/'graph.json')
def key(n):
    return n['type'],unicodedata.normalize('NFC',n['name']).casefold().strip()
known={key(n):k for k,n in gold['nodes'].items() if n['kind']=='proposal'}
mapping={k:known.get(key(n),k) for k,n in graph['registry'].items() if n['status']=='candidate'}
expected=[]
aliases={}
counts=Counter()
for edge in gold['triples']:
    u,s,p,o=[edge[k] for k in ('source','subject','predicate','object')]
    if p=='HAS_SANCTION':
        counts[u]+=1
        aliases[o]=u+'/s'+str(counts[u])
    n=gold['nodes'][o]
    if p=='HAS_VALUE':o=tuple(n[k] for k in ('lower','upper','lower_closed','upper_closed'))
    if p=='HAS_TIME':o=tuple(n['months'])
    expected.append((u,aliases.get(s,s),p,aliases.get(o,o)))
pred=[]
refs=defaultdict(set)
for u,s,p,o in graph['edges']:
    if isinstance(o,str) and o in graph['registry']:refs[o].add(u)
    pred.append((u,s,p,tuple(o) if isinstance(o,list) else mapping.get(o,o)))
a,c=Counter(expected),Counter(pred)
missing=list((a-c).elements())
extra=list((c-a).elements())
matched=list((a&c).elements())
def stats(rows):
    return dict(Counter(row[2] for row in rows))
shared={k:sorted(v) for k,v in refs.items() if len({u.split('.')[0] for u in v})>1}
bad={r[0] for r in missing+extra}
report=dict(gold=len(expected),predicted=len(pred),matched=len(matched),by_relation=stats(matched),
            predicted_by_relation=stats(pred),gold_by_relation=stats(expected),missing=missing,extra=extra,
            exact_units=sorted(set(units)-bad),shared=shared,mapping=mapping,
            seed_used=sorted(set(refs)-set(mapping)),issues=graph['issues'])
save(out/'report.json',report)
print(len(pred),len(matched),len(shared),len(mapping),len(report['exact_units']),report['seed_used'])
print(report['issues'])
print('Thừa',extra)
print('Thiếu',missing)
