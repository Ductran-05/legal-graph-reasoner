from run import b,g,seed,units,json
from collections import Counter,defaultdict
import unicodedata
raw=json.loads((b/'response.json').read_text())
result=json.loads(raw['content'].strip().removeprefix('```json').removesuffix('```'))
new=result['new']
if isinstance(result['edges'],dict):
 result['edges']=[[u,*edge] for u,rows in result['edges'].items() for edge in rows]
assert all(len(row)==4 for row in result['edges']), 'Thiếu nguồn hoặc thành phần cạnh'
(b/'extracted.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
def key(t,n):return t,unicodedata.normalize('NFC',n).casefold().strip()
known={key(n['type'],n['name']):i for i,n in g['nodes'].items() if n['kind']=='proposal'}
mapping={i:known.get(key(*v),i) for i,v in new.items()}
gold=[]
aliases={}
counts=Counter()
for e in g['triples']:
 u,s,p,o=[e[k] for k in ('source','subject','predicate','object')]
 if p=='HAS_SANCTION':
  counts[u]+=1
  aliases[o]=u+'/s'+str(counts[u])
 n=g['nodes'][o]
 if p=='HAS_VALUE':o=tuple(n[k] for k in ('lower','upper','lower_closed','upper_closed'))
 if p=='HAS_TIME':o=tuple(n['months'])
 gold.append((u,aliases.get(s,s),p,aliases.get(o,o)))
def convert(i):return tuple(i) if isinstance(i,list) else mapping.get(i,i)
pred=[(u,convert(s),p,convert(o)) for u,s,p,o in result['edges']]
a,c=Counter(gold),Counter(pred)
matched=a&c
missing=list((a-c).elements())
extra=list((c-a).elements())
def stats(rows):return dict(Counter(r[2] for r in rows))
sources=defaultdict(set)
for u,s,p,o in result['edges']:
 for obj in (s,o):
  if isinstance(obj,str) and obj in set(seed)|set(new):sources[obj].add(u.split('.')[0])
report=dict(gold=len(gold),predicted=len(pred),matched=sum(matched.values()),sources=len(set(x[0] for x in pred)&set(units)),gold_by_relation=stats(gold),matched_by_relation=stats(matched.elements()),missing=missing,extra=extra,concepts=new,alignment=mapping,shared=[i for i,v in sources.items() if len(v)>1],seed_used=sorted(set(seed)&set(sources)),duplicates=[k for k,v in Counter(key(*n) for n in new.values()).items() if v>1],duplicate_edges=len(pred)-len(c))
print(len(pred),sum(matched.values()),len(new),report['seed_used'],report['shared'])
print({i:new[i] for i,v in mapping.items() if i==v})
cross=[]
for row in pred:
 u,s,p,o=row
 if any(isinstance(v,str) and '/' in v and v.split('/')[0] in units and v.split('.')[0]!=u.split('.')[0] for v in (s,o)):cross.append(row)
bad={x[0] for x in missing+extra}
report.update(cross_article_variables=cross,exact_units=sorted(set(units)-bad),invalid_sources=sorted({x[0] for x in pred}-set(units)),retired_semantics=[r for r in pred if g['units'].get(r[0],{}).get('retired') and r[2]!='THUOC'],seed_collisions=[(i,k) for i,v in new.items() for k,w in seed.items() if key(*v)==key(*w[:2])],unused_new=sorted(set(new)-set(sources)))
(b/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(len(report['exact_units']),cross,report['seed_collisions'])
# Đối chiếu bổ sung cho quy ước ID thực tế của lượt ba.
import re
def local_id(x):
 if not isinstance(x,str):return x
 x=re.sub(r'^N(172|174)-([epqx])$',r'\1.1/\2',x)
 x=re.sub(r'^N(172|174)\.1-past$',r'\1.1.a/past',x)
 x=re.sub(r'^N(172|174)\.1-b-past$',r'\1.1.b/past',x)
 if x in ('N174.5-s2','N174.5-s3'):return x
 if x=='N174.5-s4':return '174.5/s3'
 return re.sub(r'^N(17[24]\.\d)-(s\d)$',r'\1/\2',x)
aligned=[]
for u,s,p,o in pred:
 if p=='HAS_TIME' and isinstance(o,tuple) and o[2:]==(True,True):o=o[:2]
 aligned.append((u,local_id(s),p,local_id(o)))
h=Counter(aligned)
report.update(aligned_matches=sum((a&h).values()),aligned_by_relation=stats((a&h).elements()),aligned_missing=list((a-h).elements()),aligned_extra=list((h-a).elements()))
(b/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report['aligned_matches'],report['aligned_by_relation'])
