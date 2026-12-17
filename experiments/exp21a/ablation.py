"""Bỏ ứng viên bổ sung, giữ nguyên điểm embedding."""
from score import *
result={}
ranks=read('ranks.json')
for name in ['full','clause']:
    diff={}
    for i,c in cases.items():
        new=ranks[i][name]
        small=[a for a in new if a in c['top']['B']]
        assert len(small)==10
        diff[i]={k:measure(v,c['targets']) for k,v in [('B10',small),('union',new)]}
    result[name]={k:mean(x[k]['R5'] for x in diff.values()) for k in ['B10','union']}
    result[name]['changes']={i:v['union']['R5']-v['B10']['R5'] for i,v in diff.items() if v['union']['R5']!=v['B10']['R5']}
    print(name,result[name])
save('ablation.json',result)
