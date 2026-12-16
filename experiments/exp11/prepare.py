import sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
old=root.parent/'exp10'
sys.path.insert(0,str(old))
import survey as s
def hashes(paths):
    return {str(p.relative_to(root.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
files=[old/n for n in ['build.py','collect.py','survey.py','schema.json','roles.csv']]+[root.parent/'exp09/frames.json',root.parent/'exp04/seed-rc1.json']
if __name__=='__main__':
    if not (root/'frozen.json').exists():s.save(root/'frozen.json',hashes(files))
    assert hashes(files)==s.read(root/'frozen.json')
    docs=s.read_docs()
    skip={(v['doc'],v['unit']) for v in s.read(old/'sample.json').values()}
    lookup={}
    for d,i,n,r in s.load(old/'roles.csv'):
        t=docs[d][int(n)-1].strip()
        p=lookup.get((d,i.rpartition('.')[0]),{}).get('text','')
        lookup[d,i]=dict(doc=d,unit=i,line=int(n),text=t,parent=p,roles=r.split('|') if r else [])
    choices={}
    for d in docs:
        opts=[v for (doc,i),v in lookup.items() if doc==d and '.' in i and (doc,i) not in skip and v['roles'] and len(v['text'])<350 and len(v['parent'])<400 and not (d=='1' and i.split('.')[0] in '6 19 30 32 33 172 173 174 180'.split()) and 'bãi bỏ' not in v['text']]
        for j,role in enumerate(['Định nghĩa','Liệt kê','Dẫn chiếu','Quyền','Nguyên tắc']):
            candidates=[v for v in opts if role in v['roles']]
            if j==1:
                candidates=[v for v in candidates if v['unit'].count('.')==2] or [v for v in opts if v['unit'].count('.')==2]
            if j==2:
                candidates=[v for v in candidates if 'Điều ' in v['text']] or candidates
            if j==0:
                candidates=[v for v in candidates if ' là ' in v['text'] and not v['text'].endswith(':')] or candidates
            if j==3:
                candidates=[v for v in candidates if 'có quyền' in v['parent']] or candidates
            if not candidates:candidates=opts
            v=min(candidates,key=lambda v:abs(len(v['text'])-[95,42,95,70,110][j]))
            choices[f'{d}-{j}']=v
            opts.remove(v)
    s.save(root/'draft.json',choices)
