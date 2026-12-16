from survey import base,read,save,schema
import json,time,requests
from concurrent.futures import ThreadPoolExecutor
sample=read(base/'sample.json')
batches=[list(sample)[i:i+6] for i in range(0,len(sample),6)]
batches.append(batches[0][3:]); batches[0]=batches[0][:3]
batches.extend([[k] for k in batches[0][1:]]); batches[0]=batches[0][:1]
def prompt(keys):
    spec={}
    src={}
    for k in keys:
        item=sample[k]
        fields={f:desc for role in item['roles'] for f,desc in schema[role].items()}
        spec.update(fields)
        src[k]=dict(context=item['parent'],text=item['text'],fields=list(fields))
    return """Trích xuất luật tiếng Việt. Chỉ JSON object khóa đúng ID từng dòng, giá trị object trường thuộc fields riêng dòng đó, mỗi trường là mảng chuỗi con nguyên văn text. Chỉ dùng context để xác định danh mục hoặc chủ thể quyền, không lấy dữ kiện từ dòng khác. Bỏ trường thiếu, trả {} nếu không có. Không diễn giải. Không coi mọi chữ là đều là định nghĩa. Không lẫn thành viên danh mục với hình phạt áp cho hành vi. Ví dụ định dạng {"x":{"term":["Tên"]}}. Từ điển trường và dữ liệu:\n"""+json.dumps([spec,src],ensure_ascii=False)
def call(j):
    path=base/'raw'/f'{j}.json'
    if path.exists():return
    keys=batches[j]
    env=dict(l.split('=',1) for l in (base.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))
    r=requests.post(env['TROLLLLM_BASE_URL'].strip().strip('"')+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY'].strip().strip('"').strip("'")},json=dict(model='gpt-6-luna',messages=[dict(role='user',content=prompt(keys))],reasoning_effort='minimal',max_tokens=4800),timeout=170,allow_redirects=False)
    print(j,r.status_code,flush=True)
    r.raise_for_status()
    d=r.json();c=d['choices'][0]
    save(path,dict(keys=keys,model=d['model'],usage=d['usage'],finish=c['finish_reason'],content=c['message']['content']))
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(call,range(len(batches))))
