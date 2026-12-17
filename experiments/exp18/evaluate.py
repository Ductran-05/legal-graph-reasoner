"""Chấm lại bảng xếp hạng cố định ở cấp điều."""
from prepare import *
from statistics import mean

def score(pairs):
    rows=[]
    for target,rank in pairs:
        if not target:continue
        hits=[len(target.intersection(rank[:k])) for k in (5,10)]
        rr=next((1/i for i,x in enumerate(rank[:10],1) if x in target),0)
        rows.append([hits[0]/len(target),hits[1]/len(target),hits[0]/5,rr,
                     hits[0]==len(target),hits[1]==len(target)])
    return dict(n=len(rows),**{k:round(mean(v),6) for k,v in zip(
        ['R5','R10','P5','MRR10','all5','all10'],zip(*rows))})

def run():
    q=read('questions.json')
    c=read('citations.json')
    groups={}
    runs={}
    for n in range(12,18):
        raw=read(f'../exp{n}/results.json')
        variants={k:v for k,v in raw.items() if k!='manual_hints'} if n in (13,14) else {'':raw}
        for variant,items in variants.items():
            real={i:r for i,r in items.items() if r.get('group')!='synthetic'}
            for i,r in real.items():
                group=r.get('group','exp17')
                assert i in q and groups.setdefault(i,group)==group
            runs[f'exp{n}'+('/'+variant if variant else '')]=real
    assert len(groups)==77
    refs={}
    with (base/'review.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow('qa_number group state method unit start end excerpt'.split())
        for i,rr in c.items():
            matched=sorted({r['key'] for r in rr if r['state']=='matched'})
            refs[i]=dict(group=groups.get(i,'unused'),matched=matched,
                blhs=[a.split(':')[1] for a in matched if a.startswith('BLHS:')],
                role='UNASSESSED',states=dict(Counter(r['state'] for r in rr)))
            for r in rr or [dict(state='no_citation',start=0,end=0)]:
                if r['state']=='matched':continue
                a,b=r['start'],r['end']
                w.writerow([i,refs[i]['group'],r['state'],r.get('method'),r.get('unit'),a,b,
                            '…'+q[i]['answer'][max(0,a-50):b+100]])
    save('gold.json',refs)
    summary={}
    for g in ['total','used','unused','core','general','exp17']:
        ids=[i for i,t in refs.items() if g=='total' or t['group']==g or (g=='used' and i in groups)]
        sets=[{a.split(':')[0] for a in refs[i]['matched']} for i in ids]
        summary[g]=dict(n=len(ids),any_reference=sum(bool(c[i]) for i in ids),
            matched=sum(map(bool,sets)),multi_doc=sum(len(s)>1 for s in sets),
            only_BLHS=sum(s=={'BLHS'} for s in sets),
            docs={d:sum(d in s for s in sets) for d in docs},
            states=Counter(r['state'] for i in ids for r in c[i]),
            external_questions=sum('external' in refs[i]['states'] for i in ids))
    metrics={}
    for name,items in runs.items():
        for method in next(iter(items.values()))['top']:
            if method=='guess':continue
            for group in ['total',*sorted({refs[i]['group'] for i in items})]:
                subset=[i for i in items if group=='total' or refs[i]['group']==group]
                eligible=[i for i in subset if refs[i]['blhs']]
                def calc(ids,target):
                    return score((set(items[i]['gold'] if target=='old' else refs[i][target]),
                        [('BLHS:' if target=='matched' else '')+str(a) for a in items[i]['top'][method]]) for i in ids)
                metrics[f'{name}/{method}/{group}']=dict(old=calc(subset,'old'),
                    old_same=calc(eligible,'old'),blhs=calc(eligible,'blhs'),all_docs=calc(subset,'matched'))
    changes={i:dict(removed=sorted(set(r['gold'])-set(refs[i]['blhs'])),
                    added=sorted(set(refs[i]['blhs'])-set(r['gold']))) for i,r in runs['exp17'].items()}
    # Kịch bản rà tay trước exp18A, chỉ áp dụng cho exp17.
    suspects={'12317':['2'],'12290':['2'],'12287':['2'],'10902':['40'],'9689':['3'],
              '9651':['3'],'5917':['3'],'8671':'30 2 9 8 10 63'.split(),'7519':['4','22'],
              '6964':['3'],'5945':['9','19'],'5115':['1']}
    for i,v in suspects.items():
        assert set(v)<=set(changes[i]['removed'])
    for method in next(iter(runs['exp17'].values()))['top']:
        metrics[f'exp17/{method}/total']['sensitivity']=score(
            (set(r['gold'])-set(suspects.get(i,[])),r['top'][method]) for i,r in runs['exp17'].items())
    save('report.json',dict(summary=summary,metrics=metrics,changes=changes,suspects=suspects))
    print(summary['total'],summary['exp17'])
    for k,v in metrics.items():
        if k.startswith('exp17/') and k.endswith('/total'):print(k,v['old']['R10'],v['blhs'])
if __name__=='__main__':run()
