"""Đối chứng bổ sung sau khi đã xem điểm. Không sửa cấu hình chính."""
from run import lock,metrics,st
from retrieve import *
import csv
lock()
results=read('results.json')
records=questions()
original=l2
def evaluate(data):
    import retrieve
    retrieve.l2=data
    rows={}
    for k,v in results.items():
        if v['group']=='synthetic':continue
        top=rank(records[k][1])['top']
        assert top['B']==v['top']['B']
        rows[k]=metrics(top['C'],set(v['gold']))
    retrieve.l2=original
    return {group:{m:st.mean(rec[m] for k,rec in rows.items() if results[k]['group']==group)
                   for m in ['recall5','recall10','precision5','mrr10']} for group in ('core','general')}
no_hints=json.loads(json.dumps(original))
for n in no_hints['nodes'].values():n['hints']=[]
literal=json.loads(json.dumps(no_hints))
for n in literal['nodes'].values():
    n['mentions']=[dict(unit=u) for u,v in units.items() if '/' not in u and any(t in norm(v['text']) for t in n['terms'])]
tests={'no_hints':evaluate(no_hints),'literal_corpus':evaluate(literal)}
print(tests)
save('diagnostic.json',tests)
with (base/'ranks.csv').open('w',encoding='utf-8-sig',newline='') as file:
    w=csv.writer(file)
    w.writerow(['Nhóm','ID','Điều tham chiếu','A','B','C','D','Đường dẫn lớp 1','Khái niệm','Quan hệ'])
    for k,r in results.items():
        for a in r['gold']:
            places=[t.index(a)+1 if a in t else '>10' for t in r['top'].values()]
            w.writerow([r['group'],k,a,*places,*[' → '.join(r['paths'].get(a,{}).get(c,{}).get('path',[])) for c in ['link','concept','relation']]])
