from pathlib import Path
import json,re,unicodedata,subprocess
base=Path(__file__).resolve().parent
g=json.loads((base/'graph.json').read_text())
N,U,T=g['nodes'],g['units'],g['triples']
def get(src,p=None):
    return [x['object'] for x in T if x['source']==src and (not p or x['predicate']==p)]
def values(u,measure):
    return [(N[x['object']]['lower'],N[x['object']]['upper'],N[x['object']]['upper_closed']) for x in T if x['source']==u and x.get('metric')==measure]
doc,=(base.parents[1]/'assets').glob('*/1. *.docx')
lines=unicodedata.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(doc)]).decode()).split('\n')
assert len(U)==44 and all(lines[v['line']-1].strip()==v['text'] for v in U.values())
assert len({x['id'] for x in T})==len(T)
assert set(N)=={x[k] for x in T for k in ['subject','object']}
spec={'THUOC':'UNIT UNIT','DAN_CHIEU':'UNIT UNIT','DESCRIBES':'UNIT EVENT','HAS_ACTOR':'EVENT PERSON','HAS_ACTION':'EVENT ACTION','HAS_METHOD':'EVENT METHOD','HAS_CHARACTERISTIC':'EVENT CHARACTERISTIC','HAS_STATE':'PERSON/OBJECT STATE','BEFORE':'EVENT EVENT','HAS_OBJECT':'EVENT OBJECT/PERSON','HAS_PURPOSE':'EVENT PURPOSE','HAS_SANCTION':'UNIT SANCTION','HAS_TIME':'SANCTION TIME','CAUSES':'EVENT CONSEQUENCE','HAS_VALUE':'SANCTION/OBJECT QUANTITY','OWNS':'PERSON OBJECT'}
for x in T:
    u=x['source'];a,b=N[x['subject']],N[x['object']];p=x['predicate']
    for n in [a,b]:
        if n['kind']=='local':assert n['scope'].split('.')[0]==u.split('.')[0]
    if p in spec:
        d,r=spec[p].split();assert a['type'] in d.split('/') and b['type'] in r.split('/')
    elif p=='INSTANCE_OF':assert a['type']==b['type'] and a['kind']=='local' and b['kind'] in ('seed','proposal')
    else:assert p in ('MENTIONS','REQUIRES') and a['type']=='UNIT' and b['type']!='UNIT'
    if U[u]['retired']:assert p=='THUOC'
for a,other,point,method in [('172','174','a','tmp/open'),('174','172','c','tmp/fraud')]:
    assert json.loads((base/(a+'.json')).read_text())==[x for x in T if x['source'].split('.')[0]==a]
    assert set(get(a+'.1','HAS_METHOD')+get(a+'.1','HAS_CHARACTERISTIC'))=={method}
    assert get(a+'.1','HAS_ACTION')==['tmp/take']
    assert set(get(a+'.1.b','DAN_CHIEU'))=={'168','169','170','171','173','175','290',other}
    assert get(a+'.1.b','MENTIONS')==['P-1-'+a]
    assert values(a+'.1','trị giá tài sản')==[(2000000,50000000,False),(None,2000000,False)]
    assert values(a+'.2.'+point,'trị giá tài sản')==[(50000000,200000000,False)]
    assert values(a+'.5','mức phạt tiền')==[(10000000,100000000,True)]
    assert get(a+'.1.a','HAS_OBJECT')==get(a+'.1','HAS_ACTOR')
    assert get(a+'.1.a','BEFORE')==[a+'.1/e']
    assert len(get(a+'.4','HAS_SANCTION'))==(1 if a=='172' else 2)
    assert len(get(a+'.5','HAS_SANCTION'))==(1 if a=='172' else 3)
    for k in '234':
        assert all(not U[v]['retired'] for v in U[a+'.'+k]['one_of'])
assert sum(v['retired'] for v in U.values())==6
print('OK',len(U),len(N),len(T))
for a in ['172','174']:
    for k in ['3','4']:
        assert values(a+'.'+k+'.a','trị giá tài sản')==([(200000000,500000000,False)] if k=='3' else [(500000000,None,False)])
    for k,span in zip('1234',[[6,36],[24,84],[84,180],[144,240]]):
        assert N[a+'.'+k+'/prison-period']['months']==span
    assert U[a+'.1']['branches'][1]['one_of']==[a+'.1.'+p for p in 'abcd']
    def branch(amount):
        matches=[]
        for b in U[a+'.1']['branches']:
            v=N[b['range']]
            if (v['lower'] is None or v['lower']<=amount) and amount<v['upper']:
                matches.append('conditional' if 'one_of' in b else 'range')
        return matches
    assert [branch(v) for v in [1999999,2000000,49999999,50000000]]==[['conditional'],['range'],['range'],[]]
assert get('172.2.c','REQUIRES')==get('174.2.d','REQUIRES')==['tmp/danger']
assert set(get('174.2.đ','HAS_METHOD'))=={'tmp/lợi dụng chức vụ, quyền hạn','tmp/lợi dụng danh nghĩa cơ quan, tổ chức'}
print('OK ranges and scope')
