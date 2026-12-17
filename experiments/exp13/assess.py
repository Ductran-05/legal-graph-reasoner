from extra import *
from collections import defaultdict,Counter
def response(job,again=True):
    name,keys,*_=job
    for folder in (['retry','raw'] if again else ['raw']):
        try:
            out=content(folder+'/'+name+'.json')
            if set(out)<=set(keys):return out
        except (ValueError,FileNotFoundError):pass
    return {}
def probes():
    nn=load('neighbors.json')
    inputs=load('input.json')
    predictions={}
    for i,(t,c) in inputs.items():
        best=nn[i][0]
        predictions[i]=dict(exact=resolve(t,c),nearest=best[0],threshold=resolve(t,c) if exact(t) else best[0] if best[1]>=.85 else 'NEW')
    for job in list(jobs())[:4]:
        for mode,again in [('luna_first',False),('luna_retry',True)]:
            out=response(job,again)
            for i in job[1]:
                decision=out.get(i)
                predictions[i][mode]=decision if isinstance(decision,str) and decision in set(dict(nn[i]))|{'NEW','AMBIGUOUS'} else 'FAILED'
    for i,(t,c) in inputs.items():
        predictions[i]['hybrid']=resolve(t,c) if exact(t) else predictions[i]['luna_retry']
    gold=load('gold.json')
    report={}
    for method in predictions['0']:
        ok=Counter(); wrong=[];false_links=[];links=0
        for i,(group,wanted) in gold.items():
            got=predictions[i][method]
            if got in reg:links+=1
            if got==wanted:ok[group]+=1
            else:
                wrong.append(i)
                if got in reg:false_links.append(i)
        report[method]=dict(correct=sum(ok.values()),by_group=ok,wrong=wrong,links=links,false_links=false_links)
    report['top5']=sum(w in dict(nn[i]) for i,(_,w) in gold.items() if w in reg)
    save('predictions.json',predictions)
    save('scores.json',report)
    for k,v in report.items():print(k,(v['correct'],len(v['false_links']),v['by_group']) if k!='top5' else v)
    labels={}
    for job in additional():labels.update(response(job))
    comparisons={i:dict(expected=target,pred=labels.get(i,'FAILED'),cosine=float(cos)) for i,a,b,cos,target,*_ in pairs()}
    save('hard.json',comparisons)
    print('hard',Counter(v['pred'] for v in comparisons.values() if v['expected']=='KEEP_SEPARATE'))
if __name__=='__main__':
    verify()
    probes()
