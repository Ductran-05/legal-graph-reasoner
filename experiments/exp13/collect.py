from protocol import *
import requests
from concurrent.futures import ThreadPoolExecutor
def call(job):
    name,keys,instruction,data=job
    path=root/'raw'/(name+'.json')
    if path.exists():return
    env=dict(l.split('=',1) for l in (root.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))
    try:
        r=requests.post(env['TROLLLLM_BASE_URL'].strip().strip('"')+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY'].strip().strip('"').strip("'")},json=dict(model='gpt-6-luna',messages=[dict(role='user',content=instruction+json.dumps(data,ensure_ascii=False))],reasoning_effort='minimal',max_tokens=3600),timeout=170,allow_redirects=False)
        r.raise_for_status()
        d=r.json();c=d['choices'][0]
        save(path,dict(model=d['model'],finish=c['finish_reason'],usage=d['usage'],content=c['message']['content']))
        print(name,c['finish_reason'],flush=True)
    except Exception as e:print(name,type(e).__name__,flush=True)
if __name__=='__main__':
    verify()
    with ThreadPoolExecutor(3) as pool:list(pool.map(call,jobs()))
