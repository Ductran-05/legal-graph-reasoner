from data import *
from html import escape
from collections import Counter
rows=read('results.json')
summary=read('summary.json')
out=['''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Exp12 · Truy xuất điều luật</title>
<style>
body{font:16px/1.55 system-ui;color:#192b3a;background:#f7f7f3;margin:4% auto;max-width:1040px;padding:0 18px}h1{line-height:1.15;font-size:clamp(28px,4vw,44px);letter-spacing:-1px}small{letter-spacing:2px;color:#155e56}button{padding:10px 14px;border:1px solid #bacac8;border-radius:7px;background:white;font:inherit;margin:3px;cursor:pointer}button.active{color:white;background:#155e56}table{width:100%;border-collapse:collapse;background:white;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:9px;border-bottom:1px solid #dbe4dd}th{background:#e5eeea}.scroll{overflow:auto}mark{padding:3px;background:#b8ecd9;color:inherit}details{background:white;margin:7px 0;padding:12px;border-radius:6px}summary{cursor:pointer}summary strong{display:inline-block;min-width:95px}em{font-style:normal;color:#14695c;font-weight:600}p{max-width:850px}.bar{background:linear-gradient(to right,#b8ecd9 var(--p),transparent 0)}[hidden]{display:none}code{overflow-wrap:anywhere}</style>
<small>EXP12 · 17/12/2026</small><h1>Lớp 2 giúp tìm thêm điều luật nào?</h1>
<p>A dùng BM25. B thêm cấu trúc và dẫn chiếu. C thêm concept dùng chung và cách diễn đạt khác. D mở rộng qua một quan hệ. Tất cả xếp hạng trên 409 điều BLHS.</p>''']
groups={'core':'24 câu sở hữu','general':'22 câu phần chung','synthetic':'10 câu tự thiết kế'}
for name,title in groups.items():
    out.append(f'<button onclick="show(this)" data-key="{name}">{title}</button>')
for name,title in groups.items():
    out.append(f'<section id="{name}"><h2>{title}</h2><div class="scroll"><table><tr><th>Cấu hình<th>Recall@5<th>Recall@10<th>Precision@5<th>MRR@10</tr>')
    for c in 'ABCD':
        out.append('<tr><td>'+c+''.join(f'<td class="bar" style="--p:{v*100}%">{v:.1%}' for v in summary[name][c].values())+'</tr>')
    out.append('</table></div><p>Chọn mã câu để xem thứ hạng. Màu xanh đánh dấu điều trong phiếu tham chiếu. Các đường dẫn giải thích điểm cộng, chưa xác nhận áp dụng pháp luật.</p>')
    for k,r in rows.items():
        if r['group']!=name:continue
        gold=set(r['gold'])
        n=[len(gold & set(t[:5])) for t in r['top'].values()]
        out.append(f'<details><summary><strong>{k}</strong> Số điều khớp trong top 5 &nbsp; <em>{" → ".join(map(str,n))}</em> &nbsp; · &nbsp; Tham chiếu {", ".join(r["gold"])}</summary>')
        out.append('<div class="scroll"><table><tr><th>Hạng'+''.join(f'<th>{i}' for i in range(1,11))+'</tr>')
        for c,t in r['top'].items():
            out.append('<tr><td>'+c+''.join('<td>'+('<mark>'+a+'</mark>' if a in gold else a) for a in t)+'</tr>')
        out.append('</table></div>')
        for a in r['gold']:
            paths=r['paths'].get(a,{})
            out.append('<p><b>Điều '+a+'</b> · '+(' · '.join(escape(' → '.join(v['path'])) for h,v in paths.items() if h!='parent') or 'Ngoài top 10')+'</p>')
        out.append('</details>')
    out.append('</section>')
out.append('''<p>Đáp án được gán nhãn nội bộ. Không so điểm các nhóm với nhau. Bộ tự thiết kế chỉ kiểm tra cơ chế.</p>
<script>function show(b){document.querySelectorAll('section').forEach(x=>x.hidden=x.id!==b.dataset.key);document.querySelectorAll('button').forEach(x=>x.classList.toggle('active',x===b))}show(document.querySelector('button'))</script></html>''')
(base/'index.html').write_text('\n'.join(out))
