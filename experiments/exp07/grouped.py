from run import b,d,seed,units,json,requests,time,instructions
instructions=instructions.replace('[["source","subject","predicate","object"]]','{"ID dòng":[["subject","predicate","object"]]}')
if __name__=='__main__':
 env={k:v.strip().strip('"').strip("'") for k,v in (l.split('=',1) for l in (b.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))}
 schema='\n'.join(line for f in ['10-ontology-v1.md','12-ontology-v1.1.md'] for line in (d/f).read_text().splitlines() if line.startswith('|'))
 prompt=instructions+'\nSchema\n'+schema+'\nSeed ID bắt buộc dùng khi trùng nghĩa\n'+json.dumps(seed,ensure_ascii=False)+'\nVăn bản\n'+json.dumps(units,ensure_ascii=False)+'\nBắt buộc edges là object đủ 44 khóa, từng khóa là ID dòng nguồn, mỗi giá trị mảng triple. Ví dụ hình thức "999.2":[["999.2","THUOC","999"]]. Không bỏ dòng. Dùng đúng ID seed cả tội danh. Không tạo ID khác cho biến đã quy định.'
 t=time.monotonic()
 r=requests.post(env['TROLLLLM_BASE_URL']+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},json=dict(model='gpt-6-luna',messages=[dict(role='system',content='Extract all triples now. Output only JSON with new and edges. Never summarize.'),dict(role='user',content=prompt+'\nXuất JSON new và edges cho toàn bộ 44 dòng ngay.')],max_tokens=12000),timeout=240,allow_redirects=False)
 print(r.status_code,len(seed))
 if r.ok:
  a=r.json();c=a['choices'][0]
  (b/'response.json').write_text(json.dumps(dict(seconds=round(time.monotonic()-t,1),model=a.get('model'),usage=a.get('usage'),finish=c['finish_reason'],content=c['message']['content']),ensure_ascii=False,indent=2))
