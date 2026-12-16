"""So sánh đa tập cạnh, không suy ra kết luận pháp lý."""
from run import *
from collections import Counter,defaultdict
from unicodedata import normalize
import json
sample=s.read(root/'sample.json')
gold=s.read(root/'gold.json')
def canonical(row):
    return normalize('NFC',json.dumps(row,ensure_ascii=False)).casefold()
def metrics(tp,fp,fn):
    p=tp/(tp+fp) if tp+fp else None
    r=tp/(tp+fn) if tp+fn else None
    return dict(tp=tp,fp=fp,fn=fn,precision=p,recall=r,f1=2*tp/(2*tp+fp+fn) if tp+fp+fn else None)
def evaluate(control, fallback=False):
    sys.argv=['build.py']+(['--without-new-llm'] if control else [])
    from isolate import build
    if not fallback:build(control)
    prefix='control' if control else 'graph'
    g=s.read(root/(prefix+'.json'))
    if fallback:
        prefix='fallback'
        blank=s.read(root/'control.json')
        excluded=set(s.read(root/'excluded.json'))
        for e in blank['edges']:
            if e['source'] in excluded:
                g['edges'].append(e)
                for col in ['subject','object']:
                    i=e[col]
                    if isinstance(i,str) and i in blank['registry']:
                        g['registry'][i]=blank['registry'][i]
        s.save(root/'fallback.json',g)
    nodes=g['registry']
    def label(v):
        return nodes[v]['name'] if isinstance(v,str) and v in nodes else v
    bykey=defaultdict(list)
    for edge in g['edges']:
        k=edge['source']
        assert sample[k]['unit']==edge['unit'] and sample[k]['doc']==edge['doc']
        bykey[k].append([edge['predicate'],label(edge['subject']),label(edge['object'])])
    tp=[];fp=[];fn=[];exact=[]
    for k,rows in gold.items():
        pending={canonical(row):row for row in rows}
        assert len(pending)==len(rows)
        extras=[]
        for row in bykey[k]:
            if pending.pop(canonical(row),None) is not None:tp.append([k]+row)
            else:extras.append([k]+row)
        fp.extend(extras)
        fn.extend([[k]+row for row in pending.values()])
        if not pending and not extras:exact.append(k)
    total=metrics(len(tp),len(fp),len(fn))
    per_type={p:metrics(*(sum(z[1]==p for z in arr) for arr in (tp,fp,fn))) for p in sorted({z[1] for z in tp+fp+fn})}
    per_doc={d:metrics(*(sum(sample[z[0]]['doc']==d for z in arr) for arr in (tp,fp,fn))) for d in sorted({v['doc'] for v in sample.values()})}
    groups=defaultdict(list)
    for i,n in nodes.items():groups[canonical([n['type'],' '.join(n['name'].split())])].append(i)
    collisions=[v for v in groups.values() if len(v)>1]
    report=dict(total=total,by_type=per_type,by_doc=per_doc,exact=exact,matched=tp,extra=fp,missing=fn,
                empty=[k for k in sample if not bykey[k]],concepts=len(nodes),duplicates=collisions,
                duplicate_rate=(len(nodes)-len(groups))/len(nodes) if nodes else None)
    s.save(root/('fallback-report.json' if fallback else 'control-report.json' if control else 'report.json'),report)
    print(prefix,total,len(exact),len(report['empty']),len(nodes),collisions)
if __name__=='__main__':
    evaluate(True)
    evaluate(False)
    evaluate(False,True)
    verify()
