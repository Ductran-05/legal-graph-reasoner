"""Đối chứng hậu nghiệm, chỉ sửa bản sao trong bộ nhớ."""
from diagnose import load,save,rank,trace,R,questions,mean
from copy import deepcopy
g=load('exp17/layer2.json')
rw=load('exp17/rewrite.json')
base=load('exp19/paths.json')
dropped=load('exp17/build-report.json')['dropped_detail']
q=questions()
report={}
for variant in ['restore_one','restore_generic','remove_shared']:
    R.l2=deepcopy(g)
    nodes=R.l2['nodes']
    if variant=='remove_shared':
        nodes.pop('X216ae7dc')
        R.l2['links']=[l for l in g['links'] if l['source'] in nodes and l['target'] in nodes]
    else:
        for kind,cid,term in dropped:
            if kind=='generic_term' and cid in nodes and (variant=='restore_generic' or cid=='X2909f040'):
                nodes[cid]['terms'].append(term)
    outcomes={}
    for i,b in base.items():
        res,parts=trace(' . '.join(rw[i]) or q[i][1])
        top=res['top']['D']
        def recall(v):
            return len(set(b['targets'])&{'BLHS:'+a for a in v[:5]})/len(b['targets'])
        outcomes[i]=dict(top=top,r5=recall(top),delta=recall(top)-recall(b['top']['D']),
                         activated=sorted(set(res['active'])-set(b['active'])))
    report[variant]=dict(r5=mean(x['r5'] for x in outcomes.values()),cases=outcomes)
    print(variant,report[variant]['r5'],{i:x['delta'] for i,x in outcomes.items() if x['delta']},
          sum('X2909f040' in x['activated'] for x in outcomes.values()))
save('probes.json',report)
