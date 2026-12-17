from data import *
from collections import Counter,defaultdict
from math import log,sqrt

def words(t):
    return re.findall(r'[^\W_]+',norm(t))
def features(t):
    w=words(t)
    return [x for x in w if len(x)>1 and not x.isnumeric()]+[a+' '+b for a,b in zip(w,w[1:])]
def article(u):return u.split('.')[0]
l1=read('layer1.json')
l2=read('layer2.json')
units={k:v for k,v in l1['units'].items() if not v['retired']}
articles=[u for u in units if '.' not in u and '/' not in u]
assert len(articles)==409
post=defaultdict(list)
length={}
links=defaultdict(set)
for u,v in units.items():
    terms=Counter(features(v['text']))
    length[u]=sum(terms.values())
    for t,n in terms.items():post[t].append((u,n))
avg=sum(length.values())/len(length)
for u,p,v,*_ in l1['links']:links[u].add(v)
def bm25(text):
    score=Counter()
    for t in sorted(set(features(text))):
        docs=post.get(t,[])
        weight=log((len(length)+1)/(len(docs)+.5))
        for u,tf in docs:
            score[u]+=weight*tf*2.5/(tf+1.5*(.25+.75*length[u]/avg))
    peak=max((s for u,s in score.items() if '/' not in u),default=1)
    return {u:min(1,s/peak) for u,s in score.items()}

def rank(query):
    scores=bm25(query)
    parts={a:{} for a in articles}
    def add(a,channel,val,path):
        if a not in parts or val<=0:return
        if val>parts[a].get(channel,{}).get('score',0):
            parts[a][channel]=dict(score=round(val,8),path=path)
    for u,s in scores.items():
        a=article(u)
        add(a,'lex',s,[u])
        parent=units[u]['parent']
        if parent:add(a,'parent',.20*s*scores.get(parent,0),[u,parent])
        for source in (u,parent,a):
            if not source:continue
            for v in sorted(links[source]):
                b=article(v)
                if a==b:continue
                weight=.68 if a.startswith('NQ/') else .25
                add(b,'link',weight*s/sqrt(len(links[source])),[u,source,v])
    txt=' '+' '.join(words(query))+' '
    active={}
    def spread(cid,amount,channel,path):
        items=l2['nodes'][cid]['mentions']
        scale=sqrt(len({article(m['unit']) for m in items}))
        for m in items:
            add(article(m['unit']),channel,amount/scale,path+[m['unit']])
    for cid,node in l2['nodes'].items():
        terms=node['terms']+node['hints']
        hits=[t for t in terms if ' '+' '.join(words(t))+' ' in txt]
        if hits:
            hit=max(hits,key=len)
            strength=1 if hit in node['terms'] else .85
            active[cid]=(strength,hit)
            spread(cid,.65*strength,'concept',[hit,cid])
    for r in l2['links']:
        a,b=r['source'],r['target']
        if a in active and b not in active:
            strength,hit=active[a]
            spread(b,.32*strength,'relation',[hit,a,b])
    stages={}
    channels=[]
    for stage,more in zip('ABCD',[['lex'],['parent','link'],['concept'],['relation']]):
        channels+=more
        totals={a:sum(parts[a][c]['score'] for c in channels if c in parts[a]) for a in articles}
        ranking=sorted(articles,key=lambda a:-totals[a])
        stages[stage]=[a for a in ranking if totals[a]>0][:10]
    kept=set(a for rows in stages.values() for a in rows)
    return dict(top=stages,paths={a:parts[a] for a in sorted(kept)},active=active)
