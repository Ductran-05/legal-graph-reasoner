from embed import *
import csv
from statistics import mean
from random import Random
def measure(order,t):
    hits=[j for j,a in enumerate(order,1) if 'BLHS:'+a in t]
    return dict(R3=sum(j<=3 for j in hits)/len(t),R5=sum(j<=5 for j in hits)/len(t),
                R10=sum(j<=10 for j in hits)/len(t),MRR10=1/hits[0] if hits and hits[0]<=10 else 0,
                all5=int(sum(j<=5 for j in hits)==len(t)))
def run():
    texts,groups=inputs()
    with np.load(root/'vectors.npz') as f:
        assert str(f['sha'])==fingerprint(texts)
        vectors=dict(zip(f['keys'],f['vectors']))
    assert vectors.keys()==texts.keys()
    old=list(csv.DictReader((root/'../exp20/targets.csv').open(encoding='utf-8-sig')))
    labels=read('../exp18/b/scores.json')
    ranks={};details={};rows=[]
    for i,c in cases.items():
        pool=c['union']
        assert len(pool)==len(set(pool)) and c['targets']==labels['all']['targets'][i]
        q=vectors['q/'+i]
        def sim(k):return float(q@vectors[k])
        scores={}
        for a in pool:
            title=sim('title/'+a)
            full=sim('full/'+a)
            best=max(groups[a] or ['title/'+a],key=sim)
            concept=sim('concept/'+a) if 'concept/'+a in texts else None
            scores[a]=dict(title=title,full=full,clause=sim(best),concept=concept,
                mixed=(full+concept)/2 if concept is not None else full,best=best)
        details[i]=scores
        methods=['title','full','clause','concept','mixed']
        orders={k:sorted(pool,key=lambda a:-(scores[a][k] if scores[a][k] is not None else -2)) for k in methods}
        orders['base']=c['top']['union_C_C']
        for k in ['title','full','clause','mixed']:
            # RRF với hai danh sách top 10, cùng trọng số.
            def vote(a):
                return sum(1/(61+v.index(a)) for v in (orders['base'],orders[k][:10]) if a in v)
            orders['rrf_'+k]=sorted(pool,key=vote,reverse=True)
        ranks[i]=orders
        for x in old:
            if x['qid']!=i:continue
            a=x['target'][5:] if x['target'].startswith('BLHS:') else None
            positions={k:v.index(a)+1 if a in v else None for k,v in orders.items() if k!='base'}
            rows.append(dict(qid=i,target=x['target'],B=x['B'],base=x['union_C_C'],**positions))
            assert all((p is not None)==bool(x['union_C_C']) for p in positions.values())
    report={}
    for mode,group in labels.items():
        ts=group['targets']
        report[mode]={}
        for k in orders:
            ms=[measure(ranks[i][k],t) for i,t in ts.items()]
            delta=[v['R5']-measure(ranks[i]['base'],t)['R5'] for (i,t),v in zip(ts.items(),ms)]
            stats={m:mean(v[m] for v in ms) for m in ms[0]}
            stats.update(n=len(ts),wins=sum(d>0 for d in delta),losses=sum(d<0 for d in delta))
            if mode=='all':
                rnd=Random(21)
                boot=sorted(sum(rnd.choices(delta,k=len(delta)))/len(delta) for _ in range(10000))
                stats['delta95']=[boot[250],boot[9749]]
                print(k,*(round(stats[m]*100,1) for m in ('R3','R5','R10','MRR10')),stats['wins'],stats['losses'])
            report[mode][k]=stats
        for m in ms[0]:
            assert abs(report[mode]['base'][m]-read('../exp20/report.json')[mode]['ranking']['union_C_C'][m])<1e-7
    assert len(rows)==50
    with (root/'targets.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    save('report.json',report);save('ranks.json',ranks);save('similarities.json',details)
if __name__=='__main__':run()
