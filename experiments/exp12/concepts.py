from data import *
# Mỗi dòng gồm ID, cụm neo nguyên văn, cách nói gợi truy xuất và phạm vi.
# Các cách nói gợi ý không dùng để suy ra tương đương pháp lý.
catalog="""rob|cướp tài sản|cướp,đánh để lấy|168
force|dùng vũ lực|dùng sức mạnh,hành hung|168
instant|đe dọa dùng vũ lực ngay tức khắc|dọa đánh ngay|168
hostage|bắt cóc,con tin|tiền chuộc,giữ người đòi tiền|169
extort|cưỡng đoạt tài sản,uy hiếp tinh thần,đe dọa sẽ dùng vũ lực|tống tiền,dọa sẽ đánh,đe dọa lấy tiền|170
snatch|cướp giật|giật túi,giật điện thoại,giật dây chuyền|171
open|công nhiên chiếm đoạt|ngang nhiên lấy|172
theft|trộm cắp|lấy trộm,ăn trộm,ăn cắp,lén lấy,đánh cắp|173
fraud|lừa đảo|lừa tiền,bị lừa,lừa lấy tiền|174
deceit|thủ đoạn gian dối|gian dối,giả mạo,làm giả|174 175
trust|lạm dụng tín nhiệm|chiếm dụng tiền|175
loan|vay, mượn, thuê tài sản|vay tiền,mượn tiền,mượn xe,thuê xe,nợ tiền|175
escape|bỏ trốn|trốn nợ,không chịu trả|175
take|chiếm đoạt tài sản|chiếm đoạt|168 169 170 172 173 174 175
prior|đã bị kết án|từng bị kết án|172 173 174 175 53
record|chưa được xóa án tích|chưa xóa án tích,chưa được xoá án tích,còn án tích|172 173 174 175 53
admin|đã bị xử phạt vi phạm hành chính|đã bị phạt hành chính|172 173 174 175
pro|có tính chất chuyên nghiệp|chuyên nghiệp|168 169 170 171 173 174 175 52
organized|có tổ chức|phân công nhau,băng nhóm|168 169 170 171 173 174 175 17 52
danger|tái phạm nguy hiểm||168 169 170 171 172 173 174 175 52 53
recid|tái phạm|tái phạm tội|52 53
joint|đồng phạm|đồng bọn,cùng nhau phạm tội|17
help|người giúp sức|giúp sức,cảnh giới,hỗ trợ phạm tội|17
incite|người xúi giục|xúi giục,xúi người khác|17 52
age|tuổi chịu trách nhiệm hình sự,từ đủ 14 tuổi đến dưới 16 tuổi|14 tuổi,15 tuổi,16 tuổi,chưa đủ tuổi,tuổi chịu trách nhiệm|12
class|phân loại tội phạm|phân loại,mức độ nghiêm trọng|9
minor|ít nghiêm trọng||9 51 69
serious|rất nghiêm trọng,đặc biệt nghiêm trọng||9 12 53
mitigate|giảm nhẹ|giảm án,xin giảm|51
repair|bồi thường thiệt hại,khắc phục hậu quả|bồi thường,trả lại tiền|51
giveup|tự thú|ra tự thú|51
confess|thành khẩn khai báo,ăn năn hối cải|thành khẩn|51
first|phạm tội lần đầu|lần đầu phạm tội|51
merit|lập công chuộc tội||51
hardship|hoàn cảnh đặc biệt khó khăn|hoàn cảnh khó khăn|51
aggravate|tăng nặng||52
repeat|phạm tội 02 lần trở lên|nhiều lần,phạm tội hai lần|52
violent|có tính chất côn đồ|côn đồ|52
trick|xảo quyệt|tinh vi|52 173 174
clear|xóa án tích|xoá án tích,xóa tiền án|69
auto|đương nhiên được xóa án tích|tự động xóa án tích,đương nhiên xóa án tích|70
court|xóa án tích theo quyết định của tòa án|tòa quyết định xóa án tích|71"""
# Liên kết do người thiết kế đề xuất để mở rộng tìm kiếm, cần xác nhận.
links={
 'force':'rob','instant':'rob','loan':'trust','escape':'trust','deceit':'fraud trust',
 'rob':'take','theft':'take','hostage':'take','extort':'take','open':'take','snatch':'take',
 'fraud':'take','trust':'take','organized':'joint aggravate','help':'joint','incite':'joint',
 'prior':'record','record':'clear recid','clear':'auto court','danger':'recid','recid':'aggravate',
 'class':'minor serious','age':'serious','pro':'aggravate','repeat':'aggravate',
 'violent':'aggravate','trick':'aggravate','repair':'mitigate','giveup':'mitigate',
 'confess':'mitigate','first':'mitigate','merit':'mitigate','hardship':'mitigate'}
def graph():
    units=read('layer1.json')['units']
    nodes={}
    for line in catalog.splitlines():
        cid,labels,aliases,scope=line.split('|')
        terms=labels.split(',') if cid!='loan' else [labels]
        occur=[]
        for uid,v in units.items():
            if uid.split('.')[0] not in scope.split() or v['retired']:continue
            for term in terms:
                if term in norm(v['text']):
                    occur.append(dict(unit=uid,match=term,lines=v['lines']))
                    break
        assert occur,cid
        nodes[cid]=dict(terms=terms,hints=list(filter(None,aliases.split(','))),mentions=occur)
    relations=[dict(source=a,target=b,relation='related_for_retrieval',status='cần xác nhận') for a,lst in links.items() for b in lst.split()]
    assert all(r['target'] in nodes and r['source'] in nodes for r in relations)
    save('layer2.json',dict(nodes=nodes,links=relations))
    print(len(nodes),sum(len(n['mentions']) for n in nodes.values()),len(relations))
if __name__=='__main__':graph()
