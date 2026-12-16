from pathlib import Path
import sys, json, re, csv
from collections import Counter
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'exp04'))
from source import read_docs,load
def read(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
# Các trường giữ nguyên văn, không yêu cầu model tạo ID.
schema={
'Định nghĩa':{'term':'thuật ngữ được định nghĩa, bỏ dấu ngoặc kép'},
'Liệt kê':{'category':'tên danh mục từ phần dẫn, bỏ bao gồm và dẫn chiếu','member':'thành viên ở dòng con, giữ nguyên cụm, tách điều kiện'},
'Phân loại':{'classes':'các lớp được phân chia'},
'Quyền':{'holder':'chủ thể quyền','right':'quyền hoặc hành động được phép'},
'Nghĩa vụ':{'duty':'nội dung nghĩa vụ'},
'Thẩm quyền':{'authority':'chủ thể có thẩm quyền'},
'Thủ tục':{'step':'hành động thủ tục','recipient':'bên nhận'},
'Thời hạn':{'duration':'khoảng thời gian'},
'Chế tài':{'sanction':'cụm hình phạt kèm mức'},
'Điều kiện':{'condition':'điều kiện áp dụng'},
'Ngoại lệ':{'exception':'đoạn ngoại lệ sau trừ','exception_type':'tên loại tội nằm trong ngoại lệ, bỏ từ là và phần mô tả phía sau'},
'Nguyên tắc':{'subjects':'từng nhóm chủ thể đầy đủ, tách hoặc, bao gồm nhóm được mở rộng','groups':'từng loại hình phạt được nhắc, bỏ số lượng'},
'Ví dụ':{'example':'đoạn ví dụ, không biến thành quy tắc'},
'Phạm vi':{'scope':'giới hạn áp dụng'},
'Hành vi':{'action':'động từ hành vi chính','mental':'trạng thái lỗi'},
'Dẫn chiếu':{'ref':'cụm dẫn chiếu nguyên văn gồm địa chỉ đích'}}
def clean(s):return re.sub(r'^(?:\d+[a-z]?\.|[a-zđ]\))\s*','',s).strip().rstrip('.;:')
def roles(text,parent,hints=()):
    s=clean(text).lower()
    p=clean(parent).lower()
    r=set(hints)&schema.keys()
    if re.match(r'^.{1,75}? là (?:biện pháp|hành vi|việc|vật|cá nhân|khi)',s) or re.match('^“.+?” .* là ',s):r.add('Định nghĩa')
    if re.search('bao gồm|gồm các',s) or re.search('bao gồm|gồm các',p) or (parent.endswith(':') and p.startswith(('các cơ quan','các tổ chức'))):r.add('Liệt kê')
    if 'có quyền' in p:r.add('Quyền')
    if 'trừ ' in s:r.add('Ngoại lệ')
    if re.search(r'(khoản|điều|chương) (?:\d|[ivxl]+\b)',s):r.add('Dẫn chiếu')
    if 'khi ' in s or 'khi ' in p:r.add('Điều kiện')
    if 'áp dụng' in s or 'có thể bị' in s:r.add('Nguyên tắc')
    if 'thì bị phạt' in s:r.update(['Hành vi','Chế tài'])
    return sorted(r)

if __name__=='__main__':
    docs=read_docs()
    index=load(base.parents[1]/'docs/design/11-chi-muc.csv')
    totals={d:Counter() for d in docs}
    lookup={}
    with (base/'roles.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Tệp','Đơn vị','Dòng','Vai trò gợi ý'])
        for d,a,k,pt,level,n,hints,preview in index:
            i='.'.join(filter(None,[a,k,pt]))
            t=docs[d][int(n)-1].strip()
            parent=lookup.get((d,i.rpartition('.')[0]),{}).get('text','')
            labels=roles(t,parent,hints.split(', '))
            lookup[d,i]=dict(doc=d,unit=i,line=int(n),text=t,parent=parent,roles=labels)
            w.writerow([d,i,n,'|'.join(labels)])
            totals[d].update(labels)
            totals[d]['total']+=1
            totals[d]['multi']+=int(len(labels)>1)
            totals[d]['empty']+=int(not labels)
    save(base/'survey.json',totals)
    save(base/'schema.json',schema)
    old=read(base.parent/'exp09/units.json')
    batch={}
    for i,v in old.items():
        if not v['parent']:continue
        item=lookup.get(('1',i),dict(doc='1',unit=i,line=v['line'],roles=[]))
        t=v['text'];p=old[v['parent']]['text']
        assert t.startswith(docs['1'][v['line']-1].strip())
        batch[i]=dict(item,text=t,parent=p,roles=roles(t,p,item['roles']))
    for d,n in enumerate([166,37,534,28,108,38,16,18,17,29],1):
        item,=[v for v in lookup.values() if v['doc']==str(d) and v['line']==n]
        batch['D'+str(d)]=item
    save(base/'sample.json',batch)
    for i,v in batch.items():print(i,v['roles'])
