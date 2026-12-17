from embed import *
import csv
from statistics import mean
ranks=read('ranks.json')
s=read('report.json')['all']
with (root/'targets.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert len(cases)==len(ranks)==31 and len(rows)==50
for k,stats in s.items():
    for cut in (3,5,10):
        values=[]
        for i,c in cases.items():
            order=ranks[i][k]
            assert len(order)==len(set(order)) and set(order)<=set(c['union'])
            if k!='base':assert set(order)==set(c['union'])
            rr=[r for r in rows if r['qid']==i]
            assert len(rr)==len(c['targets'])
            hits=sum(0<int(r[k] or 999)<=cut for r in rr)
            assert hits==len(set(c['targets'])&{'BLHS:'+a for a in order[:cut]})
            values.append(hits/len(rr))
        assert abs(mean(values)-stats['R'+str(cut)])<1e-8
new=[r for r in rows if r['base'] and int(r['B'] or 999)>10]
assert len(new)==3
for row in new:print(row)
print('OK')
