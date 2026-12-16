"""Phiếu tham chiếu thủ công. @ là đơn vị hiện tại, $ là toàn văn nội dung."""
from prepare import *
data=s.read(root/'draft.json')
gold={k:[] for k in data}
def add(k,p,a,b):
    text=s.clean(data[k]['text'])
    def val(x):return {'@':k,'$':text}.get(x,x)
    gold[k].append([p,val(a),val(b)])
for k,term in {
 '1-3':'Người có chức vụ','2-0':'Cơ quan điều tra cấp tỉnh','3-0':'Vật chia được',
 '4-0':'Đối tượng bị áp dụng biện pháp xử lý hành chính',
 '7-2':'Người khuyết tật nặng hoặc khuyết tật đặc biệt nặng','8-0':'Người có chức vụ',
 '8-3':'Do một hình thức khác','9-0':'Thiệt hại phải được bồi thường toàn bộ',
 '9-4':'Sự kiện bất khả kháng'}.items():add(k,'DEFINED_IN',term,'@')
for k,cat in {
 '1-1':'Các hình thức cấm huy động vốn','2-1':'Nội dung chính của văn bản đề nghị tha tù trước thời hạn',
 '3-1':'Bất động sản','4-1':'Các biện pháp khắc phục hậu quả',
 '4-2':'Hồ sơ đề nghị Tòa án nhân dân khu vực xem xét, quyết định áp dụng biện pháp đưa vào trường giáo dưỡng',
 '5-1':'Nội dung cơ bản của kế hoạch định giá tài sản','5-4':'Nội dung cơ bản của kế hoạch định giá tài sản',
 '6-1':'Các hình thức xử phạt bổ sung','8-1':'Tài sản liên quan trực tiếp đến tội phạm tham nhũng, tội phạm khác về chức vụ',
 '10-1':'Các cơ quan, tổ chức có trách nhiệm tiếp nhận tố giác, tin báo về tội phạm'}.items():add(k,'MEMBER_OF','$',cat)
for k,refs in {'1-2':'77','2-2':'72.4','3-2':'236','4-0':'90 92 94 96','4-2':'99','4-4':'3.1.b',
 '5-2':'8.1 8.2','6-2':'13.3.đ','6-3':'25 26 27','6-4':'28.1.a 28.1.c 28.1.e',
 '7-2':'2.14.a 2.14.b','8-0':'352.2 3.2','8-2':'352.1','9-2':'601','9-3':'585.1','10-2':'150'}.items():
    for ref in refs.split():add(k,'DAN_CHIEU','@',ref)
add('10-3','DAN_CHIEU','@','Chương XXXIII')
for k in ['1-0','3-3','3-4','5-0','7-0','7-1','7-3','9-1']:
    add(k,'REQUIRES','@',s.re.sub(r'^\[\d+\]\s*','',s.clean(data[k]['text'])))
for k,holder in [('2-3','Người bị tố giác, người bị kiến nghị khởi tố'),('5-3','Thành viên của Hội đồng định giá tài sản')]:
    add(k,'HAS_RIGHT',holder,'$')
add('10-3','HAS_RIGHT','Người tham gia tố tụng','Khiếu nại')
add('2-4','HAS_AUTHORITY','Viện kiểm sát','$')
add('4-3','HAS_AUTHORITY','$','Quyết định tạm giữ người')
add('6-4','HAS_AUTHORITY','Thủ trưởng đơn vị Cảnh sát cơ động cấp đại đội','$')
for k in ['10-0','10-4']:
    who,duty=s.clean(data[k]['text']).split(' có trách nhiệm ')
    add(k,'HAS_OBLIGATION',who,duty)
for k,n in [('1-4',2),('6-0',1)]:
    for j in range(n):add(k,'HAS_SANCTION','@',k+'/s'+str(j+1))
for k,names in [('7-4',['Tình tiết định khung','Tình tiết tăng nặng trách nhiệm hình sự']),('8-4',['Tội phạm tham nhũng','Tội phạm khác về chức vụ'])]:
    for name in names:add(k,'MENTIONS','@',name)
assert len(gold)==50 and all(gold.values())
assert not (root/'lock.json').exists()
s.save(root/'sample.json',data)
s.save(root/'gold.json',gold)
s.save(root/'lock.json',hashes(files+[root/n for n in ('gold.json','sample.json','reference.py','prepare.py')]))
print(sum(map(len,gold.values())))
