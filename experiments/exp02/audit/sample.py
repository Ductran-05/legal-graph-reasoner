from pathlib import Path
import csv, random, unicodedata, subprocess
here=Path(__file__).resolve().parent
def load(name):
    with (here.parent/'results'/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
import hashlib
assert hashlib.sha256((here.parent/'results/candidates.csv').read_bytes()).hexdigest()=='dbbe995efb61b92e1ad740fd5ed1ba38d51824cc375166f26927f7d863ee3bf4', 'Dữ liệu gốc đã đổi, cần gán nhãn lại'
r=load('candidates.csv')
g=random.Random(42)
sample=[x for flag in (True,False) for x in g.sample([a for a in r if bool(a[4])==flag],50)]
m={}
for n,d,a,j,b in load('mentions.csv'):m.setdefault(n,(d,a,int(j),b))
texts={}
for i,x in enumerate(sample,1):
    n=x[0];d,a,j,b=m[n]
    if d not in texts:
        path,=(here.parents[2]/'assets').glob('*/'+d+'. *.docx')
        texts[d]=unicodedata.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(path)]).decode()).split('\n')
    s=texts[d][j-1]
    pos=s.lower().find(n)
    if not n.startswith('tội '): print(i,s[max(0,pos-22):pos+len(n)+23])
# Phán đoán của Codex trên lần xuất hiện đầu. Chưa phải nhãn chuyên gia.
noise={15:'Cụm kết thúc trước vai trò',23:'Cụm dẫn nhập',39:'Cắt mất thẩm trong thẩm quyền',49:'Cắt mất năng lực',51:'Vế phụ trước từ là',55:'Cắt mất phủ định của nội dung tố cáo',57:'Thiếu điều kiện về tuổi',59:'Mệnh đề dang dở',95:'Thiếu vị ngữ'}
review={6:'Khác phụ thuộc danh sách trước',11:'Cần đọc cả biện pháp tước quyền',14:'So với dòng 18, giữ mốc đang',18:'So với dòng 14, chưa gộp',19:'Tên nhóm phụ thuộc cấp',20:'Điều kiện đếm, cần tách số',25:'Trạng thái bị áp dụng biện pháp',45:'Có thể bị cắt tại dấu phẩy',46:'Kiểm phạm vi chế tài',58:'Liệt kê nhiều nhóm',62:'Trong tên văn bản',66:'Mệnh đề phủ định',67:'Điều kiện kết hợp thời gian',74:'Gồm mốc và sự kiện',77:'Mệnh đề nhiều trạng thái',78:'Mệnh đề thời gian',79:'Cần tách chủ thể và trạng thái',80:'Hai mức độ nối bằng hoặc',83:'Thiếu loại hồ sơ',89:'Nhóm cơ quan',93:'Loại tài liệu và cơ quan lập',99:'Thuộc tính của pháp nhân'}
classes={'PERSON':[2,3,4,7,12,22,24,29,33,36,43,47,72],'ORGANIZATION':[13,37,68,96],'ACTION':[1,10,17,26,31,34,41,81,92,100],'RIGHT':[5,9,27],'SANCTION':[40],'OBLIGATION':[35],'METHOD':[44,87],'OBJECT':[30,56,69,70],'CATEGORY':[71],'LEGAL_CONCEPT':[42,50,61,64,73,90,94]}
new={x[0] for x in list(csv.reader((here.parent/'refined/candidates.csv').open(encoding='utf-8-sig')))[1:]}
from collections import Counter
counts=Counter()
with (here/'sample.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['STT','Nhóm cũ','Tên','Tệp','Đơn vị','Dòng LF','Cách lấy','Đánh giá','Kiểu đề xuất','Ghi chú','Sau sửa'])
    for i,x in enumerate(sample,1):
        n=x[0]; label='nhiễu' if i in noise else 'xem lại' if i in review else 'giữ'
        typ='LEGAL_CONCEPT' if n.startswith('tội ') else next((t for t,ids in classes.items() if i in ids),'')
        assert bool(typ)==(label=='giữ'),(i,n)
        flag='có cờ' if x[4] else 'không cờ'
        counts[flag,label,n in new]+=1
        w.writerow([i,flag,n,*m[n],label,typ,noise.get(i,review.get(i,'')),'còn' if n in new else 'loại'])
print(counts)
