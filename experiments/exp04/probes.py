from lookup import *
tests=[('công nhiên chiếm đoạt tài sản','P-1-172'),('chiếm đoạt tài sản bằng thủ đoạn gian dối','P-1-174'),('người chưa đủ 18 tuổi','P-3-21.1'),('lấy trộm tài sản','P-1-173')]
with np.load(here/'index.npz') as x:
    ids=x['ids'];names=x['names'];v=x['vectors']
result=[]
for (q,target),s in zip(tests,encode([q for q,t in tests])@v.T):
    order=np.argsort(-s,kind='stable')
    rank=list(ids[order]).index(target)+1
    print(q,rank,names[order[0]])
    result.append([q,target,rank,*[f'{ids[i]} {names[i]} ({s[i]:.4f})' for i in order[:5]]])
write('probes.csv',['Câu thử','ID kỳ vọng','Hạng','1','2','3','4','5'],result)
