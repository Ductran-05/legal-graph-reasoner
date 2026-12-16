from extract import read,base,units
import json

graph=read(base/'graph.json')
types=dict(graph['types'])
types.update({i:n['type'] for i,n in graph['registry'].items()})
schema=dict(THUOC=('UNIT','UNIT'),DAN_CHIEU=('UNIT','UNIT'),DESCRIBES=('UNIT','EVENT'),
    HAS_ACTOR=('EVENT','PERSON'),HAS_ACTION=('EVENT','ACTION'),HAS_OBJECT=('EVENT','OBJECT PERSON'),
    OWNS=('PERSON','OBJECT'),HAS_METHOD=('EVENT','METHOD'),HAS_PURPOSE=('EVENT','PURPOSE'),
    HAS_CHARACTERISTIC=('EVENT','CHARACTERISTIC'),HAS_STATE=('PERSON OBJECT','STATE'),
    CAUSES=('EVENT','CONSEQUENCE'),BEFORE=('EVENT','EVENT'),HAS_SANCTION=('UNIT','SANCTION'),
    MENTIONS=('UNIT','LEGAL_CONCEPT ACTION'),REQUIRES=('UNIT','EVENT CHARACTERISTIC STATE METHOD LEGAL_CONCEPT CONSEQUENCE'))
seen=set()
for row in graph['edges']:
    u,s,p,o=row
    assert u in units and json.dumps(row) not in seen,row
    seen.add(json.dumps(row))
    assert not units[u]['retired'] or p=='THUOC',row
    if types[s]=='UNIT':assert s==u,row
    for ref in (s,o):
        if isinstance(ref,str) and '/' in ref and not ref.startswith('draft/'):
            scope=ref.split('/')[0]
            assert scope in (u,u.split('.')[0]+'.1'),row
    if p=='THUOC':assert units[u]['parent']==o
    if p=='INSTANCE_OF':
        assert types[s]==types[o] and o in graph['registry'],row
    elif p in ('HAS_VALUE','HAS_TIME'):
        assert types[s] in (['SANCTION'] if p=='HAS_TIME' else ['SANCTION','OBJECT']),row
        assert len(o)==(2 if p=='HAS_TIME' else 4),row
        assert all(x is None or type(x)==int for x in o[:2]),row
        assert None in o[:2] or o[0]<=o[1],row
        if len(o)==4:assert all(type(x)==bool for x in o[2:])
    else:
        domain,target=schema[p]
        assert types[s] in domain.split() and types[o] in target.split(),row
assert {r[0] for r in graph['edges']}==set(units)
print('OK',len(seen))
from extract import re
for u,v in units.items():
    refs=[o for src,s,p,o in graph['edges'] if src==u and p=='DAN_CHIEU']
    assert all(re.search(r'\b'+re.escape(o)+r'\b',v['text']) for o in refs)
    assert sum(src==u and p=='THUOC' for src,s,p,o in graph['edges'])==int(bool(v['parent']))
assert len(set((n['type'],n['name'].casefold()) for n in graph['registry'].values()))==len(graph['registry'])
print('Đã kiểm nguồn, cấu trúc, ID và kiểu.')
