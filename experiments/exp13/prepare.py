from common import *
import random
items=[]
def group(label,rows):
    for row in rows.splitlines():
        text,gold,*ctx=row.split('|')
        items.append((label,text,gold,ctx[0] if ctx else ''))
group('exact','''trộm cắp|theft
cướp giật|snatch
lừa đảo|fraud
người giúp sức|help
người xúi giục|incite
tái phạm nguy hiểm|danger
chưa được xóa án tích|record
đã bị kết án|prior
có tổ chức|organized
khắc phục hậu quả|repair
cưỡng đoạt tài sản|extort
tự thú|giveup''')
group('variant','''chưa được xoá án tích|record
vẫn chưa được xóa án tích|record
người từng bị kết án|prior
đã bị xử phạt hành chính về vi phạm|admin
người hỗ trợ cho việc thực hiện tội phạm|help
kẻ xúi người khác phạm tội|incite
phạm tội từ hai lần trở lên|repeat
lần đầu tiên phạm tội|first
đền bù thiệt hại|repair
dùng sức mạnh vũ lực|force
ăn cắp|theft
xóa án tích một cách đương nhiên|auto''')
group('scope','''phạt tiền|C0001|BLHS, hình phạt chính
phạt tiền|C0015|Nghị định 282, xử phạt vi phạm hành chính
phạt tiền|C0015|NĐ 282/2025/NĐ-CP
phạt tiền|C0001|Bộ luật Hình sự
phạt tiền|C0001|BLHS, hình phạt bổ sung
phạt tiền|C0015|hình thức xử phạt hành chính
phạt tiền|C0001|hình phạt hình sự
phạt tiền|C0015|xử lý vi phạm hành chính''')
group('uncertain','''phạt tiền|AMBIGUOUS
phạt tiền|AMBIGUOUS|trích bản tổng hợp không rõ văn bản
cướp hay cướp giật|AMBIGUOUS
giúp sức hoặc xúi giục|AMBIGUOUS
xóa án tích tự động hay theo quyết định của tòa|AMBIGUOUS
tái phạm hay tái phạm nguy hiểm|AMBIGUOUS
đã từng đi tù|AMBIGUOUS|chưa rõ tình trạng án tích, cần xác định
phạt tiền|AMBIGUOUS|chưa biết là xử phạt hành chính hay hình sự''')
group('novel','''khởi tố vụ án|NEW
đã được xóa án tích|NEW
chưa từng bị kết án|NEW
người làm chứng|NEW
cấm đi khỏi nơi cư trú|NEW
người bị hại|NEW
án treo|NEW
tạm giữ tang vật|NEW''')
random.Random(130).shuffle(items)
reg={k:dict(terms=v['terms'],scope='BLHS') for k,v in load('../exp12/layer2.json')['nodes'].items()}
for c in load('../exp04/seed-rc1.json')['concepts']:
    if c['id'] in ('C0001','C0015'):
        reg[c['id']]=dict(terms=[c['name']],scope=c['gloss']+' '+('hình sự' if c['id']=='C0001' else 'vi phạm hành chính'))
assert len(items)==48 and len(reg)==44
assert not (root/'lock.json').exists()
save('registry.json',reg)
save('input.json',{str(j):[t,c] for j,(_,t,_,c) in enumerate(items)})
save('gold.json',{str(j):[label,goal] for j,(label,_,goal,_) in enumerate(items)})
