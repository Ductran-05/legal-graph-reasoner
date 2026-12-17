import json,hashlib,re,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
exp=root.parent
def read(p):return json.loads((root/p).read_text())
def save(p,x):(root/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
q=read('../exp18/questions.json')
g=read('../exp18/gold.json')
graph=read('../exp17/layer2.json')
scope={m['unit'].split('.')[0] for n in graph['nodes'].values() for m in n['mentions']}
def body(i):return q[i]['question'].strip().replace('Hà Nội','X').replace('Lạng Sơn','Y')
def tokens(i):
    w=re.findall(r'\w+',body(i).lower())
    return set(zip(w,w[1:],w[2:]))
def select():
    used=[i for i in g if g[i]['group']!='unused']
    seen=used.copy()
    out={}
    t={i:tokens(i) for i in g}
    for i,v in g.items():
        if i in used:continue
        score,j=max((2*len(t[i]&t[j])/max(1,len(t[i])+len(t[j])),j) for j in seen)
        if not t[i]:status='empty'
        elif score>=.55:status='duplicate'
        elif not v['blhs']:status='no_match'
        elif not scope.intersection(v['blhs']):status='outside'
        else:status='review'
        out[i]=dict(status=status,nearest=j,dice=round(score,4))
        if status!='duplicate':seen.append(i)
    assert len(out)==154 and len(scope)==43
    return out
cohort=select()
ids=[i for i,x in cohort.items() if x['status']=='review']
if __name__=='__main__':
    save('cohort.json',cohort)
    print(Counter(x['status'] for x in cohort.values()))
    print([(i,v['nearest'],v['dice']) for i,v in cohort.items() if v['dice']>.28])
