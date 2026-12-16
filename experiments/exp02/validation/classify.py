"""Phân luồng thử nghiệm. Không cập nhật registry."""
import csv,random,json,re
from pathlib import Path
from collections import Counter,defaultdict
out=Path(__file__).resolve().parent
def read(path):
    with (out.parent/path).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def save(name,header,data):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(data)
rows=read('refined/candidates.csv')
prior={r[2]:r for r in read('audit/sample.csv')}
seed=json.loads((out.parents[2]/'docs/design/12-seed.json').read_text())['concepts']
types={x['id']:x['type'] for x in seed}
sources=defaultdict(list)
for n,*ref in read('refined/mentions.csv'):sources[n].append(ref)
allowed=set(re.findall(r'\b[A-Z][A-Z_]+\b',(out.parents[2]/'docs/design/10-ontology-v1.md').read_text().split('Trong bảng dưới')[0]))|{'RIGHT','CATEGORY'}
patterns=[
('TIME','thời hạn|thời hiệu|thời điểm|thời gian|ngày bắt đầu'),
('CONSEQUENCE','thiệt hại|hậu quả|tổn thất'),
('RIGHT','quyền'),
('OBLIGATION','nghĩa vụ|trách nhiệm bồi thường'),
('PERSON','người|cá nhân|bị cáo|bị can|bị hại|thẩm phán|kiểm sát viên|điều tra viên|luật sư|anh ruột|em ruột|cha mẹ'),
('ORGANIZATION','cơ quan|hội đồng|viện kiểm sát|tòa án|tổ chức chính trị|ủy ban|công an|doanh nghiệp|pháp nhân'),
('OBJECT','vật|tài sản|văn bản|biên bản|giấy tờ|hồ sơ|dữ liệu|tiền|tang vật|chứng cứ'),
('SANCTION','phạt tù|phạt tiền|hình phạt|tịch thu|trục xuất|cảnh cáo'),
('ACTION','hành vi|xâm phạm|chiếm đoạt|sử dụng|lợi dụng|giải quyết|tiếp nhận|cản trở|giao nộp|mua bán|cưỡng ép|tố giác|xử phạt'),
('METHOD','dùng thủ đoạn|thủ đoạn'),
('LEGAL_CONCEPT','tội|hợp đồng|giao dịch|sở hữu|thừa kế|di chúc|năng lực|quan hệ|vi phạm|biện pháp|trách nhiệm|tin báo|thẩm quyền'),
('LOCATION','nơi cư trú|địa điểm'),
('CHARACTERISTIC','phạm tội|tính chất')]
def classify(n,ids,flags):
    tags=set(t for *_,s in sources[n] for t in s.split(','))
    if ids:
        ts={types[i] for i in ids.split(',')}
        return 'xem lại' if ',' in ids else 'giữ', '/'.join(sorted(ts)), 'đối chiếu seed theo tên'
    if n in prior:
        x=prior[n]
        return x[7],x[8] or 'UNRESOLVED',x[9] or 'mẫu cũ'
    if 'tội danh' in tags:return 'giữ','LEGAL_CONCEPT','tiêu đề tội danh'
    if re.search(r'\b(sau đây gọi|quy định tại|theo quy định của|có ít nhất|là một trong)\b|^(một trong|trường hợp khác|biết rõ của|biết của)\b| (là|được|của|với|theo|bao gồm|phải|đang)$',n):
        return 'nghi nhiễu','UNRESOLVED','câu dẫn hoặc cụm cắt dở'
    t='CATEGORY' if 'nhóm' in tags else next((t for t,p in patterns if re.match('(?:'+p+r')\b',n)),'UNRESOLVED')
    if t=='UNRESOLVED':return 'xem lại',t,'chưa đủ căn cứ gán kiểu'
    if flags or len(n.split())>9 or re.search(r',|\b(không|chưa|đã|đang|nếu|khi|hoặc|phải|khác|sau khi)\b',n):
        return 'xem lại',t,'kiểm tra phạm vi hoặc mệnh đề'
    return 'giữ',t,'kiểu theo dấu hiệu từ vựng'
result={}
for n,count,docs,ids,flags,near in rows:
    status,t,reason=classify(n,ids,flags)
    assert t in allowed or t=='UNRESOLVED',t
    result[n]=[n,status,t,reason,ids,flags,near,count,*sources[n][0][:3]]
assert len(result)==1084
header=['Tên','Phân luồng','Kiểu dự kiến','Căn cứ','Seed','Cờ','Tên gần','Số dòng','Tệp mẫu','Đơn vị','Dòng LF']
save('all.csv',header,result.values())
print(Counter(x[1] for x in result.values()),Counter(x[2] for x in result.values()))
pool=[n for n in result if n not in prior and not result[n][4]]
preview=set(random.Random(20261216).sample(pool,50))
test=random.Random(20261217).sample([n for n in pool if n not in preview],40)
if not (out/'labels.csv').exists():
    for i,n in enumerate(test,1):print(i,n)
else:
    labels=read('validation/labels.csv')
    assert [r[0] for r in labels]==test
    checked=[]
    for n,gold,why in labels:
        status,typ=result[n][1:3]
        checked.append([n,gold,why,status,typ,*result[n][-3:]])
    save('check.csv',['Tên','Nhãn đọc nguồn','Lý do','Phân luồng','Kiểu','Tệp','Đơn vị','Dòng LF'],checked)
    print(Counter((x[3],x[1]) for x in checked))
    print([x[:5] for x in checked if x[3]=='giữ' and x[1]!='giữ'])
    # Hậu kiểm sau khi ghi nhận chỉ số ban đầu. Không dùng lại mẫu này để báo điểm mới.
    import subprocess,unicodedata
    docs={}
    final=[]
    for row in result.values():
        r=row.copy()
        if r[1]=='giữ' and r[2] in ('PERSON','ACTION'):
            for d,unit,j,method in sources[r[0]]:
                if 'vế định nghĩa' not in method:continue
                if d not in docs:
                    path,=(out.parents[2]/'assets').glob('*/'+d+'. *.docx')
                    docs[d]=unicodedata.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(path)]).decode()).split('\n')
                s=' '.join(docs[d][int(j)-1].lower().split())
                if re.search(re.escape(r[0])+r' là (?:đã |người |cá nhân |tổ chức )',s) and (r[2]=='ACTION' or r[0].endswith('tuyên bố')):
                    r[1]='xem lại'
                    r[3]=f'Kiểm tra vế sau từ là ở tệp {d}, {unit}, dòng {j}'
                    break
        final.append(r)
    save('final.csv',header,final)
    print(Counter(r[1] for r in final))
    assert len(set(r[0] for r in final))==1084
    assert all(r[1]!='giữ' for r in final if r[0] in ('người bị tuyên bố','sử dụng lao động','phạt tiền'))

    for status,file in [('giữ','keep'),('xem lại','review'),('nghi nhiễu','noise')]:
        save(file+'.csv',header,[r for r in final if r[1]==status])
