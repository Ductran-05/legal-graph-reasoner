"""Đối chiếu độc lập từ các tệp đã lưu và tạo bảng kiểm tra."""
from pathlib import Path
import csv,json
from statistics import mean
root=Path(__file__).resolve().parent
def read(p):
    return json.loads((root/p).read_text())
cases=read('cases.json')
report=read('report.json')['all']
prior=read('../exp19/paths.json')
nodes=read('../exp17/layer2.json')['nodes']
rows=list(csv.DictReader((root/'targets.csv').open(encoding='utf-8-sig')))
assert len(cases)==31 and len(rows)==50
out=[]
for i,c in cases.items():
    top=c['top']
    assert set(top['B'])==set(top['B10_C'])==set(top['B10_D'])
    assert len(top['B'])==10
    direct={m['unit'].split('.')[0] for cid in prior[i]['active'] for m in nodes[cid]['mentions']}
    assert set(c['union'])==set(top['B'])|direct
    scores=prior[i]['paths']
    def points(a):
        return sum(scores[a].get(k,{}).get('score',0) for k in ('lex','parent','link','concept'))
    assert list(map(points,top['B10_C']))==sorted(map(points,top['B']),reverse=True)
    t=c['targets']
    def hits(seq):
        return sorted(set(t)&{'BLHS:'+a for a in seq})
    extra=set(hits(c['union']))-set(hits(top['B']))
    missing=set(t)-set(hits(c['union']))
    out.append(dict(qid=i,targets=' '.join(t),size=len(c['union']),added=' '.join(sorted(extra)),
                    missing=' '.join(sorted(missing)),**{k:' '.join(top[k][:5]) for k in ['B','B10_C','D']}))
for method in ['B','B10_C','D']:
    for k in [1,3,5,10]:
        val=mean(sum(bool(r[method]) and int(r[method])<=k for r in rows if r['qid']==i)/len(c['targets']) for i,c in cases.items())
        assert abs(val-report['ranking'][method]['R'+str(k)])<1e-8
for name in ['equal_C','union_C']:
    result=[]
    for i,c in cases.items():
        rr=[r for r in rows if r['qid']==i]
        result.append(sum(int(r['B'] or 999)<=len(c['union']) if name=='equal_C' else bool(r['union_C_C']) for r in rr))
    assert sum(result)==report['coverage'][name]['hits']
    assert abs(mean(n/len(c['targets']) for n,c in zip(result,cases.values()))-report['coverage'][name]['macro'])<1e-8
with (root/'audit.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
print('OK',[(r['qid'],r['added'],r['size']) for r in out if r['added']])
