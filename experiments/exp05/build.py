"""Mã hóa thủ công hai điều, không phải parser tổng quát."""
import json, re, unicodedata, csv
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
exp=base.parent
lines=unicodedata.normalize('NFC',(exp/'exp01/src/blhs.txt').read_text()).split('\n')
rc={x['id']:x for x in json.loads((exp/'exp04/seed-rc1.json').read_text())['concepts']}
def emit(target,obj):
    (base/target).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
nodes={}; edges=[]; units={}
def node(i,t,name,kind='local',**data):
    n=dict(id=i,type=t,name=name,kind=kind,**data)
    assert nodes.setdefault(i,n)==n
    return i
def concept(i,t,name):
    return node('tmp/'+i,t,name,'proposal',status='NEW')
def seed(i):
    return node(i,rc[i]['type'],rc[i]['name'],'seed',status='REVIEW_EXISTING')
def edge(s,p,o,role='mô tả',group='',**kw):
    eid=f'{unit}#{1+sum(e["source"]==unit for e in edges)}'
    edges.append(dict(id=eid,subject=s,predicate=p,object=o,source=unit,
                      context=group or unit,role=role,polarity=True,**kw))
def local(tag,t,label,**kw):return node(unit+'/'+tag,t,label,scope=unit,**kw)
def value(subject,tag,lo,hi,metric,measure='VND',closed=False,group=''):
    label=(str(lo) if lo is not None else '…')+' – '+(str(hi) if hi is not None else '…')+' '+measure
    v=local(tag,'QUANTITY',label,lower=lo,upper=hi,lower_closed=lo is not None,upper_closed=closed)
    edge(subject,'HAS_VALUE',v,'đại lượng',group,metric=metric,measure=measure)
def penalty(tag,label,lo=None,hi=None,money=False):
    v=local(tag,'SANCTION',label)
    edge(unit,'HAS_SANCTION',v,'tùy nghi' if k==5 else 'khung',unit+'/penalties',selection='theo nguyên văn' if k==5 else 'lựa chọn')
    edge(v,'INSTANCE_OF',seed('C0001') if money else concept(tag,'SANCTION',label))
    if money:value(v,'fine-amount',lo,hi,'mức phạt tiền',closed=True)
    elif hi:
        time=local(tag+'-period','TIME',f'{lo or "…"} – {hi} tháng',months=[lo,hi],upper_closed=True)
        edge(v,'HAS_TIME',time)
def condition(tag,t,label):
    obj=concept(tag,t,label)
    edge(unit,'REQUIRES',obj,'nhánh điều kiện',f'{a}.{k}/alternatives')
    return obj

act=concept('take','ACTION','Chiếm đoạt')
for a,start,end in [(172,1221,1241),(174,1264,1286)]:
    k=0
    first=len(edges)
    for j in range(start,end+1):
        s=lines[j-1].strip()
        point=''
        if j==start:unit=str(a);parent=None
        elif s[0].isdigit():
            k=int(s[0]);unit=f'{a}.{k}';parent=str(a)
        else:
            point=s[0];unit=f'{a}.{k}.{point}';parent=f'{a}.{k}'
        retired='được bãi bỏ' in s
        units[unit]=dict(line=j,text=s,parent=parent,retired=retired)
        node(unit,'UNIT',unit,'source')
        if parent:edge(unit,'THUOC',parent,'cấu trúc')
        if retired:continue
        if not k:
            edge(unit,'MENTIONS',seed(f'P-1-{a}'),'tội danh')
        elif not point:
            if k==1:
                e=local('e','EVENT','Hành vi hiện tại')
                actor=local('p','PERSON','Người thực hiện')
                owner=local('q','PERSON','Người khác')
                obj=local('x','OBJECT','Tài sản đang xét')
                edge(unit,'DESCRIBES',e)
                edge(e,'HAS_ACTOR',actor)
                edge(e,'HAS_ACTION',act)
                edge(e,'HAS_OBJECT',obj)
                edge(owner,'OWNS',obj)
                edge(obj,'INSTANCE_OF',seed('C0006'))
                if a==172:edge(e,'HAS_CHARACTERISTIC',concept('open','CHARACTERISTIC','Công nhiên'))
                else:edge(e,'HAS_METHOD',concept('fraud','METHOD','Thủ đoạn gian dối'))
                value(obj,'middle',2000000,50000000,'trị giá tài sản',group=unit+'/range')
                value(obj,'low',None,2000000,'trị giá tài sản',group=unit+'/low')
                penalty('reform','Cải tạo không giam giữ',None,36)
                penalty('prison','Phạt tù',6,36)
                units[unit]['branches']=[{'range':unit+'/middle'},{'range':unit+'/low','one_of':[unit+'.'+p for p in 'abcd']}]
            elif k in (2,3,4):
                lo,hi={2:(24,84),3:(84,180),4:(144,240)}[k]
                penalty('prison','Phạt tù',lo,hi)
                if 'tù chung thân' in s:penalty('life','Tù chung thân')
            else:
                penalty('fine','Phạt tiền',10000000,100000000,True)
                if a==174:
                    penalty('ban','Cấm đảm nhiệm chức vụ, cấm hành nghề hoặc làm công việc nhất định',12,60)
                    penalty('confiscate','Tịch thu một phần hoặc toàn bộ tài sản')
        elif k==1:
            if point in 'ab':
                past=local('past','EVENT','Sự kiện quá khứ')
                edge(unit,'REQUIRES',past,'nhánh điều kiện',f'{a}.1/alternatives')
                edge(past,'BEFORE',e)
                edge(past,'HAS_ACTION',seed('C0012') if point=='a' else concept('convict','ACTION','Kết án'))
                # Người đang xét là người chịu xử lý.
                edge(past,'HAS_OBJECT',actor,'người chịu xử lý')
                edge(unit,'REQUIRES',concept('repeat','CHARACTERISTIC','Còn vi phạm'),'đồng thời')
                if point=='a':edge(unit,'MENTIONS',act,'hành vi bị xử phạt trước')
                else:
                    edge(actor,'HAS_STATE',concept('record','STATE','Chưa được xóa án tích'),'trạng thái theo điểm b')
                    edge(unit,'MENTIONS',seed(f'P-1-{a}'),'tội này',unit+'/prior')
                    for target in re.findall(r'\d{3}',s):
                        edge(unit,'DAN_CHIEU',node(target,'UNIT',target,'source'),'tội được dẫn chiếu',unit+'/prior')
            elif point=='c':
                edge(e,'CAUSES',condition('impact','CONSEQUENCE','Ảnh hưởng xấu đến an ninh, trật tự, an toàn xã hội'),'trong nhánh c')
            else:
                edge(obj,'HAS_STATE',condition('livelihood','STATE','Phương tiện kiếm sống chính của người bị hại và gia đình họ'),'trong nhánh d')
        elif 'đồng' in s:
            lo,hi={2:(50000000,200000000),3:(200000000,500000000),4:(500000000,None)}[k]
            value(obj,'amount',lo,hi,'trị giá tài sản')
        else:
            label=re.sub(r'^[a-zđ]\) |[.;]$','',s)
            if label.startswith('Tái phạm'):condition('danger','LEGAL_CONCEPT',label)
            elif label.startswith('Hành hung'):
                ev=local('escape','EVENT','Hành vi để tẩu thoát')
                edge(unit,'REQUIRES',ev,'nhánh điều kiện')
                edge(ev,'HAS_ACTOR',actor)
                edge(ev,'HAS_ACTION',concept('attack','ACTION','Hành hung'))
                edge(ev,'HAS_PURPOSE',concept('escape','PURPOSE','Tẩu thoát'))
            elif label.startswith('Chiếm đoạt'):
                edge(obj,'HAS_STATE',condition('aid','STATE','Hàng cứu trợ'),'trong nhánh')
            else:
                for idx,part in enumerate(label.split(' hoặc ')):
                    t='METHOD' if part.lower().startswith(('lợi dụng','dùng')) else 'CHARACTERISTIC'
                    v=condition(part.lower(),t,part)
                    edge(e,'HAS_METHOD' if t=='METHOD' else 'HAS_CHARACTERISTIC',v,'trong nhánh')
    emit(str(a)+'.json',edges[first:])
for u,data in units.items():
    if re.fullmatch(r'\d+\.[234]',u):
        data['one_of']=[x for x,v in units.items() if v['parent']==u and not v['retired']]
graph=dict(document='BLHS 135/VBHN-VPQH 05/09/2025',nodes=nodes,units=units,triples=edges)
emit('graph.json',graph)
print(len(nodes),len(edges),Counter(x['kind'] for x in nodes.values()))
with (base/'template.html').open() as f:
    (base/'index.html').write_text(f.read().replace('__DATA__',json.dumps(graph,ensure_ascii=False).replace('</','<\\/')))
with (base/'concepts.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['ID','Tên','Kiểu','Trạng thái','Nguồn BLHS'])
    for i,n in nodes.items():
        if n['kind'] in ('proposal','seed'):
            w.writerow([i,n['name'],n['type'],n['status'],', '.join(sorted({x['source'] for x in edges if x['object']==i}))])
