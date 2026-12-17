"""Tái lập exp17 ngoại tuyến. Ghi cả các ứng viên rớt khỏi top 10."""
from pathlib import Path
import json,sys,hashlib,csv
from collections import Counter,defaultdict
from statistics import mean
root=Path(__file__).resolve().parent
exp=root.parent
sys.path.insert(0,str(exp/'exp12'))
import retrieve as R
from data import questions

def load(name):
    return json.loads((exp/name).read_text())

def save(name,v):
    (root/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

def trace(query):
    parts={}
    def observe(frame,event,arg):
        if event=='return' and frame.f_code is R.rank.__code__:
            parts.update(frame.f_locals['parts'])
    previous=sys.getprofile()
    try:
        sys.setprofile(observe)
        result=R.rank(query)
    finally:
        sys.setprofile(previous)
    return result,parts

def rank(parts,direct,edge):
    weights=dict(lex=1,parent=1,link=1,concept=direct,relation=edge)
    scores={a:sum(w*p[k]['score'] for k,w in weights.items() if k in p) for a,p in parts.items()}
    ordered=sorted(R.articles,key=lambda a:-scores[a])
    return [a for a in ordered if scores[a]>0],scores

def run():
    for f in ['lock','labels-lock']:
        for p,h in load('exp17/'+f+'.json').items():
            assert hashlib.sha256((exp/'exp17'/p).read_bytes()).hexdigest()==h,p
    g=R.l2=load('exp17/layer2.json')
    old=load('exp17/results.json')
    rewrite=load('exp17/rewrite.json')
    labels=load('exp18/b/scores.json')
    targets=labels['all']['targets']
    assert old.keys()==targets.keys()==rewrite.keys()
    q=questions()
    ids=defaultdict(set)
    for cid,node in g['nodes'].items():
        for m in node['mentions']:ids[R.article(m['unit'])].add(cid)
    variants={'B':(0,0),'C':(1,0),'D':(1,1),'half':(.5,.5),'double':(2,2),'edge_only':(0,1)}
    stats=defaultdict(list)
    data={};rows=[]
    for i,t in targets.items():
        text=' . '.join(rewrite[i]) or q[i][1]
        res,parts=trace(text)
        active=res['active']
        hits=set(active)
        neighbors={l['target'] for l in g['links'] if l['source'] in hits}-hits
        ranks={};scores={}
        for name,w in variants.items():
            ranks[name],scores[name]=rank(parts,*w)
            if name in 'BCD':assert ranks[name][:10]==res['top'][name]
        for stage,method in [('B','rewrite_only_B'),('D','rewrite_only_auto_D')]:
            assert ranks[stage][:10]==old[i]['top'][method]
        def pos(a,s):
            return ranks[s].index(a)+1 if a in ranks[s] else None
        def matched(s,k):
            return len(set(t)&{'BLHS:'+a for a in ranks[s][:k]})
        for s in variants:
            rr=max([1/n for n,a in enumerate(ranks[s][:10],1) if 'BLHS:'+a in t] or [0])
            stats[s].append([*(matched(s,k)/len(t) for k in [1,3,5,10]),rr,matched(s,5)==len(t)])
        for key in t:
            a=key.split(':')[-1] if key.startswith('BLHS:') else ''
            links=ids.get(a,set())
            if not a:status='hold' if key.startswith('hold/') else 'other_doc'
            elif not links:status='outside_layer2'
            elif links&hits:status='direct'
            elif links&neighbors:status='edge'
            else:status='inactive'
            path=parts.get(a,{})
            if a:
                assert bool(links&hits)==('concept' in path)
                assert bool(links&neighbors)==('relation' in path)
            rows.append(dict(qid=i,target=key,status=status,n_concepts=len(links),
                direct=len(links&hits),via_edge=len(links&neighbors),
                **{s:pos(a,s) for s in variants},
                **{k:path.get(k,{}).get('score',0) for k in ('concept','relation')},
                cutoff_D=scores['D'][ranks['D'][4]]))
        keep={a for s in 'BCD' for a in ranks[s][:10]}|{x[5:] for x in t if x.startswith('BLHS:')}
        data[i]=dict(targets=t,active=active,neighbors=sorted(neighbors),
            top={s:v[:10] for s,v in ranks.items()},
            paths={a:parts[a] for a in sorted(keep)},
            candidates={a:sorted(ids.get(a,[])) for a in sorted(keep)},
            delta=(matched('D',5)-matched('B',5))/len(t))
        assert data[i]['delta']==labels['all']['delta'][i]
    summary={s:dict(zip(['R1','R3','R5','R10','MRR10','all5'],map(mean,zip(*v)))) for s,v in stats.items()}
    for s,m in [('B','rewrite_only_B'),('D','rewrite_only_auto_D')]:
        assert round(summary[s]['R5'],6)==labels['all']['metrics'][m]['R5']
    save('summary.json',summary)
    save('paths.json',data)
    with (root/'targets.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(len(ids),len(rows),Counter(x['status'] for x in rows))
    for s,v in summary.items():print(s,*[round(x*100,2) for x in v.values()])
    print('active,edge',sum(bool(x['active']) for x in data.values()),sum(bool(x['neighbors']) for x in data.values()))
    for u,v in [('B','C'),('C','D'),('B','D')]:
        print(u,v,[sum(x['top'][u][:k]!=x['top'][v][:k] for x in data.values()) for k in (1,5,10)])
    for x in rows:
        if x['target'].startswith('BLHS:') and (x['B']!=x['D'] or (x['D'] or 999)>5 or x['status']=='inactive'):
            print(*(x[k] for k in ['qid','target','status','B','C','D','double','concept','relation']))
if __name__=='__main__':run()
