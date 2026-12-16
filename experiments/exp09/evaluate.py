"""Chạy ngoại tuyến, không chỉnh sửa exp08 hoặc gửi yêu cầu API."""
import runpy,sys
from collections import Counter
from sample import api,root,old,units,digest

def verify():
    for path,expected in api.read(root/'lock.json').items():
        assert digest(root.parent/path)==expected,path
    assert api.read(root/'units.json')==units

def validate(k):
    data=api.read(root/'raw'/(k+'.json'))
    assert data['sources']==api.groups[k]
    assert data['finish']=='stop'
    obj=api.json.loads(data['content'].strip().removeprefix('```json').removesuffix('```'))
    assert isinstance(obj,dict)
    assert set(obj)<=set(map(str,range(len(api.groups[k])))), (k,list(obj))
    return obj

def key(row):
    return api.unicodedata.normalize('NFC',api.json.dumps(row,ensure_ascii=False)).casefold()

def score():
    verify()
    assert len(sys.argv)==1
    for k in api.groups:validate(k)
    runpy.run_path(str(old/'build.py'))
    g=api.read(root/'graph.json')
    def label(v):
        return g['registry'][v]['name'] if isinstance(v,str) and v in g['registry'] else v
    rows=[[u,p,label(s),label(o)] for u,s,p,o in g['edges']]
    assert all(u in units for u,p,s,o in rows)
    counts=Counter(map(key,rows))
    checks={}
    for category,targets in api.read(root/'gold.json').items():
        hits=[];missed=[]
        for row in targets:
            if counts[key(row)]:
                hits.append(row)
                counts[key(row)]-=1
            else:missed.append(row)
        checks[category]=dict(hits=hits,missed=missed)
        print(category,len(hits),len(targets))
    report=dict(checks=checks,issues=g['issues'],total_edges=len(rows),
                relations=dict(Counter(r[1] for r in rows)),edges_labeled=rows)
    api.save(root/'report.json',report)
    print(report['relations'])

if __name__=='__main__':score()
