from source import *
import random,copy,hashlib,numpy as np
from collections import defaultdict,Counter
docs=read_docs()
emb=here.parent/'exp03'
base=json.loads((root/'docs/design/12-seed.json').read_text())
seed=copy.deepcopy(base)
seed['version']='1.0-rc1'
items=seed['concepts']
v=np.load(emb/'vectors.npz')
vec=dict(zip(v['names'],v['vectors']))
short={x[0]:x[1] for x in load(prev/'adjudication/shortlist.csv')}
assert list(short)==list(vec)
mentions=load(prev/'refined/mentions.csv')
old={norm(x['name']) for x in items}
def line(d,j):return docs[str(d)][int(j)-1].strip()
def clean(s):return norm(re.sub(r'\[\d+\]','',s))
def ref(d,a,j,n):return dict(doc=int(d),unit=a,line=int(j),mention=n)
def add(n,t,d,a,j,kind):
    s=line(d,j)
    assert n in clean(s)
    # Mã đề xuất có khóa nguồn ổn định, không thay ID đã tồn tại.
    text=re.sub(r'\[\d+\]','',s)
    match=re.search(re.escape(n).replace(r'\ ',r'\s+'),text,re.I)
    assert match
    label=' '.join(match[0].split())
    items.append(dict(id=f'P-{d}-{a}',name=label,type=t,status='proposed',aliases=[],
        basis=kind,gloss=('Tên tội danh' if kind=='heading' else 'Thuật ngữ có giải thích')+' tại '+base['documents'][d]+' · '+a,
        evidence=s,references=[ref(d,a,j,n)]))
for n,d,a,j,t in sorted(mentions,key=lambda x:(int(x[1]),int(x[3]))):
    if n not in short or n in old:continue
    if 'tội danh' in t:
        assert clean(line(d,j)).endswith(n)
        add(n,'LEGAL_CONCEPT',d,a,j,'heading')
    elif t=='vế định nghĩa' and (d,a.split('.')[0]) in {('1','8'),('1','9'),('1','17'),('2','4'),('3','20'),('3','21'),('4','2')}:
        if 'sau đây gọi' in n or n=='người đồng phạm':continue
        add(n,short[n],d,a,j,'definition')
assert len({x['id'] for x in items})==len(items)
assert items[:24]==base['concepts']
byname=defaultdict(list)
for c in items:
    byname[norm(c['name'])].append(c['id'])
    for f in c['references']:assert norm(f['mention']) in clean(line(f['doc'],f['line']))
assert {n for n,ids in byname.items() if len(ids)>1}=={'phạt tiền'}
dump('seed-rc1.json',seed)
write('entries.csv',['ID','Tên','Kiểu','Trạng thái','Căn cứ','Tệp','Đơn vị','Dòng LF'],([c['id'],c['name'],c['type'],c['status'],c.get('basis','seed'),f['doc'],f['unit'],f['line']] for c in items for f in c['references']))
# Lưu các tên bị loại và các đề cập khớp trong exp02.
missing=[n for n in short if n not in byname]
bad={'quyền nhân dân','người được đại diện là cá nhân chết'}
write('pending.csv',['Tên','Kiểu cũ','Xử lý'],([n,short[n],'trích lại' if n in bad else 'chờ duyệt'] for n in missing))
rows=load(emb/'review42.csv')
selected=[x for x in rows if x[4]=='REVIEW']
notes=[
'Giữ riêng. BLTTHS 355 và 361 có đối tượng xét xử khác nhau. Không rút gọn tên tự động.',
'Giữ riêng. Cần biết quy định bị vi phạm và lợi ích bị xâm phạm.',
'Ứng viên tra cứu theo phạm vi tệp 4. Đề xuất C0011 cho cụm dài khi phù hợp Điều 2 khoản 1. Không gán tự động.',
'Giữ riêng. Các đoạn mô tả hành vi, chưa có căn cứ đồng nhất nghĩa trên mọi nguồn.',
'Giữ riêng. Cụm ngắn cần phần dẫn để xác định phạm vi.',
'Tách vai chiếm hữu và trạng thái tại thời điểm xét. Không xóa từ đang khi ghép.',
'Chỉ mở rộng truy vấn khi có ngữ cảnh tố giác tội phạm. Không gán bí danh toàn cục.']
g=random.Random(16)
pool=load(emb/'new.csv')
sample=g.sample([x for x in pool if .85<=float(x[2])<.90],10)+g.sample([x for x in pool if float(x[2])<.85],10)
why=['Phân biệt biện pháp với danh mục','Đối chiếu BLDS 21.1. Cùng điều kiện tuổi trong ngữ cảnh này, thử mở rộng truy vấn có phạm vi.','Khác vai trò','Khác tên tội danh','Khác điều kiện chủ thể','Trích lại cụm B vì cắt mất chữ chính','Phân biệt hai quyền','Giữ điều kiện nghề nghiệp','Khác vai trong giám hộ','Phân biệt tổng thể và loại thiệt hại','Khác tên tội danh','Khác biện pháp và phạm vi','Đảo chiều áp dụng và chấm dứt','Khác loại phương tiện','Phạm vi danh mục khác nhau','Khác đối tượng','Phân biệt chủ thể quyền','Tách điều kiện về người được đại diện','Khác loại cơ sở','Khác loại vi phạm và mức độ']
checks=[(x[1],x[2],x[3],note) for x,note in zip(selected,notes)]+[(x[0],x[1],x[2],note) for x,note in zip(sample,why)]
assert len(checks)==27
write('review.csv',['STT','A','B','Cosine','Đề xuất theo nguồn'],([i,*x] for i,x in enumerate(checks,1)))
target={n for x in checks for n in x[:2]}
evidence=[]
for n,d,a,j,t in mentions:
    if n in target:
        s=line(d,j)
        assert n in clean(s)
        if n=='quyền nhân dân':assert 'chính quyền nhân dân' in clean(s)
        evidence.append([n,d,a,j,s])
assert target=={x[0] for x in evidence}
write('evidence.csv',['Tên','Tệp','Đơn vị gần nhất','LF','Nguyên dòng NFC'],evidence)
print(len(items),Counter(x.get('basis','seed') for x in items),len(missing),len(evidence))
print([(c['name'],c['type']) for c in items if c.get('basis')=='definition'])
print('missing vectors',set(byname)-set(vec))
from lookup import encode,search
if (here/'extra.npy').exists():extra=np.load(here/'extra.npy')
else:
    extra=encode(['phạt tiền'])[0];np.save(here/'extra.npy',extra)
vec['phạt tiền']=extra
matrix=np.stack([vec[norm(x['name'])] for x in items])
assert np.allclose(np.linalg.norm(matrix,axis=1),1,atol=1e-5)
np.savez_compressed(here/'index.npz',ids=[x['id'] for x in items],names=[norm(x['name']) for x in items],vectors=matrix,docs=[','.join(sorted({str(f['doc']) for f in x['references']})) for x in items])
assert search('  PHẠT   TIỀN ')['status']=='AMBIGUOUS'
assert search('Phạt tiền',1)['ids']==['C0001']
assert search('Phạt tiền',6)['ids']==['C0015']
assert search('Tự thú')['ids']!=search('Đầu thú')['ids']
for c in items:assert c['id'] in search(c['name'])['ids']
print('OK')
