import json, pathlib, time, requests, concurrent.futures
base=pathlib.Path(__file__).resolve().parent
env={k:v.strip().strip('"').strip("'") for k,v in (l.split('=',1) for l in (base.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))}
g=json.loads((base.parent/'exp05/graph.json').read_text())
units={i:g['units'][i]['text'] for i in '172.1 174.1 172.2.a 174.2.c 172.2.c 174.2.d'.split()}
concepts={k:n['name'] for k,n in g['nodes'].items() if n.get('status')}
prompt="""Trích xuất độc lập theo từng nguồn BLHS. Chỉ trả JSON object {"edges":[[source,predicate,object],...]}. Chỉ lấy HAS_ACTION (động từ chính), HAS_METHOD (thủ đoạn), HAS_CHARACTERISTIC (tính chất hành vi), REQUIRES (trạng thái tái phạm), HAS_VALUE (trị giá tài sản). Object dùng ID từ từ điển, riêng HAS_VALUE là mảng [min,max,min_closed,max_closed] bằng đồng, cận thiếu null và false. Lấy cả các khoảng thay thế. Không suy diễn từ nguồn khác. Từ điển và văn bản:
"""+json.dumps([concepts,units],ensure_ascii=False)
def run(model):
 t=time.monotonic()
 try:
  r=requests.post(env['TROLLLLM_BASE_URL']+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},json=dict(model=model,messages=[dict(role='user',content=prompt)],max_tokens=1600),timeout=70,allow_redirects=False)
  print(model,r.status_code,round(time.monotonic()-t,2),flush=True)
  if r.status_code!=200:
   print(r.text.replace(env['TROLLLLM_API_KEY'],'***')[:130],flush=True);return
  d=r.json()
  result=dict(model=d.get('model'),usage=d.get('usage'),content=d['choices'][0]['message']['content'],finish=d['choices'][0]['finish_reason'])
  (base/(model+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2).replace(env['TROLLLLM_API_KEY'],'***'))
 except Exception as e:print(type(e).__name__)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,env['TROLLLLM_MODELS'].split(',')))
