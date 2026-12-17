from common import *
from data import focus,general
reg=load('registry.json')
nodes={k:v['terms'] for k,v in reg.items() if not k.startswith('C00')}
units={u:v for u,v in load('../exp12/layer1.json')['units'].items() if u.split('.')[0] in focus|general and not v['retired']}
def exact(t):
    return [i for i,v in reg.items() if norm(t) in map(norm,v['terms'])]
def resolve(t,context):
    ids=exact(t)
    if len(ids)==1:return ids[0]
    if not ids:return 'NEW'
    a=bool(re.search('hành chính|282',norm(context)))
    b=bool(re.search('hình sự|blhs',norm(context)))
    return ('C0015' if a else 'C0001') if a!=b else 'AMBIGUOUS'
def chunks(d,n):
    keys=list(d)
    for j in range(0,len(keys),n):yield {k:d[k] for k in keys[j:j+n]}
def jobs():
    inputs=load('input.json');nn=load('neighbors.json')
    for j,b in enumerate(chunks(inputs,12)):
        payload={k:[t,ctx,[i for i,_ in nn[k]]] for k,(t,ctx) in b.items()}
        yield 'probe'+str(j),payload,'''Gán ID cho từng cụm từ tiếng Việt theo nghĩa và ngữ cảnh. Trả duy nhất JSON object {"mã dòng":"ID hoặc NEW hoặc AMBIGUOUS"}. Mỗi dòng gồm cụm từ, ngữ cảnh, năm ID ứng viên. Chỉ chọn một ID trong danh sách ứng viên nếu cùng khái niệm. Phân biệt phạm vi hình sự và hành chính. Không coi phủ định là đồng nghĩa với khẳng định. NEW khi nghĩa mới. AMBIGUOUS khi có nhiều nghĩa, thiếu căn cứ phân biệt hoặc không đủ thông tin. Không giải thích. Từ điển và dữ liệu:\n''',[{k:reg[k] for k in sorted({i for v in payload.values() for i in v[2]})},payload]
    for j,b in enumerate(chunks(nodes,14)):
        yield 'alias'+str(j),b,'''Đề xuất tối đa 3 cách nói phổ thông khác để tìm kiếm từng khái niệm hình sự. Giữ phủ định, phân biệt vai, không mở rộng sang khái niệm khác. Chỉ JSON object theo ID đầu vào, giá trị mảng chuỗi ngắn, không chắc thì []. Không giải thích.\n''',b
    for j,b in enumerate(chunks(units,40)):
        payload={u:v['text'] for u,v in b.items()}
        yield 'anchor'+str(j),payload,'''Tìm các cách diễn đạt khác nghĩa tương đương với một mục trong từ điển. Bỏ qua trường hợp khớp nguyên văn vì code đã tìm. Chỉ lấy cụm ngắn là chuỗi con nguyên văn liên tục của dòng, không đổi phủ định, không suy từ kiến thức ngoài. Không xem dẫn chiếu số điều là khái niệm. Chỉ trả JSON object khóa là ID dòng, giá trị là mảng cặp [ID từ điển, cụm nguyên văn]. Bỏ qua dòng không có kết quả. Có thể trả {}. Không giải thích. Từ điển và dòng nguồn:\n''',[nodes,payload]
if __name__=='__main__':
    assert not (root/'lock.json').exists()
    paths=['common.py','prepare.py','neighbors.py','protocol.py','collect.py','registry.json','input.json','gold.json','neighbors.json','../exp12/lock.json','../exp12/layer1.json','../exp12/layer2.json','../exp12/results.json','../exp12/retrieve.py','../exp12/cases.json']
    save('lock.json',{p:digest(p) for p in paths})
