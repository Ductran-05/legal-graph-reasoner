from score import *
from html import escape as esc
out=['''<!doctype html><html lang="vi"><meta charset="utf-8"><title>21B · Kiểm tra xếp hạng</title>
<style>body{font:16px/1.55 system-ui;max-width:1080px;margin:auto;color:#193954;background:#f1f5f8}article{background:white;border-radius:14px;padding:20px;margin:16px 0}td,th{padding:8px;text-align:left;border-bottom:1px solid #ddd;vertical-align:top}input,select{padding:9px;font:inherit}mark{background:#bce9d5;padding:3px}summary{cursor:pointer}header{position:sticky;top:0;background:#f1f5f8;padding:10px}table{width:100%}.warn{background:#fff1c8}p{white-space:pre-wrap}</style>
<h2>Exp21B · Rà xếp hạng và đề xuất của LLM</h2>
Xanh là điều bắt buộc theo nhãn tạm. Vàng là dòng thiếu địa chỉ hoặc đoạn khớp nguyên văn. Mọi nhận định và câu hỏi do AI đề xuất đều cần xác nhận. Dữ liệu dùng cho nghiên cứu.
<header><input placeholder="Mã hoặc tiêu đề"><select><option value="">Tất cả</option><option value="gain">Tăng Recall@5</option><option value="loss">Giảm Recall@5</option><option value="warn">Thiếu bằng chứng</option></select> <b></b></header>''']
ranks=read('ranks.json')
for i,c in cases.items():
    f=next(f for f in sorted((root/'raw').glob(i+'-*')) if valid(i,read(f)))
    doc=docs(i)
    r=ranks[i]
    t=c['targets']
    delta=measure(r['llm'],t)['R5']-measure(r['clause'],t)['R5']
    details=[clean(i,a,x,doc) for a,x in zip(r['llm'],parse(read(f))['details'])]
    tags=('gain' if delta>0 else 'loss' if delta<0 else '')+(' warn' if any(not x['linked'] for x in details) else '')
    out.append(f'<article data-tags="{tags}"><h3>{i} · {esc(qs[i]["title"])}</h3><p>{esc(question(i))}</p>')
    for k,name in [('clause','Embedding khoản'),('llm','DeepSeek')]:
        out.append('<p>'+name+'　'+'　'.join('<mark>'+a+'</mark>' if 'BLHS:'+a in t else a for a in r[k][:5])+'</p>')
    out.append('<table><tr><th>Điều<th>Địa chỉ khớp<th>Đoạn trong câu hỏi<th>LLM đề nghị làm rõ</tr>')
    for a,x in zip(r['llm'],details):
        text=question(i)[slice(*x['span'])] if x['span'] else ''
        out.append('<tr class="'+('' if x['linked'] else 'warn')+'">'+''.join('<td>'+esc(v or '—')+'</td>' for v in [a,x['unit'],text,x['missing']])+'</tr>')
    out.append('</table></article>')
out.append('''<script>function filter(){let n=0;for(let a of document.querySelectorAll('article')){a.hidden=!a.dataset.tags.includes(document.querySelector('select').value)||!a.querySelector('h3').textContent.toLowerCase().includes(document.querySelector('input').value.toLowerCase());if(!a.hidden)n++}document.querySelector('b').textContent=n+' câu'}document.oninput=filter;filter()</script></html>''')
(root/'index.html').write_text(''.join(out))
