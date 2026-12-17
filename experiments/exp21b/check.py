from score import *
from repair import repair_prompt
ranks=read('ranks.json')
report=read('report.json')
rows=list(csv.DictReader((root/'audit.csv').open(encoding='utf-8-sig')))
assert len(rows)==155
metrics=[];calls=Counter();usage=Counter()
for i,c in cases.items():
    fs=sorted((root/'raw').glob(i+'-*'))
    first=read(fs[0])
    assert fs[0].stem.endswith('-0')
    usage.update({k:v for k,v in first['usage'].items() if isinstance(v,int)})
    f=next(f for f in fs if valid(i,read(f)))
    calls[f.stem.split('-')[1]]+=1
    obj=read(f)
    if 'repair_sha' in obj:
        txt,aliases=repair_prompt(i)
        assert obj['repair_sha']==hashlib.sha256(txt.encode()).hexdigest()
        assert [aliases[k] for k in parse({'content':obj['original']})['rank']]==ranks[i]['llm']
    rank=ranks[i]['llm']
    assert len(set(rank))==10 and set(rank)<=set(c['union'])
    for row in [r for r in rows if r['qid']==i]:
        a=rank[int(row['rank'])-1]
        assert row['article']==a
        if row['unit']:assert row['unit'] in docs(i)[a]
        if row['span']:
            lo,hi=json.loads(row['span'])
            assert question(i)[lo:hi]==unicodedata.normalize('NFC',parse(obj)['details'][int(row['rank'])-1]['fact'].strip())
    metrics.append(measure(rank if valid(i,first) else ranks[i]['clause'],c['targets']))
targets=list(csv.DictReader((root/'targets.csv').open(encoding='utf-8-sig')))
assert len(targets)==50
for cut in (3,5,10):
    val=mean(sum(int(r['llm'] or 999)<=cut for r in targets if r['qid']==i)/len(c['targets']) for i,c in cases.items())
    assert abs(val-report['summary']['all']['llm']['R'+str(cut)])<1e-8
result={k:mean(v[k] for v in metrics) for k in metrics[0]}
save('fallback.json',dict(attempts=calls,usage=usage,metrics=result))
print(calls,usage,result)
