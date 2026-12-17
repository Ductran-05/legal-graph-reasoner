from review import *
from html import escape as e
q=read('questions.json')
rows=read('b/roles.json')
scores=read('b/scores.json')
out=['''<!doctype html><html lang=vi><meta charset=utf-8><title>18B · Rà vai trò</title>
<style>body{max-width:1050px;margin:auto;background:#f2f6f7;color:#164155;font:16px/1.55 system-ui}section{background:white;padding:20px;margin:14px;border-radius:12px}table{width:100%;text-align:left}td{border-bottom:1px solid #ddd;padding:6px}summary{cursor:pointer}pre{white-space:pre-wrap;font:inherit}select,input{font:inherit;padding:8px}.diff{background:#fff0cb}header{position:sticky;top:0;background:#f2f6f7;padding:12px}</style>
<h2>18B · Đối chiếu vai trò dẫn chiếu</h2>
31 câu · 90 cặp · Nền vàng đánh dấu bất đồng. Nhãn do AI rà, cần xác nhận.
<header><input placeholder="Tìm mã hoặc tiêu đề"><select><option value="">Tất cả</option><option value="diff">Bất đồng</option><option value="hold">Tạm giữ</option><option value="old">26 cặp bị loại ở 18A</option><option value="gain">Tăng điểm nhờ lớp 2</option></select> <b></b></header>''']
for i in refs:
    rr=[x for x in rows if x['qid']==i]
    tags=' '.join(k for k,v in dict(diff=any(x['changed'] for x in rr),hold=any(x['status']=='hold' for x in rr),old=any(x['old_removed'] for x in rr),gain=scores['all']['delta'][i]>0).items() if v)
    out.append(f'<section data-tags="{tags}"><h3>{i} · {e(q[i]["title"])}</h3>{e(notes[i])}<table><tr><th>Địa chỉ<th>DeepSeek<th>Codex<th>Trạng thái</tr>')
    for x in rr:
        hint=x['reason'] if x['status']=='hold' else x['status']
        out.append('<tr class="'+('diff' if x['changed'] else '')+'">'+''.join('<td>'+e(a)+'</td>' for a in [x['key']+(' *' if x['old_removed'] else ''),x['model'],x['review'],hint])+'</tr>')
    out.append('</table>'+e(extra.get(i,''))+'<details><summary>Xem câu hỏi và đáp án gốc</summary><pre>'+e(q[i]['question']+'\n\n'+q[i]['answer'])+'</pre></details></section>')
out.append('''<script>function filter(){let count=0;for(const s of document.querySelectorAll('section')){s.hidden=!s.dataset.tags.includes(document.querySelector('select').value)||!s.querySelector('h3').textContent.toLowerCase().includes(document.querySelector('input').value.toLowerCase());if(!s.hidden)count++}document.querySelector('b').textContent=count+' câu'}document.oninput=filter;filter()</script></html>''')
(root/'index.html').write_text(''.join(out))
