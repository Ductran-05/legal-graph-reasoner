from pathlib import Path
import hashlib,json,csv
import numpy as np
here=Path(__file__).resolve().parent
prev=here.parent/'exp02'
def load(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def save(name,h,rows):
    with (here/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(rows)
path=prev/'adjudication/shortlist.csv'
assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads((here/'metadata.json').read_text())['sha256']
r=load(path);names=[x[0] for x in r];index={x:i for i,x in enumerate(names)}
v=np.load(here/'vectors.npz')
assert list(v['names'])==names
s=v['cosine']
assert np.isfinite(s).all() and np.allclose(s,v['vectors']@v['vectors'].T,atol=1e-5)
def pair(i,j):return tuple(sorted((i,j)))
old={pair(index[x[0]],index[n]) for x in load(prev/'refined/candidates.csv') if x[0] in index for n in x[5].split(' | ') if n in index}
past={pair(index[a],index[b]) for a,b,*_ in load(prev/'adjudication/pairs.csv') if a in index and b in index}
np.fill_diagonal(s,-np.inf)
order=np.argsort(-s,axis=1,kind='stable')
rank=np.argsort(order,axis=1)+1
a,b=np.triu_indices(len(r),1)
pairs=sorted(zip(a,b),key=lambda ij:-s[ij])
top=[(i,j) for i,j in pairs if min(rank[i,j],rank[j,i])<=5]
mutual=[(i,j) for i,j in top if max(rank[i,j],rank[j,i])<=5]
new=[p for p in mutual if p not in past|old]
def info(i,j):
    return [names[i],names[j],f'{s[i,j]:.6f}',rank[i,j],rank[j,i],int((i,j) in old),int((i,j) in past),r[i][1],r[j][1],*r[i][4:7],*r[j][4:7]]
h=['A','B','cosine','B trong A','A trong B','Gần chữ cũ','Đã xét vòng 4','Loại A','Loại B','Tệp A','Đơn vị A','Dòng A','Tệp B','Đơn vị B','Dòng B']
for file,items in [('top5',top),('new',new),('previous',sorted(past))]:save(file+'.csv',h,(info(*ij) for ij in items))
stats={'pairs':len(pairs),'top5':len(top),'mutual':len(mutual),'old':len(old),'previous':len(past),'old_mutual':len(old.intersection(mutual)),'new':len(new),'new_090':sum(float(s[p])>=.9 for p in new),'new_085':sum(float(s[p])>=.85 for p in new)}
print(stats)
(here/'stats.json').write_text(json.dumps(stats,indent=2))
for k,p in enumerate(new[:25],1):print(k,*info(*p)[:3])
