"""Biên dịch các trường trích xuất sang tập con ontology dùng cho hai điều."""
from extract import base, groups, units, read, save, re, json, unicodedata
from collections import defaultdict
from hashlib import sha256

def norm(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().split())

seed=read(base.parent/'exp04/seed-rc1.json')['concepts']
index=defaultdict(list)
registry={}
for c in seed:
    for name in [c['name']]+c['aliases']:
        index[c['type'],norm(name)].append(c)

def concept(t,name):
    key=t,norm(name)
    choices=index[key]
    if len(choices)>1:
        choices=[c for c in choices if 'BLHS' in c['gloss']]
    if len(choices)==1:
        c=choices[0]
        cid=c['id']
        name=c['name']
    else:
        cid='draft/'+sha256('|'.join(key).encode()).hexdigest()[:12]
    registry.setdefault(cid,dict(type=t,name=name,status='candidate' if cid.startswith('draft/') else 'seed'))
    return cid

import sys
from normalize import normalize
baseline='--baseline' in sys.argv
out=base/'baseline' if baseline else base
out.mkdir(exist_ok=True)
fields={}
issues=[]
for k,src in groups.items():
    data=read(base/'raw'/(k+'.json'))
    assert data['sources']==src
    if 'reused' in data:
        from extract import payload_for
        assert payload_for(k)==payload_for(data['reused'])
        assert data['content']==read(base/'raw'/(data['reused']+'.json'))['content']
    obj=json.loads(data['content'].strip().removeprefix('```json').removesuffix('```'))
    for j,u in enumerate(src):
        fields[u]={}
        if str(j) not in obj:issues.append([u,'missing'])
        raw=obj.get(str(j),{})
        for f,values in (raw if baseline else normalize(units[u]['text'],raw)).items():
            for v in values if isinstance(values,list) else [values]:
                if not v:continue
                if not isinstance(v,str) or norm(v) not in norm(units[u]['text']):
                    issues.append([u,f,v])
                    continue
                fields[u].setdefault(f,[]).append(v)
    assert set(obj)<=set(map(str,range(len(src))))
edges=[]
types={i:'UNIT' for i in units}
def local(i,t):
    assert types.setdefault(i,t)==t
    return i

def edge(s,p,o):
    edges.append([u,s,p,o])

def money(s):
    nums=[int(x.replace('.','')) for x in re.findall(r'\d+(?:\.\d{3})+',s)]
    if len(nums)==2:return [*nums,True,'dưới' not in norm(s)]
    if len(nums)==1 and 'dưới' in norm(s):return [None,nums[0],False,False]
    if len(nums)==1 and 'trở lên' in norm(s):return [nums[0],None,True,False]
    raise ValueError(s)

def penalty(s,j):
    label=re.split(r'\s+(?:từ|đến)\s+\d',norm(s))[0]
    label=re.sub(r'^(?:có thể )?(?:bị )?phạt cải tạo','cải tạo',label)
    label=re.sub(r'^(?:có thể )?bị ','',label)
    v=local(u+'/s'+str(j),'SANCTION')
    edge(u,'HAS_SANCTION',v)
    edge(v,'INSTANCE_OF',concept('SANCTION',label))
    times=[int(x)*(12 if m=='năm' else 1) for x,m in re.findall(r'(\d+) (năm|tháng)',s)]
    if times:edge(v,'HAS_TIME',[None,times[0]] if len(times)==1 else times)
    if 'đồng' in s:edge(v,'HAS_VALUE',money(s))

for u,v in units.items():
    article=u.split('.')[0]
    line=v['text']
    if v['parent']:edge(u,'THUOC',v['parent'])
    else:
        title=concept('LEGAL_CONCEPT',line.split('. ',1)[1])
        edge(u,'MENTIONS',title)
        continue
    if v['retired']:continue
    f=fields[u]
    main=article+'.1/'
    e,p,q,x=[local(main+i,t) for i,t in zip('epqx',['EVENT','PERSON','PERSON','OBJECT'])]
    if 'tội này' in line:edge(u,'MENTIONS',title)
    for refs in re.findall(r'các điều ([\d, và]+)',line):
        for target in re.findall(r'\d+',refs):edge(u,'DAN_CHIEU',local(target,'UNIT'))
    if f.get('action') and not v['parent'].count('.'):
        edge(u,'DESCRIBES',e)
        edge(e,'HAS_ACTION',concept('ACTION',f['action'][0]))
        if f.get('actor'):edge(e,'HAS_ACTOR',p)
        if f.get('object'):
            edge(e,'HAS_OBJECT',x)
            edge(x,'INSTANCE_OF',concept('OBJECT',f['object'][0]))
        if f.get('owner'):edge(q,'OWNS',x)
    for field,t,subject,pred in [
            ('methods','METHOD',e,'HAS_METHOD'),('traits','CHARACTERISTIC',e,'HAS_CHARACTERISTIC'),
            ('consequence','CONSEQUENCE',e,'CAUSES'),('object_state','STATE',x,'HAS_STATE'),
            ('actor_state','STATE',p,'HAS_STATE')]:
        for label in f.get(field,[]):
            c=concept(t,label)
            if u.count('.')==2 and field!='actor_state':edge(u,'REQUIRES',c)
            edge(subject,pred,c)
    for field,t in [('legal','LEGAL_CONCEPT'),('repeat','CHARACTERISTIC')]:
        for label in f.get(field,[]):edge(u,'REQUIRES',concept(t,label))
    if f.get('past'):
        past=local(u+'/past','EVENT')
        edge(u,'REQUIRES',past)
        edge(past,'BEFORE',e)
        edge(past,'HAS_ACTION',concept('ACTION',f['past'][0]))
        edge(past,'HAS_OBJECT',p)
    for label in f.get('prior_action',[]):edge(u,'MENTIONS',concept('ACTION',label))
    if f.get('secondary'):
        sub=local(u+'/escape','EVENT')
        edge(u,'REQUIRES',sub)
        edge(sub,'HAS_ACTOR',p)
        edge(sub,'HAS_ACTION',concept('ACTION',f['secondary'][0]))
        for label in f.get('purpose',[]):edge(sub,'HAS_PURPOSE',concept('PURPOSE',label))
    for s in f.get('values',[]):edge(x,'HAS_VALUE',money(s))
    for j,s in enumerate(f.get('penalties',[]),1):penalty(s,j)
save(out/'frames.json',fields)
save(out/'graph.json',dict(edges=edges,registry=registry,types=types,issues=issues))
