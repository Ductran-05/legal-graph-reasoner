from diagnose import load,root,csv
from html import escape as esc
data=load('exp19/paths.json')
q=load('exp18/questions.json')
rw=load('exp17/rewrite.json')
rows=list(csv.DictReader((root/'targets.csv').open(encoding='utf-8-sig')))
out=['''<!doctype html><html lang="vi"><meta charset="utf-8"><title>19 · Đường truy xuất</title>
<style>body{font:16px/1.55 system-ui;max-width:1080px;margin:auto;color:#173954;background:#f1f5f8}article{background:white;border-radius:14px;padding:20px;margin:16px 0}td,th{padding:7px;text-align:left;border-bottom:1px solid #ddd}input,select{padding:9px;font:inherit}mark{background:#bce9d5;padding:3px}summary{cursor:pointer}header{position:sticky;top:0;padding:10px;background:#f1f5f8}table{width:100%}</style>
<h2>Exp19 · Đường truy xuất của 31 câu</h2>
B gồm BM25, cấu trúc và dẫn chiếu. C thêm khái niệm trực tiếp. D thêm cạnh giữa khái niệm. Màu xanh chỉ mục tiêu BLHS bắt buộc trong top 5. Nhãn tạm cần xác nhận.
<header><input placeholder="Mã câu hoặc tiêu đề"><select><option value="">Mọi câu</option><option value="gain">Tăng Recall@5</option><option value="miss">Thiếu mục tiêu BLHS</option><option value="edge">Có lan truyền</option><option value="inactive">Chưa kích hoạt</option></select> <b></b></header>''']
for i,d in data.items():
    rr=[x for x in rows if x['qid']==i]
    tags=' '.join(k for k,v in dict(gain=d['delta']>0,miss=any(x['target'].startswith('BLHS:') and int(x['D'] or 999)>5 for x in rr),edge=d['neighbors'],inactive=any(x['status']=='inactive' for x in rr)).items() if v)
    out.append(f'<article data-tags="{tags}"><h3>{i} · {esc(q[i]["title"])}</h3>'+esc(' · '.join(rw[i])))
    for s in 'BCD':
        out.append('<p><b>'+s+'</b>　'+'　'.join('<mark>'+a+'</mark>' if 'BLHS:'+a in d['targets'] else a for a in d['top'][s][:5])+'</p>')
    out.append('<table><tr><th>Mục tiêu<th>Trạng thái<th>B<th>C<th>D<th>Đường cộng điểm lớp 2</tr>')
    for x in rr:
        paths=d['paths'].get(x['target'][5:],{}) if x['target'].startswith('BLHS:') else {}
        desc=' | '.join(' → '.join(p['path'])+' (+'+str(round(p['score'],3))+')' for k,p in paths.items() if k in ('concept','relation'))
        out.append('<tr>'+''.join('<td>'+esc(v or '—')+'</td>' for v in [x['target'],x['status'],x['B'],x['C'],x['D'],desc])+'</tr>')
    out.append('</table><details><summary>Các khái niệm kích hoạt</summary>'+esc(' · '.join(v[1]+' ('+k+')' for k,v in d['active'].items()) or 'Không có')+'</details></article>')
out.append('''<script>function filter(){let n=0;for(let a of document.querySelectorAll('article')){a.hidden=!a.dataset.tags.includes(document.querySelector('select').value)||!a.querySelector('h3').textContent.toLowerCase().includes(document.querySelector('input').value.toLowerCase());if(!a.hidden)n++}document.querySelector('b').textContent=n+' câu'}document.oninput=filter;filter()</script></html>''')
(root/'index.html').write_text(''.join(out))
