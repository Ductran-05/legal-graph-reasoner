from collect import *
import csv
def content(p):
    r=load(p)
    if r['finish']!='stop' or not r['content']:raise ValueError('empty')
    text=r['content'].strip()
    blocks=re.findall(r'```json\s*(.*?)```',text,re.S)
    data=json.loads(blocks[0] if len(blocks)==1 else text)
    if not isinstance(data,dict):raise ValueError('object')
    return data
def pairs():
    with (root.parent/'exp03/review42.csv').open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def additional():
    data={i:[a,b] for i,a,b,*_ in pairs()}
    for j,b in enumerate(chunks(data,14)):
        yield 'pairs'+str(j),b,'''Mỗi mã dòng chứa một cặp thuật ngữ pháp lý tiếng Việt. Có thể gộp chúng thành một ID trong từ điển pháp luật không? Chọn MERGE nếu tương đương, KEEP nếu phải giữ riêng, REVIEW nếu chưa đủ thông tin. Trả JSON duy nhất dạng {"mã dòng":"KEEP"}. Đây là dữ liệu thực cần xử lý:\n''',b
def retry(job):
    name,keys,instruction,payload=job
    try:
        result=content('raw/'+name+'.json')
        if name.startswith('anchor') or set(keys)==set(result):return
    except (ValueError,FileNotFoundError):pass
    call(('../retry/'+name,keys,'Thực hiện ngay trên dữ liệu ở cuối, chỉ xuất JSON. '+instruction,payload))
if __name__=='__main__':
    verify()
    with ThreadPoolExecutor(2) as pool:list(pool.map(call,additional()))
