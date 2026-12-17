from protocol import *
import retrieve
from run import metrics,lock
from data import questions
from statistics import mean
from collections import Counter
def compare():
    verify();lock()
    q=questions()
    previous=load('../exp12/results.json')
    cases=load('../exp12/cases.json')
    hand=load('../exp12/layer2.json')
    auto=load('auto.json')
    literal=load('literal.json')
    def use_hints(g,h):
        return {k:dict(v,hints=h[k]['hints']) for k,v in g.items()}
    variants={'manual':hand['nodes'],'literal':literal,'auto':auto,
              'manual_hints':use_hints(auto,hand['nodes']),'auto_hints':use_hints(literal,auto)}
    report={};detail={}
    for name,graph in variants.items():
        retrieve.l2=dict(nodes=graph,links=hand['links'])
        rows={}
        for i,v in cases.items():
            query=v['question'] if 'question' in v else q[i][1]
            result=retrieve.rank(query)
            assert result['top']['B']==previous[i]['top']['B']
            if name=='manual':assert result['top']==previous[i]['top']
            rows[i]=dict(group=v['group'],gold=v['gold'],top=result['top'],active=result['active'],
                         metrics={c:metrics(result['top'][c],set(v['gold'])) for c in 'BCD'})
        report[name]={}
        for group in ['core','general','synthetic']:
            report[name][group]={c:{m:round(mean(v['metrics'][c][m] for v in rows.values() if v['group']==group),5)
                                  for m in ['recall5','recall10','precision5','mrr10']} for c in 'BCD'}
        detail[name]=rows
    changes=[]
    for k,v in detail['manual'].items():
        for c in 'CD':
            a,b=[set(detail[x][k]['top'][c][:5]) for x in ['manual','auto']]
            gold=set(v['gold'])
            if (a^b)&gold:
                changes.append([k,v['group'],c,sorted((b-a)&gold),sorted((a-b)&gold)])
    save('results.json',detail)
    save('changes.json',changes)
    save('summary.json',report)
    for name,groups in report.items():
        print(name,[[v[c]['recall5'] for c in 'BCD'] for v in groups.values()])
    print(changes)
    def anchors(g):return {(k,v['unit']) for k,n in g.items() for v in n['mentions']}
    a,b=anchors(hand['nodes']),anchors(auto)
    diff=dict(common=len(a&b),extra=sorted(b-a),missing=sorted(a-b))
    print(len(a&b),len(b-a),len(a-b))
    save('anchors.json',diff)
    raw=[load(p) for f in ['raw','retry'] for p in (root/f).glob('*.json')]
    totals=sum((Counter({k:v for k,v in item['usage'].items() if type(v)==int}) for item in raw),Counter())
    print(len(raw),totals)
    save('usage.json',dict(calls=len(raw),totals=totals))
if __name__=='__main__':compare()
