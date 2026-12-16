from survey import base,read,save,json
from collections import Counter
from unicodedata import normalize
import sys
control='--without-new-llm' in sys.argv
g=read(base/('control.json' if control else 'graph.json'))
sample=read(base/'sample.json')
def label(i):
    return g['registry'][i]['name'] if isinstance(i,str) and i in g['registry'] else i
def key(row):
    return normalize('NFC',json.dumps(row,ensure_ascii=False)).casefold()
rows=[]
for e in g['edges']:
    k=e['source']
    assert (e['unit'],e['doc'])==(sample[k]['unit'],sample[k]['doc'])
    if e['predicate']=='MEMBER_OF':assert g['registry'][e['object']]['type']=='CATEGORY'
    if e['predicate']=='DEFINED_IN':assert e['object']==k
    if e['predicate']=='HAS_RIGHT':assert g['registry'][e['object']]['type']=='RIGHT'
    rows.append([k,e['predicate'],label(e['subject']),label(e['object'])])
assert len(set(map(key,rows)))==len(rows)
counts=Counter(map(key,rows))
report={}
for name,targets in read(base.parent/'exp09/gold.json').items():
    missing=[]
    for row in targets:
        if counts[key(row)]:counts[key(row)]-=1
        else:missing.append(row)
    report[name]=dict(total=len(targets),hits=len(targets)-len(missing),missing=missing)
    print(name,report[name])
probes={f'D{i}':rel for i,rel in enumerate('MEMBER_OF DEFINED_IN DEFINED_IN DEFINED_IN HAS_RIGHT MEMBER_OF DEFINED_IN DEFINED_IN REQUIRES MEMBER_OF'.split(),1)}
smoke={k:any(r[:2]==[k,p] for r in rows) for k,p in probes.items()}
print(smoke)
print('issues',g['issues'])
save(base/('control-report.json' if control else 'report.json'),dict(checks=report,smoke=smoke,rows=rows))
def member(k):
    row,=[r for r in g['edges'] if r['source']==k and r['predicate']=='MEMBER_OF']
    return row
main,other=member('33.1.a'),member('33.2.c')
assert main['subject']==other['subject']==member('D1')['subject']=='C0001'
assert main['object']!=other['object'] and not main['condition'] and other['condition']
assert member('D6')['subject']=='C0015'
for k in ['19.2','19.3']:
    assert all(r['context']=='exception' for r in g['edges'] if r['source']==k and r['predicate']=='REQUIRES')
assert not any(r['predicate']=='CAUSES' and r['source'].startswith('19.') for r in g['edges'])
print('OK: phạm vi, danh mục, điều kiện, ngoại lệ')
