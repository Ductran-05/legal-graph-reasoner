from data import *
import statistics as st
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lock():
    names=['data.py','labels.py','parse.py','concepts.py','retrieve.py','run.py','cases.json','layer1.json','layer2.json','inventory.json']
    hashes={name:digest(base/name) for name in names}
    hashes.update({p.name:digest(p) for p in (src/'blhs.txt',src/'nq04.txt',book)})
    if (base/'lock.json').exists():
        assert read('lock.json')==hashes,'Đã thay đổi cấu hình hoặc dữ liệu'
    else:save('lock.json',hashes)
def metrics(top,gold):
    return dict(recall5=len(set(top[:5])&gold)/len(gold),recall10=len(set(top)&gold)/len(gold),
                precision5=len(set(top[:5])&gold)/5,
                mrr10=next((1/i for i,a in enumerate(top,1) if a in gold),0))
def run():
    lock()
    from retrieve import rank,articles
    records=questions()
    cases=read('cases.json')
    details={}
    for k,v in cases.items():
        text=v['question'] if 'question' in v else records[k][1]
        result=rank(text)
        gold=set(v['gold'])
        assert gold<=set(articles)
        result.update(group=v['group'],gold=v['gold'],metrics={c:metrics(t,gold) for c,t in result['top'].items()})
        details[k]=result
    save('results.json',details)
    summary={};changes=[]
    for group in ('core','general','synthetic'):
        rows={k:v for k,v in details.items() if v['group']==group}
        summary[group]={'n':len(rows)}
        for c in 'ABCD':
            summary[group][c]={m:round(st.mean(v['metrics'][c][m] for v in rows.values()),5) for m in ('recall5','recall10','precision5','mrr10')}
        for k,v in rows.items():
            for a,b in ('AB','BC','CD','AD'):
                for n in (5,10):
                    x,y=[set(v['top'][c][:n]) for c in (a,b)]
                    gold=set(v['gold'])
                    if x!=y:
                        changes.append(dict(id=k,group=group,step=a+b,k=n,gain=sorted((y-x)&gold),loss=sorted((x-y)&gold),outside=sorted(y-x-gold)))
    save('summary.json',summary);save('changes.json',changes)
    print(summary)
if __name__=='__main__':run()
