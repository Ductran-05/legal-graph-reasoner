import sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from prepare import read,save,base
cases=read('../exp17/cases.json')
cit=read('citations.json')
notes=dict(s.split('|',1) for s in (root/'notes.txt').read_text().splitlines())
assert notes.keys()==cases.keys()
def key(i,x):
    a=x['article']
    if not a:return
    if i=='8671' and a=='8':return 'luật tố cáo:8'
    if i in ('7650','121') and a in ('153','377'):return 'BLHS:'+a
    if i=='11895' and a=='155':return 'BLHS:155'
    assert x['key']
    return x['key']
refs={i:sorted({key(i,x) for x in cit[i] if x['article']}) for i in notes}
prompt="""Gán vai trò dẫn chiếu theo tóm tắt đáp án, không tư vấn luật. Với mỗi câu trả một chuỗi ký tự theo đúng thứ tự danh sách địa chỉ, mỗi địa chỉ một ký tự. R căn cứ cần cho câu hỏi chính hoặc để phân biệt trực tiếp hai tội được hỏi, S giải thích hỗ trợ, A nhánh thay thế có điều kiện, M chỉ nhắc, ví dụ hoặc nằm trong danh sách. Không tự sửa số. Chỉ trả JSON object mã câu sang chuỗi, không markdown.\n"""+json.dumps({i:[notes[i],v] for i,v in refs.items()},ensure_ascii=False)
digest=hashlib.sha256(prompt.encode()).hexdigest()
def infer(repair=False):
    text=prompt
    if repair:
        text=prompt.splitlines()[0]+" Trả về object theo mã câu, mỗi giá trị là object ánh xạ chính xác từng địa chỉ sang ký tự.\n"+json.dumps({i:[notes[i],refs[i]] for i in ('9651','1440')},ensure_ascii=False)
    import requests
    env={}
    for line in (base.parents[1]/'.env').read_text().splitlines():
        if line.startswith('TROLLLLM_'):
            k,v=line.split('=',1);env[k]=v.strip().strip('"').strip("'")
    model=env['TROLLLLM_MODEL']
    res=requests.post(env['TROLLLLM_BASE_URL'].rstrip('/')+'/chat/completions',
        headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},
        json=dict(model=model,messages=[dict(role='user',content=text)],max_tokens=9000,reasoning_effort='low',thinking={'type':'disabled'}),timeout=120,allow_redirects=False)
    if res.status_code!=200:raise SystemExit(res.status_code)
    d=res.json()
    out=dict(model=d.get('model',model),usage=d.get('usage'),sha=hashlib.sha256(text.encode()).hexdigest(),content=d['choices'][0]['message']['content'])
    save('b/repair.json' if repair else 'b/model.json',out)
    print(out)
if __name__=='__main__':
    if not (root/'model.json').exists():infer()
    if not (root/'repair.json').exists():infer(True)
