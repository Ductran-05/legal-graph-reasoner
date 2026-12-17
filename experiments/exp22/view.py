from cohort import *
from html import escape as esc
report=read('report.json')
labels=read('labels.json')
ranks=read('ranks.json')
pools=read('pools.json')
out=['''<!doctype html><html lang=vi><meta charset=utf-8><title>Exp22 · Kiểm tra truy xuất</title>
<style>body{font:16px/1.55 system-ui;max-width:1000px;margin:auto;color:#173954;background:#f2f6f8}article{background:white;padding:20px;margin:14px 0;border-radius:12px}th,td{text-align:left;padding:7px;border-bottom:1px solid #ddd}table{width:100%}input,select{padding:9px;font:inherit}header{position:sticky;top:0;background:#f2f6f8;padding:10px}mark{background:#bce9d5;padding:4px}summary{cursor:pointer}p{white-space:pre-wrap}</style>
<h2>Exp22 · Kiểm thử trên câu mới</h2>
Xanh lá là điều BLHS được cả hai lượt rà chọn. Dấu + là ứng viên bổ sung bằng concept. Nhãn AI cần xác nhận.
<header><input placeholder="Mã câu hoặc tiêu đề"><select><option value="">Tất cả</option><option value="gain">Tăng nhờ mở rộng</option><option value="loss">Giảm khi mở rộng</option><option value="excluded">Không có nhãn chung</option><option value="disputed">Có bất đồng</option><option value="fallback">LLM dùng dự phòng</option></select> <b></b></header>''']
for i,v in labels.items():
    r=ranks[i];p=pools[i];t=set(v['consensus'])
    delta=len(t&set(r['union_clause'][:5]))-len(t&set(r['equal_clause'][:5]))
    flags=dict(gain=delta>0,loss=delta<0,excluded=not t,disputed=v['disputed'],fallback=i in report['fallback'])
    tags=' '.join(k for k,val in flags.items() if val)
    out.append(f'<article data-tags="{tags}"><h3>{i} · {esc(q[i]["title"])}</h3><p>{esc(body(i))}</p>')
    for k in ['codex','judge','consensus']:
        out.append('<b>'+{'codex':'Codex','judge':'DeepSeek','consensus':'Giao'}[k]+'</b> '+(', '.join(v[k]) or '∅')+'　')
    out.append('<table>')
    for k,title in [('B','B'),('equal_clause','B cùng kích thước + khoản'),('union_full','Đồ thị + toàn điều'),('union_clause','Đồ thị + khoản'),('llm','LLM' if not flags['fallback'] else 'Dự phòng bằng khoản')]:
        out.append('<tr><th>'+title+'</th>')
        for a in r[k][:5]:
            name=('+' if k.startswith(('union','llm')) and a not in p['B10'] else '')+a
            out.append('<td>'+('<mark>'+name+'</mark>' if a in t else name)+'</td>')
        out.append('</tr>')
    out.append('</table><details><summary>Đáp án gốc chưa xác nhận</summary><p>'+esc(q[i]['answer'])+'</p></details></article>')
out.append('''<script>function filter(){let n=0;for(let a of document.querySelectorAll('article')){a.hidden=!a.dataset.tags.includes(document.querySelector('select').value)||!a.querySelector('h3').textContent.toLowerCase().includes(document.querySelector('input').value.toLowerCase());if(!a.hidden)n++}document.querySelector('b').textContent=n+' câu'}document.oninput=filter;filter()</script></html>''')
(root/'index.html').write_text(''.join(out))
