from pathlib import Path
import json, re, time, unicodedata
from concurrent.futures import ThreadPoolExecutor

base = Path(__file__).resolve().parent
def read(path):
    return json.loads(path.read_text())

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')

units = {k:{f:v[f] for f in ('text','parent','retired','line')}
         for k,v in read(base.parent/'exp05/graph.json')['units'].items()}
groups = {k:[k]+[i for i,v in units.items() if v['parent']==k and not v['retired']]
          for k in units if k.count('.')==1}
prompt = """Bạn phân tích ngữ nghĩa từng dòng BLHS. Chỉ xuất JSON object khóa là số thứ tự dòng dạng chuỗi, giá trị là object các trường dưới đây nếu có. Không lặp dữ kiện từ dòng khác. Không thêm giải thích. Giá trị chuỗi là cụm từ nguyên văn liên tục, bỏ dấu câu cuối và số chú thích. Bỏ khóa không có.
action: động từ hành vi chính (không kèm tân ngữ), actor: chủ thể, object: loại tài sản, owner: người sở hữu. Chỉ lấy 4 trường này ở mô tả hành vi chính, không lặp ở điểm.
methods: mảng thủ đoạn, cách thức (giữ động từ dùng/lợi dụng, bỏ giới từ bằng, tách hai phương thức ngăn bởi hoặc). traits: mảng tính chất hành vi như công nhiên, có tổ chức. legal: tên điều kiện pháp lý như tái phạm. consequence: hậu quả bỏ chữ gây. object_state: đặc điểm hoặc công dụng của tài sản sau chữ là. actor_state: trạng thái án tích giữ phủ định.
past: hành động xử lý trong quá khứ bỏ đã bị, prior_action: động từ hành vi bị xử lý, repeat: cụm còn vi phạm. secondary: hành vi phụ, purpose: mục đích bỏ để.
values: mảng các đoạn nguyên văn mô tả khoảng trị giá tài sản, mỗi nhánh riêng, giữ từ/dưới/đến/trở lên. penalties: mảng các đoạn nguyên văn từng hình phạt kèm mức tiền hoặc thời gian, giữ nguyên cả cụm cấm chung thời hạn và cụm tịch thu. Không đưa tiền phạt vào values.
Ví dụ định dạng {"0":{"penalties":["phạt tù từ 01 năm đến 02 năm"]},"1":{"traits":["Có tổ chức"]}}. Phải trả đủ mọi dòng của dữ liệu sau:
"""
def payload_for(k):
    return {str(j):units[i]['text'] for j,i in enumerate(groups[k])}

def reuse(k,other):
    assert payload_for(k)==payload_for(other)
    data=read(base/'raw'/(other+'.json'))
    assert data['content'] and data['sources']==groups[other]
    save(base/'raw'/(k+'.json'),dict(sources=groups[k],model=data['model'],reused=other,content=data['content']))

def call(k):
    import requests
    path = base/'raw'/(k+'.json')
    if path.exists() and read(path).get('content') and read(path)['sources']==groups[k]:
        return
    env = dict(l.split('=',1) for l in (base.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))
    payload = payload_for(k)
    start = time.monotonic()
    for attempt in range(2):
        r = requests.post(env['TROLLLLM_BASE_URL'].strip().strip('"')+'/chat/completions',
            headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY'].strip().strip('"').strip("'")},
            json=dict(model='gpt-6-luna',messages=[dict(role='user',content=prompt+json.dumps(payload,ensure_ascii=False))],reasoning_effort="low" if k!="174.1" else "minimal",max_tokens=6000),
            timeout=140,allow_redirects=False)
        print(k,r.status_code,flush=True)
        if r.status_code==200:
            data=r.json()
            save(path,dict(finish=data["choices"][0]["finish_reason"],sources=groups[k],model=data.get('model'),seconds=round(time.monotonic()-start,1),
                           usage=data.get('usage'),content=data['choices'][0]['message']['content']))
            if not data["choices"][0]["message"]["content"]:
                raise ValueError(f"{k} không có nội dung")
            return
        if r.status_code not in (429,502,503,504):break
        time.sleep(4)
    raise RuntimeError(k)

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(call,groups))
