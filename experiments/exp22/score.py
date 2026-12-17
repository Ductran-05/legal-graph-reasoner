from build import *
import numpy as np
from statistics import mean
from concurrent.futures import ThreadPoolExecutor
import csv,random
sys.path.insert(0,str(exp/'exp21b'))
import infer as api

def generate():
    verify()
    pools=read('pools.json')
    configure(pools)
    texts,groups=embed.inputs()
    with np.load(root/'vectors.npz') as f:
        assert str(f['sha'])==embed.fingerprint(texts)
        vectors=dict(zip(f['keys'],f['vectors']))
    ranks={};best={}
    for i,p in pools.items():
        sim=lambda k:float(vectors['q/'+i]@vectors[k])
        best[i]={a:{'best':max(groups[a] or ['title/'+a],key=sim)} for a in embed.cases[i]['union']}
        ranks[i]={'B':p['B10'],'C':p['C']}
        for name in ('B10','equal','union'):
            ranks[i][name+'_clause']=sorted(p[name],key=lambda a:-sim(best[i][a]['best']))
            ranks[i][name+'_full']=sorted(p[name],key=lambda a:-sim('full/'+a))
    api.root=root
    api.cases=pools
    api.best=best
    api.question=body
    return ranks,pools

def request(i):
    # Mỗi mã chỉ một yêu cầu, sai cấu trúc thì giữ embedding.
    import requests
    path=f'raw/llm{i}.json'
    if (root/path).exists():return
    env={k:v.strip().strip('"').strip("'") for k,v in (l.split('=',1) for l in (exp.parent/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))}
    model=env['TROLLLLM_MODEL']
    r=requests.post(env['TROLLLLM_BASE_URL'].rstrip('/')+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},
        json=dict(model=model,messages=[dict(role='user',content=api.prompt(i))],max_tokens=2200,temperature=0,reasoning_effort='low',thinking={'type':'disabled'}),timeout=120,allow_redirects=False)
    if r.status_code!=200:raise RuntimeError(r.status_code)
    x=r.json()
    save(path,dict(model=model,sha=api.fingerprint(i,model),usage=x['usage'],content=x['choices'][0]['message']['content']))
    print(i,flush=True)

def evaluate(ranks,pools):
    labels=read('labels.json')
    fallback=[]
    for i,r in ranks.items():
        d=read(f'raw/llm{i}.json')
        assert d['sha']==api.fingerprint(i,d['model'])
        if api.valid(i,d):r['llm']=list(map(str,api.parse(d)['rank']))
        else:
            fallback.append(i);r['llm']=r['union_clause'][:10]
    save('ranks.json',ranks)
    summary={};rows=[]
    selections={k:{i:v[k] for i,v in labels.items() if v[k]} for k in ('consensus','exact','all','judge','codex')}
    for name,in_scope in [('covered',True),('outside',False)]:
        selections[name]={i:t for i,t in selections['consensus'].items() if bool(set(t)&scope)==in_scope}
    for group,ts in selections.items():
        m={}
        for name in next(iter(ranks.values())):
            stats=[]
            for i,t in ts.items():
                v=ranks[i][name]
                hits=[n for n,a in enumerate(v,1) if a in t]
                stats.append([*(sum(n<=k for n in hits)/len(t) for k in (3,5,10)),1/hits[0] if hits and hits[0]<=10 else 0])
            m[name]=dict(zip(['R3','R5','R10','MRR10'],map(mean,zip(*stats))))
        recall=lambda v,t:len(set(v)&set(t))/len(t)
        cov={k:mean(recall(pools[i][k],t) for i,t in ts.items()) for k in ('B10','equal','union')}
        summary[group]=dict(n=len(ts),targets=sum(map(len,ts.values())),scores=m,coverage=cov)
    pairs={}
    for a,b in [('union_clause','equal_clause'),('union_clause','B10_clause'),('union_clause','union_full'),('llm','union_clause'),('union_clause','B'),('union','equal')]:
        src=pools if a=='union' else ranks
        k=999 if a=='union' else 5
        diffs={i:recall(src[i][a][:k],t)-recall(src[i][b][:k],t) for i,t in selections['consensus'].items()}
        rng=random.Random(22)
        boot=sorted(sum(rng.choices(list(diffs.values()),k=len(diffs)))/len(diffs) for _ in range(10000))
        pairs[a+'-'+b]=dict(mean=mean(diffs.values()),ci=[boot[250],boot[9749]],changes={i:v for i,v in diffs.items() if v})
    for i,t in selections['consensus'].items():
        for a in t:
            rows.append(dict(qid=i,target=a,covered=a in scope,used_fallback=i in fallback,**{k:v.index(a)+1 if a in v else None for k,v in ranks[i].items()}))
    with (root/'audit.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    usage=Counter();files=list((root/'raw').rglob('*.json'))
    for f in files:usage.update({k:v for k,v in (read(f).get('usage') or {}).items() if isinstance(v,int)})
    save('report.json',dict(summary=summary,pairs=pairs,fallback=fallback,calls=len(files),usage=usage))
if __name__=='__main__':
    ranks,pools=generate()
    if sys.argv[1:]==['call']:
        with ThreadPoolExecutor(5) as pool:list(pool.map(request,ids))
    evaluate(ranks,pools)
