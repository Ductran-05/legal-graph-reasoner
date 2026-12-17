from cohort import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(exp/'exp16'))
import pipeline as P
cit=read('../exp18/citations.json')
def evidence(i):
    excerpts={}
    text=q[i]['answer']
    for x in cit[i]:
        if x['state']=='matched' and x['doc']=='BLHS':
            k=x['article']
            if k not in excerpts:
                excerpts[k]=re.sub(r'\d{7,}','...',text[max(0,x['start']-85):x['end']+65])
    return [body(i),excerpts]
def task(batch):
    import requests
    data={i:evidence(i) for i in batch}
    prompt="""Phân loại vai trò dẫn chiếu để đánh giá truy xuất. Mỗi mã gồm câu hỏi và từ điển số điều BLHS -> trích đoạn trong đáp án. Chọn số điều cần trực tiếp để trả lời vấn đề được hỏi, kể cả khi cần so sánh hai tội. Loại điều chỉ trong danh sách, ngoại lệ không áp dụng, ví dụ, hỗ trợ hoặc nhánh khác. Không suy thêm điều ngoài từ điển. Nếu không có căn cứ trực tiếp trả []. Chỉ xuất JSON mã câu -> mảng chuỗi số điều, đủ mọi mã. Không tư vấn.\n"""+json.dumps(data,ensure_ascii=False)
    h=hashlib.sha256(prompt.encode()).hexdigest()
    env=dict(l.split('=',1) for l in (exp.parent/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))
    env={k:v.strip().strip('"').strip("'") for k,v in env.items()}
    for n in range(2):
        path=f'raw/judge{batch[0]}-{n}.json'
        if not (root/path).exists():
            r=requests.post(env['TROLLLLM_BASE_URL'].rstrip('/')+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},json=dict(model=env['TROLLLLM_MODEL'],temperature=0,max_tokens=1600,thinking={'type':'disabled'},reasoning_effort='low',messages=[dict(role='user',content=prompt)]),timeout=120,allow_redirects=False)
            if r.status_code!=200:raise RuntimeError(r.status_code)
            x=r.json();save(path,dict(sha=h,model=x.get('model'),usage=x['usage'],content=x['choices'][0]['message']['content']))
        d=read(path);assert d['sha']==h
        try:
            obj=P.parse_json(d['content'])
            assert set(obj)==set(batch) and all(isinstance(x,list) for x in obj.values())
            return {i:[str(a) for a in obj[i] if str(a) in g[i]['blhs']] for i in batch}
        except (AssertionError,ValueError,TypeError):continue
    raise ValueError(batch)
if __name__=='__main__':
    (root/'raw').mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        results=list(pool.map(task,[ids[j:j+5] for j in range(0,len(ids),5)]))
    save('judge.json',{k:v for d in results for k,v in d.items()})
