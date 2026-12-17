"""Kiểm thử cấu trúc và toàn vẹn liên kết của exp23A/B."""
from validate import *
from schemas import facts,rules,save
from copy import deepcopy
from unicodedata import normalize
passed=[]
def ok(label,func,*args):
    func(*args)
    passed.append(label)
def reject(label,func,*args):
    try:func(*args)
    except (ValueError,jsonschema.ValidationError):passed.append(label)
    else:raise AssertionError(label)
def changed(data,path,value):
    data=deepcopy(data)
    obj=data
    for key in path[:-1]:obj=obj[key]
    obj[path[-1]]=value
    return data

assert facts==read('fact.schema.json') and rules==read('rule.schema.json')
bundle=read('rules.json')
ok('Nguồn DOCX và liên kết lớp 2',validate_rules,bundle)
mapping_ab=read('bindings.json')
for name in ['lower','upper','unknown','negative']:
    c=read('cases/'+name+'.json')
    ok('Phiếu '+name,validate_fact,c)
    for r in bundle['rules']:
        ok(name+' gắn vai trò '+r['id'],validate_binding,c,r,mapping_ab)
c=read('cases/lower.json')
ok('Câu hỏi NFD',validate_fact,changed(c,['question'],normalize('NFD',c['question'])))
for msg,path,v in [
 ('Sai đoạn',['facts',0,'evidence','span','quote'],'Không có thật'),
 ('Vượt chiều dài',['facts',0,'evidence','span','end'],999),
 ('Sai nơi xuất phát',['facts',0,'evidence','origin'],'law'),
 ('Trùng ID',['facts',0,'id'],'asset'),
 ('Ngày không tồn tại',['events',0,'occurred_on'],'2026-02-30'),
 ('Sự kiện lạ',['facts',1,'event'],'other'),
 ('Sai kiểu người',['facts',0,'atom','target'],'x'),
 ('Sai loại khái niệm',['facts',3,'atom','concept'],'deceit'),
 ('Khái niệm ngoài từ điển',['facts',3,'atom','concept'],'new'),
 ('Sai tiền',['facts',4,'atom','value'],2000001),
 ('Sai đơn vị',['facts',4,'atom','unit'],'USD'),
 ('Số âm',['facts',4,'atom','value'],-1),
 ('Cực tính sai',['facts',3,'evidence','truth'],'FALSE'),
 ('Tự thêm kết luận',['verdict'],True)]:
    reject(msg,validate_fact,changed(c,path,v))
reject('Đảo người thực hiện và chủ tài sản',validate_binding,c,bundle['rules'][0],dict(mapping_ab,**{'$a':'b','$b':'a'}))
c2=read('cases/unknown.json')
reject('Bịa số khi thiếu',validate_fact,changed(c2,['facts',4,'atom','value'],5000))
neg=read('cases/negative.json')
ev=neg['facts'][4]['evidence']
ev['truth']='TRUE'
ev['span']['start']+=6
ev['span']['quote']=ev['span']['quote'][6:]
reject('Bỏ từ không',validate_fact,neg)
for label,path,v in [
 ('Đổi điều',['source','unit'],'174.1'),('Đổi SHA',['source','sha256'],'0'*64),
 ('Trích sai',['source','quote'],'Sai'),('Gộp nhầm nguồn',['source'],bundle['rules'][1]['source']),
 ('Sai ngưỡng',['when','args',5,'bounds','lower'],1),('Sai biên',['when','args',5,'bounds','upper_closed'],True),
 ('Sai biến',['when','args',0,'atom','target'],'$z'),
 ('Vòng trực tiếp',['when'],dict(op='CALL',rule='branch_173_1')),
 ('Gọi rỗng',['when'],dict(op='CALL',rule='absent')),
 ('Kết luận vượt phạm vi',['effect','kind'],'conviction'),
 ('Thiếu khai báo giới hạn',['omitted'],[]),
 ('Thiếu toán hạng',['when'],dict(op='OR',args=[]))]:
    reject(label,validate_rules,changed(bundle,['rules',0]+path,v))
pair=deepcopy(bundle)
pair['rules'][0]['unless']=[dict(op='CALL',rule='branch_174_1')]
ok('Cấu trúc gọi chéo giả lập',validate_rules,pair)
pair['rules'][1]['unless']=[dict(op='NOT',arg=dict(op='CALL',rule='branch_173_1'))]
reject('Vòng gián tiếp qua ngoại lệ',validate_rules,pair)
for row in read('expected.json'):
    trial=read('cases/'+row['case']+'.json')
    rule=mapping(bundle['rules'])[row['rule']]
    ok('Liên kết ca kỳ vọng '+row['case']+' '+row['rule'],validate_binding,trial,rule,mapping_ab)
save('checks.json',dict(total=len(passed),passed=passed))
print('OK',len(passed))
