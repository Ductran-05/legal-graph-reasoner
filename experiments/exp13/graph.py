from assess import *
from copy import deepcopy

def build():
    verify()
    graph={cid:dict(terms=terms,hints=[],mentions=[]) for cid,terms in nodes.items()}
    exact_ids=set()
    for u,v in units.items():
        for cid,n in graph.items():
            for t in n['terms']:
                if norm(t) in norm(v['text']):
                    n['mentions'].append(dict(unit=u,match=t,lines=v['lines'],via='exact'))
                    exact_ids.add((cid,u))
                    break
    save('literal.json',graph)
    issues=[]; proposed=[]; owners=defaultdict(set)
    for cid,n in graph.items():
        for t in n['terms']:owners[norm(t)].add(cid)
    for job in list(jobs())[4:7]:
        for cid,vals in response(job).items():
            for t in vals:
                if isinstance(t,str) and 2<=len(t.strip())<=100:
                    owners[norm(t)].add(cid)
                    proposed.append((cid,norm(t)))
    for cid,t in proposed:
        if len(owners[t])!=1:issues.append(['collision',cid,t]);continue
        if t not in graph[cid]['terms']+graph[cid]['hints']:graph[cid]['hints'].append(t)
    additions=[]
    for job in list(jobs())[7:]:
        for u,items in response(job).items():
            for cid,t in items:
                if cid not in graph or not t.strip() or norm(t) not in norm(units[u]['text']):
                    issues.append(['span',u,cid,t]);continue
                if (cid,u) in exact_ids:continue
                if owners[norm(t)]-{cid}:
                    issues.append(['other_id',u,cid,t]);continue
                exact_ids.add((cid,u))
                additions.append([cid,u,t])
                graph[cid]['mentions'].append(dict(unit=u,match=t,lines=units[u]['lines'],via='proposal'))
    assert all(n['mentions'] for n in graph.values())
    save('auto.json',graph)
    save('review.json',dict(issues=issues,additions=additions))
    print(len(units),len(exact_ids),len(proposed),sum(len(n['hints']) for n in graph.values()),issues[:5],additions)
if __name__=='__main__':build()
