"""Rà vai trò theo nội dung đáp án, không dùng thứ hạng để chọn nhãn."""
from infer import *
from evaluate import score
from collections import Counter
import csv,re
roles=dict(R='REQUIRED',S='SUPPORTING',M='MENTIONED',A='ALTERNATIVE')
# Thứ tự theo refs, kiểm tra lại nếu thay đầu vào.
reviewed=dict(x.split() for x in """12862 RA
12685 RRS
12317 MRMR
12290 RRR
12287 RRR
12102 R
11895 SR
10902 MMSSR
9689 RMR
9651 MRMMMR
8671 RSSSRRS
7881 R
7650 MRM
7614 RS
7519 SRRSR
7081 RA
6964 RRS
6479 R
6427 R
6394 RR
6392 R
5154 RRS
6131 R
5945 RRSSS
5967 R
5917 RMMMMMRR
5790 RR
5115 AR
1440 AAAR
207 R
121 MRM""".splitlines())
flags={'11895:2':'Văn bản sửa đổi chưa xác định chắc chắn',
       '10902:45':'Tiêu đề khác nội dung phạt tù',
       '9689:246':'Nội dung lặp 146, tiêu đề khác',
       '7881:138':'Tiêu đề khác chủ đề trộm cắp',
       '7519:122':'Tiêu đề khác chủ đề đặt tiền',
       '5917:104':'Không có mốc trong chỉ mục',
       '5115:139':'Có dấu hiệu khác phiên bản'}
extra={'7081':'319 chỉ xét khi có hành vi bổ sung.',
       '1440':'Ba nhánh chưa đủ thông tin để chọn. 65 trả lời riêng về án treo.',
       '5917':'Không tự thay 104 bằng 141 trong danh sách định nghĩa.',
       '10902':'145 là bối cảnh của câu hỏi về kỷ luật.',
       '8671':'Điều 8 nối với Luật Tố cáo ở câu trước.',
       '5115':'139 chỉ xuất hiện ở nhánh lừa đảo.'}
def run():
    m=read('b/model.json')
    assert m['sha']==digest and set(reviewed)==set(refs)
    pred=json.loads(re.sub(r'^```(?:json)?|```$','',m['content'].strip()).strip())
    assert set(pred)==set(refs)
    repair=json.loads(read('b/repair.json')['content'])
    assert {i for i in refs if len(pred[i])!=len(refs[i])}==set(repair)
    for i,v in repair.items():
        assert set(v)==set(refs[i])
        pred[i]=''.join(v[k] for k in refs[i])
    old=read('report.json')
    titles=read('sources.json')['titles']
    rows=[]
    for i,keys in refs.items():
        assert len(reviewed[i])==len(keys)==len(pred[i]),(i,keys,pred[i])
        for k,p,r in zip(keys,pred[i],reviewed[i]):
            d,a=k.rsplit(':',1)
            evidence=[x for x in cit[i] if x['article'] and key(i,x)==k]
            flag=flags.get(i+':'+a,'')
            status='hold' if flag else 'matched' if any(x['state']=='matched' for x in evidence) else 'context' if d=='BLHS' else 'external'
            removed=a in old['changes'][i]['removed']
            rows.append(dict(qid=i,key=k,model=roles[p],review=roles[r],changed=p!=r,status=status,
                old_removed=removed,reason=flag or extra.get(i,'') or notes[i],title=titles.get(k,''),
                spans=[[x['start'],x['end']] for x in evidence]))
    assert sum(x['old_removed'] for x in rows)==26
    save('b/roles.json',rows)
    with (root/'audit.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    ranks=read('../exp17/results.json')
    result={}
    for mode in ['all','blhs','corpus','complete','with_support']:
        targets={}
        for i in refs:
            req=[x for x in rows if x['qid']==i and (x['review']=='REQUIRED' or mode=='with_support' and x['review']=='SUPPORTING')]
            if mode=='complete' and any(x['status']!='matched' or not x['key'].startswith('BLHS:') for x in req):continue
            t=[x['key'] for x in req if x['status']=='matched' and (mode=='corpus' or x['key'].startswith('BLHS:'))]
            if mode=='all':
                t=[('hold/' if x['status']=='hold' else '')+x['key'] for x in req]
            if t:targets[i]=t
        metrics={method:score((set(t),['BLHS:'+a for a in ranks[i]['top'][method]]) for i,t in targets.items())
                 for method in next(iter(ranks.values()))['top']}
        delta={}
        for i,t in targets.items():
            def hits(method):
                return len(set(t)&{'BLHS:'+a for a in ranks[i]['top'][method][:5]})
            delta[i]=(hits('rewrite_only_auto_D')-hits('rewrite_only_B'))/len(t)
        print('delta', {i:v for i,v in delta.items() if v})
        result[mode]=dict(delta=delta,targets=targets,excluded=sorted(set(refs)-set(targets)),metrics=metrics)
        print(mode,len(targets),[round(metrics[k]['R5']*100,1) for k in ['B','rewrite_only_B','rewrite_only_auto_D']])
    print(len(rows),Counter(x['review'] for x in rows),sum(x['changed'] for x in rows))
    print([(x['qid'],x['key'],x['model'][0],x['review'][0]) for x in rows if x['changed']])
    save('b/scores.json',result)
if __name__=='__main__':run()
