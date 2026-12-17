"""Đánh giá tách biệt tập ứng viên và xếp hạng. Không gọi dịch vụ ngoài."""
from pathlib import Path
import sys,json,csv,hashlib
from statistics import mean
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'exp19'))
from diagnose import R,trace,rank,load,questions,exp

def save(file,obj):
    (root/file).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def build(text):
    res,parts=trace(text)
    b,sb=rank(parts,0,0)
    c,sc=rank(parts,1,0)
    d,sd=rank(parts,1,1)
    assert all(v[:10]==res['top'][k] for k,v in zip('BCD',[b,c,d]))
    direct={a for a,p in parts.items() if 'concept' in p}
    edge={a for a,p in parts.items() if 'relation' in p}
    pools={f'B{k}':b[:k] for k in (10,20,30,50,100)}
    pools['union_C']=list(dict.fromkeys(b[:10]+[a for a in b if a in direct]+sorted(direct-set(b))))
    pools['union_D']=list(dict.fromkeys(pools['union_C']+[a for a in d if a in edge]))
    for k in ['C','D']:
        pools['equal_'+k]=b[:len(pools['union_'+k])]
    ranks=dict(B=b,C=c,D=d)
    for name,pool in pools.items():
        chosen=set(pool)
        for k,order in [('C',c),('D',d)]:
            if k=='C' and name=='union_D':continue
            key=name+'_'+k
            ranks[key]=[a for a in order if a in chosen]
            assert set(ranks[key])==chosen
    assert ranks['union_C_C'][:10]==c[:10]
    assert ranks['union_D_D'][:10]==d[:10]
    return ranks,pools

def recall(seq,t):
    return len({'BLHS:'+a for a in seq}&set(t))/len(t)

def metrics(seq,t):
    return [*(recall(seq[:k],t) for k in (1,3,5,10)),
            next((1/j for j,a in enumerate(seq[:10],1) if 'BLHS:'+a in t),0),
            int(recall(seq[:5],t)==1)]

def run():
    for name in ['lock','labels-lock']:
        for p,h in load('exp17/'+name+'.json').items():
            assert hashlib.sha256((exp/'exp17'/p).read_bytes()).hexdigest()==h
    R.l2=load('exp17/layer2.json')
    rw=load('exp17/rewrite.json')
    prev=load('exp19/paths.json')
    labels=load('exp18/b/scores.json')
    q=questions()
    runs={};rows=[]
    for i,phrases in rw.items():
        r,p=build(' . '.join(phrases) or q[i][1])
        for k in 'BCD':assert r[k][:10]==prev[i]['top'][k]
        runs[i]=dict(ranks=r,pools=p)
    assert set(runs)==set(prev)==set(labels['all']['targets'])
    report={};detail={}
    for mode,group in labels.items():
        ts=group['targets']
        m={};coverage={}
        for name in r:
            values=[metrics(runs[i]['ranks'][name],t) for i,t in ts.items()]
            m[name]=dict(zip(['R1','R3','R5','R10','MRR10','all5'],map(mean,zip(*values))))
            for ref in ('B','D'):
                diffs=[v[2]-recall(runs[i]['ranks'][ref][:5],t) for (i,t),v in zip(ts.items(),values)]
                m[name]['vs_'+ref]=dict(win=sum(x>0 for x in diffs),loss=sum(x<0 for x in diffs),delta=mean(diffs))
        for name in p:
            sets=[runs[i]['pools'][name] for i in ts]
            coverage[name]=dict(size=mean(map(len,sets)),macro=mean(recall(a,t) for a,t in zip(sets,ts.values())),
                hits=sum(len(set(t)&{'BLHS:'+x for x in a}) for a,t in zip(sets,ts.values())))
        report[mode]=dict(n=len(ts),ranking=m,coverage=coverage)
    for name in 'BCD':
        for k,v in load('exp19/summary.json')[name].items():
            assert abs(report['all']['ranking'][name][k]-v)<1e-8
    for i,t in labels['all']['targets'].items():
        ranks,pools=runs[i].values()
        detail[i]=dict(targets=t,top={k:v[:10] for k,v in ranks.items()},union=pools['union_C'],
            delta={k:recall(v[:5],t)-recall(ranks['B'][:5],t) for k,v in ranks.items()})
        for key in t:
            a=key[5:] if key.startswith('BLHS:') else None
            rows.append(dict(qid=i,target=key,**{k:v.index(a)+1 if a in v else None for k,v in ranks.items()}))
    with (root/'targets.csv').open('w',encoding='utf-8-sig') as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
    save('cases.json',detail);save('report.json',report)
    for name in ('B','B10_C','B10_D','C','D','union_C_C'):
        print(name,report['all']['ranking'][name])
    print(report['all']['coverage'])
    print([(i,d['delta']['B10_C']) for i,d in detail.items() if d['delta']['B10_C']])
    print([(x['qid'],x['target'],x['B'],x['union_C_C'],x['union_D_D']) for x in rows if (x['B'] or 0)>10])
if __name__=='__main__':run()
