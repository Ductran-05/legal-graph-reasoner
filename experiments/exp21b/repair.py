"""Sửa định dạng bằng mã ứng viên tách khỏi mã điều khoản."""
from infer import *
def repair_prompt(i):
    aliases={f'A{n:02}':a for n,a in enumerate(docs(i),1)}
    return (prompt(i)+'\nQUY TẮC ĐẦU RA ƯU TIÊN: trong rank chỉ dùng đúng 10 MÃ Axx KHÁC NHAU từ bảng MÃ -> số điều dưới đây, không dùng số điều hay số khoản. details vẫn dùng unit gốc của từng điều. Bảng mã: '+json.dumps(aliases)),aliases
def fix(i):
    files=sorted((root/'raw').glob(i+'-*.json'))
    if not files or any(valid(i,read(f)) for f in files):return
    if len(files)<3 and len(sys.argv)==1:return
    import requests
    env={}
    for line in (root.parents[1]/'.env').read_text().splitlines():
        if line.startswith('TROLLLLM_'):
            k,v=line.split('=',1);env[k]=v.strip().strip('"').strip("'")
    model=env['TROLLLLM_MODEL']
    text,aliases=repair_prompt(i)
    for j in range(3,5):
        p=f'raw/{i}-{j}.json'
        if (root/p).exists():continue
        r=requests.post(env['TROLLLLM_BASE_URL'].rstrip('/')+'/chat/completions',
            headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},timeout=120,allow_redirects=False,
            json=dict(model=model,messages=[dict(role='user',content=text)],max_tokens=2200,temperature=0,thinking={'type':'disabled'},reasoning_effort='low'))
        if r.status_code!=200:print(i,r.status_code);return
        x=r.json()
        d=dict(sha=fingerprint(i,model),repair_sha=hashlib.sha256(text.encode()).hexdigest(),model=model,returned=x.get('model'),usage=x['usage'],content=x['choices'][0]['message']['content'])
        try:
            obj=parse(d)
            obj['rank']=[aliases[a] for a in obj['rank']]
            d['original']=d['content']
            d['content']=json.dumps(obj,ensure_ascii=False)
        except (ValueError,TypeError,KeyError):pass
        save(p,d)
        print(i,valid(i,d),flush=True)
        if valid(i,d):return
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(fix,cases))
