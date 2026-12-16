"""Thử nghiệm theo chức năng. Không đọc đáp án hoặc báo cáo."""
from survey import base,read,save,schema,clean,re,json
from hashlib import sha256
from collections import defaultdict

sample=read(base/'sample.json')
import sys
control='--without-new-llm' in sys.argv
frames={}
issues=[]
def norm(s):return ' '.join(s.split()).casefold()
for path in sorted((base/'raw').glob('*.json')):
    raw=read(path)
    assert raw['finish']=='stop' and raw['content'],path
    try:
        result=json.loads(raw['content'].strip().removeprefix('```json').removesuffix('```'))
    except json.JSONDecodeError:
        issues.append([raw['keys'],'invalid_json'])
        result={}
    assert set(result)<=set(raw['keys'])
    for k in raw['keys']:
        v=sample[k]
        frames[k]=defaultdict(list)
        allowed={f for role in v['roles'] for f in schema[role]}
        if k not in result:issues.append([k,'missing'])
        for f,vals in result.get(k,{}).items():
            src=v['text']+(' '+v['parent'] if f in ['holder','category'] else '')
            for val in vals if isinstance(vals,list) else [vals]:
                if f in allowed and isinstance(val,str) and val.strip() and norm(val) in norm(src):
                    frames[k][f].append(val.strip())
                else:issues.append([k,f,val])
assert frames.keys()==sample.keys()
seed=read(base.parent/'exp04/seed-rc1.json')['concepts']
old=read(base.parent/'exp09/frames.json')
registry={}
edges=[]
def concept(name,t=None):
    matches=[c for c in seed if norm(c['name'])==norm(name) and (not t or c['type']==t)]
    if len(matches)>1:
        matches=[c for c in matches if any(str(r['doc'])==doc for r in c['references'])]
    if len(matches)==1:
        c=matches[0]
        i,t,name=c['id'],c['type'],c['name']
    else:
        t=t or 'LEGAL_CONCEPT'
        i='draft/'+sha256((t+'|'+norm(name)).encode()).hexdigest()[:12]
    registry.setdefault(i,dict(name=name,type=t))
    return i

def edge(s,p,o,**meta):
    row=dict(source=k,doc=doc,unit=unit,subject=s,predicate=p,object=o,**meta)
    if row not in edges:edges.append(row)

def sanctions():
    f0=old[k]
    scope=unit.split('.')[0]+'.1/'
    e,p,x,q=[scope+i for i in 'epxq']
    if f0.get('actor'):
        edge(k,'DESCRIBES',e)
        edge(e,'HAS_ACTOR',p)
        for a in f0.get('action',[]):edge(e,'HAS_ACTION',concept(a,'ACTION'))
        if f0.get('object'):
            edge(e,'HAS_OBJECT',x)
            edge(x,'INSTANCE_OF',concept(f0['object'][0],'OBJECT'))
        if f0.get('owner'):edge(q,'OWNS',x)
        for value in f.get('mental',[]) or f0.get('traits',[]):
            if norm(value) in ['vô ý','cố ý']:edge(p,'HAS_STATE',concept(value,'MENTAL_STATE'))
            else:edge(e,'HAS_CHARACTERISTIC',concept(value,'CHARACTERISTIC'))
    for amount in f0.get('values',[]):
        n=[int(i.replace('.','')) for i in re.findall(r'\d+(?:\.\d{3})+',amount)]
        if len(n)==2:edge(x,'HAS_VALUE',[*n,True,'dưới' not in amount],measure='VND')
        elif len(n)==1 and 'trở lên' in amount:edge(x,'HAS_VALUE',[n[0],None,True,False],measure='VND')
        else:issues.append([k,'amount',amount])
    for j,value in enumerate(f0.get('penalties',[]),1):
        label=re.split(r' (?:từ|đến) \d',value)[0]
        label=re.sub('^phạt (?=cảnh cáo|cải tạo)','',label)
        local=k+'/s'+str(j)
        edge(k,'HAS_SANCTION',local)
        edge(local,'INSTANCE_OF',concept(label,'SANCTION'))
        times=[int(n)*(12 if u=='năm' else 1) for n,u in re.findall(r'(\d+) (tháng|năm)',value)]
        if times:edge(local,'HAS_TIME',times if len(times)>1 else [None,times[0]],measure='month')

for k,v in sample.items():
    doc,unit=v['doc'],v['unit']
    line,parent=clean(v['text']),clean(v['parent'])
    roles=v['roles']
    f={} if control else frames[k]
    if 'Ví dụ' in roles:continue
    if 'Định nghĩa' in roles and ' là ' in line:
        term=line.split(' là ',1)[0]
        quoted=re.match('“([^”]+)”',term)
        if quoted:term=quoted[1]
        if len(term)<85 and 'không phải chịu' not in line:
            edge(concept(term),'DEFINED_IN',k,definition=line.split(' là ',1)[1])
    if 'Liệt kê' in roles and re.match(r'^[a-zđ]\)',v['text']):
        category=re.split(' bao gồm| quy định tại',parent)[0]
        parts=re.split(r', (?=khi |nếu |trừ )',line,1)
        edge(concept(parts[0]),'MEMBER_OF',concept(category,'CATEGORY'),condition=parts[1] if len(parts)>1 else None)
    if 'Nguyên tắc' in roles and 'Liệt kê' not in roles:
        groups=[]
        for name in f.get('groups',[]):
            if 'hình phạt' in norm(name):groups.append(name)
            else:issues.append([k,'group_type',name])
        for name in f.get('subjects',[])+groups:
            for part in name.split(' hoặc '):
                edge(k,'MENTIONS',concept(part))
    if 'Dẫn chiếu' in roles:
        for group in re.finditer(r'các điều ([0-9, và]+) của ([^.;]+)',line):
            for number in re.findall(r'\d+',group[1]):
                edge(k,'DAN_CHIEU',number,scope_text=group[2],context='main')
        for m in re.finditer(r'(?:khoản (\d+) )?Điều (này|\d+)|Chương [IVX]+',line):
            target=m[0] if m[0].startswith('Chương') else (unit.split('.')[0] if m[2]=='này' else m[2])
            if m[1]:target+='.'+m[1]
            edge(k,'DAN_CHIEU',target,context='exception' if 'trừ ' in line[:m.start()] else 'main',scope_text=line[m.end():][:60])
    if 'Ngoại lệ' in roles and 'trừ ' in line:
        exception=line.split('trừ ',1)[1]
        candidates=f.get('exception_type',[])
        for name in candidates:
            if norm(name) in norm(exception):
                edge(k,'REQUIRES',concept(name),context='exception',evidence=exception)
    if 'Quyền' in roles and ' có quyền' in parent:
        edge(concept(parent.split(' có quyền')[0]),'HAS_RIGHT',concept(line,'RIGHT'))
    if 'Điều kiện' in roles and 'phát sinh khi' in parent:
        edge(k,'REQUIRES',concept(line),context=parent)
    if 'Chế tài' in roles and 'Hành vi' in roles and k in old and old[k].get('penalties'):
        sanctions()
save(base/'frames.json',frames)
save(base/('control.json' if control else 'graph.json'),dict(registry=registry,edges=edges,issues=issues))
