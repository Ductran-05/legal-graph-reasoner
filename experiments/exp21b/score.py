from infer import *
from statistics import mean
from collections import Counter
import csv
def measure(seq,t):
    pos=[j for j,a in enumerate(seq[:10],1) if 'BLHS:'+a in t]
    return dict(R3=sum(j<=3 for j in pos)/len(t),R5=sum(j<=5 for j in pos)/len(t),
                R10=len(pos)/len(t),MRR10=1/pos[0] if pos else 0,all5=int(sum(j<=5 for j in pos)==len(t)))
def clean(i,a,x,doc):
    unit=str(x.get('unit','')).strip()
    fact=unicodedata.normalize('NFC',str(x.get('fact','')).strip())
    missing=x.get('missing')
    ok=unit in doc[a]
    start=question(i).find(fact) if fact else -1
    return dict(unit=unit if ok else None,level=unit.count('.') if ok else None,
                span=[start,start+len(fact)] if start>=0 else None,
                missing=missing.strip() if isinstance(missing,str) else '',
                linked=ok and start>=0)
def run():
    labels=read('../exp18/b/scores.json')
    old=read('../exp21a/ranks.json')
    proposals={};results={};usage=Counter();checks=Counter();audit=[];targets=[]
    for i,c in cases.items():
        files=sorted((root/'raw').glob(i+'-*.json'))
        for f in files:
            u=read(f)['usage']
            usage.update({k:v for k,v in u.items() if isinstance(v,int)})
        d=next((read(f) for f in files if valid(i,read(f))),None)
        assert d and fingerprint(i,d['model'])==d['sha'],i
        obj=parse(d);rank=list(map(str,obj['rank']))
        doc=docs(i)
        details=[clean(i,a,x,doc) for a,x in zip(rank,obj['details'])]
        proposals[i]=[dict(article=a,**x) for a,x in zip(rank,details)]
        for j,x in enumerate(details):
            a=rank[j]
            checks['total']+=1
            checks['address']+=bool(x['unit'])
            checks['span']+=bool(x['span'])
            checks['linked']+=x['linked']
            checks['missing']+=bool(x['missing'])
            checks['level_'+str(x['level'])]+=1
            audit.append(dict(qid=i,rank=j+1,article=a,unit=x['unit'],span=x['span'],linked=x['linked'],
                missing_proposed=bool(x['missing']),required='BLHS:'+a in c['targets']))
        results[i]={k:old[i][k][:10] for k in ['base','clause','full']}
        results[i]['llm']=rank
        for key in c['targets']:
            targets.append(dict(qid=i,target=key,**{k:next((n for n,a in enumerate(seq,1) if 'BLHS:'+a==key),None)
                                for k,seq in results[i].items()}))
    summary={}
    for mode,group in labels.items():
        ts=group['targets']
        fields={}
        for k in ('base','clause','full','llm'):
            vals={i:measure(results[i][k],t) for i,t in ts.items()}
            s={m:mean(v[m] for v in vals.values()) for m in next(iter(vals.values()))}
            s['n']=len(ts)
            if k=='llm':
                diffs={i:v['R5']-measure(results[i]['clause'],ts[i])['R5'] for i,v in vals.items()}
                rnd=random.Random(21)
                boot=sorted(mean(rnd.choices(list(diffs.values()),k=len(ts))) for _ in range(10000))
                s['delta95']=[boot[250],boot[9749]]
                s['changes']={i:x for i,x in diffs.items() if x}
            else:
                assert abs(s['R5']-read('../exp21a/report.json')[mode][k]['R5'])<1e-8
            fields[k]=s
        summary[mode]=fields
    assert len(results)==31 and len(targets)==50 and len(audit)==155
    for name,rows in [('audit',audit),('targets',targets)]:
        with (root/(name+'.csv')).open('w',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    save('report.json',dict(summary=summary,checks=checks,usage=usage,calls=len(list((root/'raw').glob('*.json')))))
    save('ranks.json',results)
    save('proposals.json',proposals)
    print(summary['all']['llm'],checks,usage)
if __name__=='__main__':run()
