from pathlib import Path
from collections import Counter,defaultdict
import json,csv,unicodedata as u,re,subprocess,hashlib
out=Path(__file__).resolve().parent
base=out.parent
root=base.parents[1]
def load(path):
    with (base/path).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(name,head,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head);w.writerows(rows)
def norm(s):return ' '.join(u.normalize('NFC',s).casefold().split())
rows=[]
for name,h in [('noise','fde0f1993e276af96ebec97bcd517cb1fe2afa50a9e0b21c3270472ec2c628de'),('review','76abe6ca93e143b3f17f5f975f8f1db89288b0021356fb8174b950c5e05d6de4'),('keep','715a157ffd6406331c5a27a00903ab2a7fe119a869c0b09ae6cd58998a18449e')]:
    path='validation/'+name+'.csv'
    assert hashlib.sha256((base/path).read_bytes()).hexdigest()==h
    rows.extend(load(path))
docs={}
for i in range(1,11):
    file,=(root/'assets').glob('*/'+str(i)+'. *.docx')
    docs[str(i)]=u.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(file)]).decode()).split('\n')
names={row[0]:i for i,row in enumerate(rows)}
sources=defaultdict(list)
for n,d,a,j,rule in load('refined/mentions.csv'):
    s=docs[d][int(j)-1].strip()
    assert n in norm(re.sub(r'\[\d+\]','',s)),(n,d,j)
    sources[names[n]].append((d,a,j,rule,s))
# Nhóm do Codex gán theo STT đã khóa bằng SHA-256. Không cấp ID.
decisions={}
def mark(kind,ids,reason):
    for chunk in ids.split():
        a,*b=map(int,chunk.split('-'))
        for i in range(a,b[0]+1 if b else a+1):
            assert i not in decisions,(i,kind,decisions.get(i))
            decisions[i]=(kind,reason)
for t,ids in {
'PERSON':'14 27 29-32 34 36 45 58-61 67 71-74 107 110 121-123 144 190 347-348 350 534-535',
'ORGANIZATION':'44 52 56 75-76 82 166 515',
'LEGAL_CONCEPT':'26 57 69 77 79 81 91 95-97 117 120 129 137 155-157 160 173-175 179 182-184 247 253 260-261 277 302 304-305 312 316-318 342 397 420 434 451 487 489 493 500 506 508-509 516-518 520 527-528 530 536-537 542 425 375 185 280',
'RIGHT':'28 38-39 43 51 127 414-415',
'OBLIGATION':'37 41 47 64',
'CATEGORY':'68 93 139-141 171 201 205-210 212 214 227 340',
'STATE':'246 322 512',
'OBJECT':'138 186 187 245 147 499 307-308 403 410 473-474 510 513 522 544',
'ACTION':'33 46 86-87 94 101-103 146 228-231 234 264-265 290 433 449 494-495 514',
'METHOD':'85 275-276 388-389',
'CHARACTERISTIC':'78 222',
'LOCATION':'92 471',
'TIME':'195 197 269 271 455-462 465 523 525',
'SANCTION':'65 130 132 134 233 235-236 418 484 485',
'PURPOSE':'504',
'QUANTITY':'339',
'CONSEQUENCE':'443'
}.items():mark(t,ids,'Nhãn có thể tra riêng. Chỉ đề xuất kiểu trong phạm vi nguồn.')
mark('FRAGMENT','1-2 20 22 40 55 99 105-106 109 115 125 133 145 153 267 283 288 343 366 376 401 405 408 429 481 483 505 541','Đọc lại cả dòng. Cụm bị cắt hoặc thiếu thành phần quyết định nghĩa.')
mark('CONTEXT','0 3-7 9-10 15-19 21 25 42 63 104 112 114 118-119 128 200 211 213 249 390 402 437-442 468-469 478 538-540','Giữ làm ngữ cảnh, tham chiếu hoặc toán tử trong đơn vị nguồn.')
mark('SPLIT','8 12 23-24 35 54 70 80 83-84 88-90 116 124 126 131 135-136 142-143 149-152 158-159 161-164 176-178 180-181 188-189 191 193-194 196 198-199 202-204 216-221 223-224 226 232 237-244 251-252 254-259 262-263 266 268 270 272-274 278-279 281-282 284-286 289 291-301 303 309-311 313-315 319-321 324 329 331 333 335 337-338 344-346 352-365 367-370 372-374 377-380 384 386-387 391-396 398-400 407 411-413 416-417 419 421-424 426-428 430-432 435-436 444-448 450 453-454 463-464 466-467 470 472 479-480 486 488 490-492 496-498 501-503 507 511 519 521 524 526 529 531 533 545','Giữ ở mẫu sự kiện, danh sách hoặc điều kiện. Tách vai, biến và phạm vi trước khi gán ID.')
mark('SCOPE','49-50 53 62 66 108 113 250','Kiểm tra nghĩa theo phạm vi hoặc thời điểm. Không gộp dựa trên tên.')
mark('SCOPE','11 13 48 98 100 111 148 154 165 167-170 215 225 287 306 341 349 371 404 406 409 543','Kiểm tra vai trò, lĩnh vực hoặc phạm vi trước khi lập chỉ mục.')
mark('SPLIT','172 192 248 325-327 351 381-382 452 475-477 482 532','Tách chủ thể, đặc tính hoặc quan hệ trong nguồn.')
mark('VALUE','323 328 330 332 334 336 383 385','Lưu đại lượng và đơn vị kèm quy tắc quy đổi cục bộ.')
assert set(decisions)==set(range(546))
notes={14:'Có giải thích trong nguồn. Không loại vì kết thúc bằng được.',57:'Của là danh từ trong ngữ cảnh này.',187:'Khái niệm đối tượng có thể dùng theo vai địa điểm.',425:'Nguồn có cả vật và tài sản. Không giả định là số tiền.',50:'Giữ hai ứng viên C0001 và C0015. Xét phạm vi từng mệnh đề.',541:'Kiểm tra dấu ngoặc kép đóng trước khi tách.',343:'Thiếu vế sau là, cần giữ trạng thái được tuyên bố.',20:'Tách tên đầy đủ và tên quy ước sau từ gọi.',22:'Tách tên đầy đủ và tên quy ước sau từ gọi.',24:'Tách danh sách rồi gắn tên quy ước theo nguồn.'}
other={'SPLIT','FRAGMENT','SCOPE','CONTEXT','VALUE'}
report=[]
for i in range(546):
    t,why=decisions[i]
    n,old,typ,_,ids,flags,near,count,d,a,j=rows[i]
    assert len(sources[i])==int(count)
    report.append([i,n,old,t if t in other else 'CANDIDATE','' if t in other else t,notes.get(i,why),d,a,j,ids,near])
head=['STT','Tên','Ban đầu','Xử lý','Kiểu dự kiến','Căn cứ','Tệp','Đơn vị','Dòng LF','Seed','Gần chữ']
write('decisions.csv',head,report)
write('scope.csv',head,[r for r in report if r[3]=='SCOPE'])
write('sources.csv',['STT','Tệp','Đơn vị gần nhất','Dòng LF','Cách lấy','Nguyên dòng NFC'],([i,*s] for i in range(546) for s in sources[i]))
print(Counter(x[3] for x in report),Counter(x[3] for x in report[:26]),sum(len(sources[i]) for i in range(546)))
pairs={tuple(sorted((i,names[n]))) for i,x in enumerate(rows) for n in x[6].split(' | ') if n}
special={(49,53):'Mốc đang thực hiện cần đối chiếu',(67,98):'Vai người và quan hệ đại diện có thể khác kiểu',(80,84):'So sánh mệnh đề đầy đủ, không gộp hai vế cắt',(94,576):'Kiểm tra đối tượng của thông báo',(66,113):'Đối chiếu phạm vi chế tài trước khi duyệt bí danh'}
pairs.update(special)
pairs.update([(493,527),(156,157)])
allpairs=[]
for i,j in sorted(pairs):
    why=special.get((i,j))
    if why:status='REVIEW'
    elif any(decisions.get(x,('',))[0] in ('FRAGMENT','CONTEXT') for x in (i,j)):
        status='SKIP';why='Trả về ngữ cảnh nguồn trước khi so nghĩa'
    else:
        status='KEEP_SEPARATE';why='Chưa đủ căn cứ đồng nhất hai tên'
        if rows[i][0].startswith('tội ') and rows[j][0].startswith('tội '):why='Khác nhãn phân loại hoặc tiêu đề. Giữ các yếu tố phân biệt.'
    allpairs.append([rows[i][0],rows[j][0],status,why,*rows[i][-3:],*rows[j][-3:]])
write('pairs.csv',['A','B','Xử lý','Ghi chú','Tệp A','Đơn vị A','Dòng A','Tệp B','Đơn vị B','Dòng B'],allpairs)
print(len(pairs),Counter(x[2] for x in allpairs))
combined=[[r[1],r[4],r[3],r[5],*r[6:9],r[9]] for r in report]
combined.extend([r[0],r[2],'PRIOR',r[3],*r[-3:],r[4]] for r in rows[546:])
assert len({r[0] for r in combined})==1084
assert sum(len(sources[i]) for i in range(546))==1256
allowed={'PERSON','ORGANIZATION','ACTION','EVENT','OBJECT','STATE','MENTAL_STATE','CHARACTERISTIC','LEGAL_CONCEPT','METHOD','PURPOSE','CONSEQUENCE','QUANTITY','TIME','LOCATION','SANCTION','OBLIGATION','CATEGORY','RIGHT'}
queue=[r for r in combined if r[2] in ('CANDIDATE','PRIOR')]
assert all(r[1] in allowed for r in queue)
h=['Tên','Kiểu dự kiến','Nhóm','Ghi chú','Tệp mẫu','Đơn vị','Dòng LF','ID khớp tên']
write('merged-review.csv',h,combined)
write('shortlist.csv',h,queue)
print(len(queue),Counter(x[1] for x in queue))
