from pathlib import Path
import json,requests,time
b=Path(__file__).resolve().parent
d=b.parents[1]/'docs/design'
g=json.loads((b.parent/'exp05/graph.json').read_text())
units={i:v['text'] for i,v in g['units'].items()}
seed={x['id']:[x['type'],x['name'],x['gloss']] for x in json.loads((b.parent/'exp04/seed-rc1.json').read_text())['concepts'] if x['id'].startswith('C') or x['name'].lower() in ' '.join(units.values()).lower()}
instructions="""Trích đồ thị lớp 2 đầy đủ từng dòng BLHS, cả hai điều. JSON duy nhất {"new":{"N1":["TYPE","Tên"]},"edges":[["source","subject","predicate","object"]]}. Tái sử dụng seed đúng nghĩa, tự tạo N mới nếu thiếu, dùng chung ID xuyên hai điều. Chỉ xuất cạnh khẳng định, giữ phủ định trong tên trạng thái. Không giải thích.
Quy ước serialization: ID unit đúng chuỗi đầu vào. Mỗi khoản/điểm THUOC cha kể cả bãi bỏ, bãi bỏ không cạnh khác. Tiêu đề MENTIONS tội danh. Từng điều A có A.1/e EVENT chính, A.1/p người thực hiện, A.1/q chủ, A.1/x tài sản (INSTANCE_OF). Dùng lại các biến này xuyên điều tương ứng. Khoản 1 DESCRIBES sự kiện, gán vai và OWNS. HAS_VALUE từ tài sản hoặc biến phạt tiền đến mảng [min,max,min_closed,max_closed] VND cận thiếu null và false. HAS_TIME từ biến hình phạt đến [min,max] tháng. Từng hình phạt tạo biến source/s1,s2,... nối HAS_SANCTION từ khoản và INSTANCE_OF tới concept, giữ nguyên cụm cấm và tịch thu. Điểm điều kiện định tính REQUIRES concept và gán thêm quan hệ cụ thể từ biến đúng vai nếu có, tái phạm là điều kiện. Tách hoặc giữa hai thủ đoạn, giữ cụm thiên tai dịch bệnh. Sự kiện quá khứ source/past, sự kiện phụ source/escape dùng REQUIRES từ điểm. Người chịu xử lý HAS_OBJECT từ sự kiện quá khứ. MENTIONS từ điểm cho hành vi bị xử phạt hoặc tội này, DAN_CHIEU từ điểm tới từng số điều dạng chuỗi. Không thêm cạnh suy diễn. Trả gọn.
"""
if __name__=='__main__':
 env={k:v.strip().strip('"').strip("'") for k,v in (l.split('=',1) for l in (b.parents[1]/'.env').read_text().splitlines() if l.startswith('TROLLLLM_'))}
 prompt='BẮT BUỘC sinh JSON edges, không tóm tắt. '+instructions+'\nSchema tham khảo\n'+(d/'10-ontology-v1.md').read_text()+(d/'12-ontology-v1.1.md').read_text().split('## Concept Registry')[0]+json.dumps([seed,units],ensure_ascii=False)
 t=time.monotonic()
 r=requests.post(env['TROLLLLM_BASE_URL']+'/chat/completions',headers={'Authorization':'Bearer '+env['TROLLLLM_API_KEY']},json=dict(model='gpt-6-luna',messages=[dict(role='system',content='Extract all triples now. Output only JSON with new and edges. Never summarize.'),dict(role='user',content=prompt+'\nXuất JSON new và edges cho toàn bộ 44 dòng ngay.')],max_tokens=12000),timeout=240,allow_redirects=False)
 print(r.status_code,len(seed))
 if r.ok:
  a=r.json();c=a['choices'][0]
  (b/'second.json').write_text(json.dumps(dict(seconds=round(time.monotonic()-t,1),model=a.get('model'),usage=a.get('usage'),finish=c['finish_reason'],content=c['message']['content']),ensure_ascii=False,indent=2))
