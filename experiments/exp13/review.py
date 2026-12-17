"""Tách nguồn cho bản rà soát, không ghi đè đầu ra thực nghiệm."""
from assess import *
verify()
g=load('auto.json')
draft={}
for u,v in units.items():
    text=v['text']
    parts=re.split(r'(?<=;)\s+(?=[a-zđ]\))',text)
    for part in parts:
        ident=u if len(parts)==1 else u.rpartition('.')[0]+'.'+part[0]
        assert ident not in draft
        draft[ident]=dict(parent_input=u,lines=v['lines'],text=part)
save('review-sources.json',draft)
extras=set(map(tuple,load('anchors.json')['extra']))
to_check=[]
for cid,node in g.items():
    for alias in node['hints']:
        to_check.append(['alias',cid,alias,'','','Chỉ gợi ý truy xuất, chưa xác nhận đồng nghĩa'])
    for m in node['mentions']:
        u=m['unit']
        targets=[i for i,v in draft.items() if v['parent_input']==u and norm(m['match']) in norm(v['text'])]
        assert targets
        if (cid,u) in extras or targets!=[u]:
            reason='Nguồn gộp nhiều điểm' if targets!=[u] else 'LLM đề xuất' if m['via']=='proposal' else 'Khớp chuỗi ngoài phạm vi exp12'
            to_check.append(['anchor',cid,m['match'],u,','.join(targets),reason])
hard=load('hard.json')
for i,x,y,cos,t,*_ in pairs():
    if t=='KEEP_SEPARATE' and hard[i]['pred']!='KEEP':
        to_check.append(['pair',i,x+' / '+y,'','',hard[i]['pred']+' khác nhãn exp03'])
with (root/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Loại','ID','Cụm từ','Nguồn cũ','Nguồn sau tách','Lý do rà','Trạng thái'])
    for row in to_check:w.writerow(row+['PENDING'])
assert len(draft)==240 and 'xảo quyệt' in draft['175.2.đ']['text']
assert len(load('input.json'))==48 and len(load('hard.json'))==42
assert all(len(v)==56 for v in load('results.json').values())
assert len(load('registry.json'))==44
assert resolve('phạt tiền','BLHS')=='C0001'
assert resolve('phạt tiền','NĐ 282')=='C0015'
assert resolve('phạt tiền','')=='AMBIGUOUS'
print(Counter(x[0] for x in to_check))
queue={}
for i,(t,context) in load('input.json').items():
    decision=load('predictions.json')[i]['hybrid']
    status='REVIEW_EXISTING' if decision in reg else decision
    queue[i]=dict(text=t,scope=context,status=status,proposed_id=decision if decision in reg else None,
                  candidates=load('neighbors.json')[i],approved=False)
save('decisions.json',queue)
print(Counter(x['status'] for x in queue.values()))
