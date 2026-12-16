import json,pathlib
base=pathlib.Path(__file__).resolve().parent
g=json.loads((base.parent/'exp05/graph.json').read_text())
gold=[]
for e in g['triples']:
 s,p,o=map(e.get,['source','predicate','object'])
 if s in '172.1 174.1 172.2.a 174.2.c 172.2.c 174.2.d'.split() and p in 'HAS_ACTION HAS_METHOD HAS_CHARACTERISTIC REQUIRES HAS_VALUE'.split():
  if p=='HAS_VALUE':o=[g['nodes'][o][k] for k in ['lower','upper','lower_closed','upper_closed']]
  gold.append([s,p,o])
print(len(gold))
for f in base.glob('*.json'):
 d=json.loads(f.read_text())
 print(f.name,d['model'],d['finish'],(d['usage'] or {}).get('total_tokens'))
 try:edges=json.loads(d['content'].strip().removeprefix('```json').removesuffix('```'))['edges']
 except Exception:print(str(d['content'])[:70]);continue
 missing=gold.copy()
 for edge in edges:
  if edge in missing:missing.remove(edge)
  else:print('+',edge)
 print(len(gold)-len(missing),'correct of',len(edges),'missing',missing)
 normalized=[]
 for s,p,o in edges:
  if p=='HAS_VALUE' and o[0] is None and o[2] is None:o[2]=False
  normalized.append([s,p,o])
 remaining=gold.copy()
 for edge in normalized:
  if edge in remaining:remaining.remove(edge)
 print('Sau chuẩn hóa',len(gold)-len(remaining))
