from data import *
# Số điều BLHS được dẫn trực tiếp trong phần trả lời. Không nhận danh sách lồng trong trích dẫn.
primary={
'12861':'174 341','12856':'353 175','12853':'173 178','12451':'175','12167':'173',
'12083':'170 169 155','12077':'352 353 175','11902':'174','11896':'174 175','7111':'168',
'7108':'168','6703':'174','6503':'174 341','6484':'175','6213':'174','6393':'52 173',
'6396':'173 62','6390':'174','5495':'169 170','5108':'175','3697':'174 175','1298':'174',
'727':'174','138':'173 51'}
secondary={**dict.fromkeys('12363 12352 12349 12345 12344'.split(),'52'),
 **dict.fromkeys('12330 12328 12286 12279 12278 12277 12263 12262 12160 6298'.split(),'51'),
 '8081':'17 54 58','8017':'17','9906':'321 70','6391':'52 11','7080':'124 17',
 '5106':'141 12 9','10465':'65 53 52 134'}
exclude={'11978':'BLTTHS','8079':'Luật Đất đai','11950':'Ví dụ minh họa',
         '10796':'Danh sách lồng','10091':'Danh sách lồng','5496':'Danh sách lồng','2053':'Danh sách lồng'}
synthetic=[
 ('Một nhóm phân công người đứng ngoài cảnh giới để đồng bọn lén lấy xe. Cần tra quy định nào về vai trò người hỗ trợ và hành vi lấy xe?', '17 173'),
 ('Người từng bị kết án, chưa được xóa án tích, lại trộm cắp. Muốn tra cả quy định về tái phạm và hành vi lần này.', '53 173'),
 ('Người 15 tuổi giật túi xách rồi chạy. Cần tìm quy định về độ tuổi và hành vi này.', '12 171'),
 ('Dùng giấy tờ giả để người khác tin và giao tiền, sau đó tự nguyện bồi thường. Tra hành vi và tình tiết giảm nhẹ nào?', '174 51'),
 ('Mượn xe máy rồi bỏ trốn để chiếm đoạt, có đồng bọn giúp sức. Cần tra tội danh và vai trò đồng bọn.', '175 17'),
 ('Giữ con tin đòi tiền chuộc rồi nhiều lần phạm tội. Tra hành vi và tình tiết tăng nặng.', '169 52'),
 ('Một người dọa sẽ đánh nếu không giao tiền. Cần tra tội danh và cách phân loại mức độ nghiêm trọng.', '170 9'),
 ('Có thể tự động xóa án tích hay cần tòa quyết định? Cần xem nguyên tắc chung và cả hai cơ chế.', '69 70 71'),
 ('Một người xông vào dùng vũ lực lấy tài sản, người khác xúi giục. Tra hành vi và vai trò của cả hai.', '168 17'),
 ('Ngang nhiên lấy tài sản trước mặt chủ rồi tự thú. Tra tội danh và tình tiết có thể giảm nhẹ.', '172 51')]
def prepare():
    records=questions()
    assert len(records)==231
    inventory={};cases={}
    for k,(title,body,answer) in records.items():
        ids=sorted(set(n for m in mentions.finditer(answer) for n in re.findall(r'\d+[a-z]?',m[0])))
        group='core' if k in primary else 'general' if k in secondary else 'excluded'
        gold=(primary|secondary).get(k,'').split()
        assert set(gold)<=set(ids),(k,gold,ids)
        assert not focus.intersection(ids) or k in primary or k in exclude,k
        inventory[k]=dict(group=group,mentioned_numbers=ids,reason=exclude.get(k,'' if gold else 'Không chọn vào mẫu'))
        if gold:
            assert body and body!='none'
            cases[k]=dict(group=group,gold=gold)
    for j,(q,refs) in enumerate(synthetic,1):
        cases[f'S{j:02}']=dict(group='synthetic',gold=refs.split(),question=q)
    save('inventory.json',inventory);save('cases.json',cases)
if __name__=='__main__':prepare()
