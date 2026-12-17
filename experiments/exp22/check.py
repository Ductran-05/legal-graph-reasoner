from build import verify,labels,scope
from cohort import *
from statistics import mean
import csv
verify()
assert cohort==read('cohort.json')
assert labels()==read('labels.json')
report=read('report.json')
summary=report['summary']
pools=read('pools.json')
ranked=read('ranks.json')
assert set(ids)==set(pools)==set(ranked)
rows=list(csv.DictReader((root/'audit.csv').open(encoding='utf-8-sig')))
ts={i:set(v['consensus']) for i,v in labels().items() if v['consensus']}
assert set(ts)==set(r['qid'] for r in rows)
assert sum(map(len,ts.values()))==len(rows)
for i,p in pools.items():
    b=set(p['B10']);u=set(p['union']);e=set(p['equal'])
    assert len(b)==10 and b<=u and b<=e and len(u)==len(e)
    assert (u-b)<=scope
    for k in ('union','B10','equal'):
        for method in ['full','clause']:
            seq=ranked[i][k+'_'+method]
            assert len(seq)==len(p[k]) and set(seq)==set(p[k])
    assert len(set(ranked[i]['llm']))==10 and set(ranked[i]['llm'])<=u
    if i in report['fallback']:assert ranked[i]['llm']==ranked[i]['union_clause'][:10]
for group,s in summary.items():
    if group in ('outside','covered'):
        targets={i:t for i,t in ts.items() if bool(t&scope)==(group=='covered')}
    else:
        targets={i:set(v[group]) for i,v in labels().items() if v[group]}
    assert len(targets)==s['n']
    for k,m in s['scores'].items():
        for cut in (3,5,10):
            actual=mean(len(t&set(ranked[i][k][:cut]))/len(t) for i,t in targets.items())
            assert abs(actual-m['R'+str(cut)])<1e-9
    for k,v in s['coverage'].items():
        assert abs(mean(len(t&set(pools[i][k]))/len(t) for i,t in targets.items())-v)<1e-9
for r in rows:
    i=r['qid'];a=r['target'];assert a in ts[i]
    for k,seq in ranked[i].items():
        assert r[k]==(str(seq.index(a)+1) if a in seq else '')
print('OK',len(ids),len(ts),len(rows),len(report['fallback']))
for k,s in summary.items():
    print(k,s['n'],s['targets'],[round(100*v,1) for v in s['coverage'].values()],
          [round(100*m['R5'],1) for m in s['scores'].values()])
for k,v in report['pairs'].items():print(k,round(100*v['mean'],2),[round(100*x,2) for x in v['ci']],len(v['changes']))
