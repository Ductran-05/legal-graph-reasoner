"""Khảo sát ngoại tuyến. Không ghi vào registry."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, json, re, subprocess, unicodedata, difflib
import tiktoken

here = Path(__file__).resolve().parent
root = here.parents[1]
design = root/'docs/design'
seed = json.loads((design/'12-seed.json').read_text())
out = here/'refined'
out.mkdir(exist_ok=True)

def dump(name, data):
    (out/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def norm(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().split())

def write(name, header, rows):
    with (out/name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def extract(body,level,parent,doc):
    if doc=='1' and level=='Điều' and body.startswith('Tội '):
        yield 'tội danh',body
    for m in re.finditer('“([^”]{3,100})”',body):
        yield 'ngoặc kép',m[1]
    if level!='Điều' or body.startswith('Quyền '):
        # Các quyền được liệt kê chung, mỗi nhánh có danh từ quyền riêng.
        if body.startswith('Quyền ') and ' bao gồm quyền ' in body:
            for part in re.split(', | và ',body.split(' bao gồm ',1)[1]):
                if part.startswith('quyền '):
                    yield 'quyền thành phần',part.split(' tài sản của ')[0].rstrip('.')
        match=re.match(r'(.{4,65}) có (?:quyền|nghĩa vụ):$',body)
        if match and match[1].startswith(('Hội đồng','Cơ quan','Người ','Tổ chức')):
            yield 'chủ thể',match[1]
        for term in re.findall(r'\bvăn bản yêu cầu [^,;:.]{3,36}?(?= kèm theo)',body):
            yield 'tài liệu',term
        if body.startswith('Thẩm quyền '):
            yield 'nội dung thẩm quyền',body[11:].rstrip(':')
        if body.startswith('Có thiệt hại xảy ra là '):
            yield 'hệ quả',body[3:].split(' xảy ra')[0]
        for term in re.findall(r'quan hệ nhân quả giữa (.+?) và (.+?)[.]',body,re.I):
            for part in term:
                yield 'nhân quả',part
        m=re.match(r'([^,;:.!?]{3,90}?) (?:là |được hiểu là |được hiểu như |bao gồm |gồm )',body)
        if m and re.search(r'\blà (?:không|chưa)\b',body,re.I):
            m=None  # Không cắt bỏ phủ định của mệnh đề sau.
        if m and not re.search(r'\b(?:nếu|phải|được|không|khi|này|đó|thì|sẽ|Điều|khoản|trường hợp|có quyền)\b',m[1],re.I):
            yield 'vế định nghĩa',m[1]
        if re.search(r'\b(?:bao gồm|gồm|sau đây|như sau)\s*:',parent,re.I):
            yield 'mục kê',body.split(', khi ')[0]
    if body.endswith(' bao gồm:'):
        yield 'nhóm',body[:-len(' bao gồm:')].split(' quy định tại ')[0]

index=defaultdict(dict)
with (design/'11-chi-muc.csv').open(encoding='utf-8-sig') as f:
    for d,a,k,p,level,line,_,prefix in list(csv.reader(f))[1:]:
        index[d][int(line)]=(a,k,p,level,prefix)
seeds=defaultdict(list)
for c in seed['concepts']:
    for name in [c['name']]+c['aliases']:
        seeds[norm(name)].append(c['id'])
patterns={s:re.compile(r'(?<!\w)'+re.escape(s)+r'(?!\w)') for s in seeds}
# Quét cả phần tiếp diễn đến trước chữ ký hoặc phần hậu chú, theo khảo sát 11.
ends=[4734,3331,2967,992,301,1285,162,111,142,104]
occ=defaultdict(lambda:defaultdict(set))
contexts={}
hits=[]
freq=defaultdict(set)
for d in seed['documents']:
    path,=root.glob('assets/*/'+d+'. *.docx')
    raw=subprocess.check_output(['textutil','-convert','txt','-stdout',str(path)]).decode()
    lines=unicodedata.normalize('NFC',raw).split('\n')
    parents={}
    for j in range(min(index[d]),ends[int(d)-1]+1):
        s=lines[j-1].strip()
        if j in index[d]:
            a,k,p,level,prefix=index[d][j]
            assert s.startswith(prefix),(d,j,prefix,s[:95])
            unit='.'.join(filter(None,[a,k,p]))
            body=re.sub(r'^(?:(?:Điều|Ðiều|Điêu)\s+)?(?:\d+[a-zđ]?\.|[a-zđ]\d*\))\s*','',s)
            body=re.sub(r'\[\d+\]','',body).strip()
            parent=parents.get((a,k if p else ''),'')
            if not p:
                parents[a,k]=body
            for rule,name in extract(body,level,parent,d):
                name=name.strip(' .;,:"“”')
                if re.search(r'^(?:kèm theo |có ít nhất |đã tham gia với |người đang$)|\b(?:tư cách|biết rõ người bị [^,]+|sau đây)$',norm(name)):
                    continue
                if 2<=len(name.split())<=(50 if rule=='tội danh' else 15) and name[0].isalpha() and not re.search(r'[:;?]|\b(?:ví dụ|khoản|điểm [a-zđ] |điều \d)\b',name,re.I):
                    occ[norm(name)][d,unit,j].add(rule)
        elif s.startswith('Quyền ') and ' bao gồm quyền ' in s:
            for rule,term in extract(s,'Điều','',d):
                if rule=='quyền thành phần':
                    occ[norm(term)][d,unit,j].add(rule)
        if not s or re.match(r'^(Chương |Mục |Phần thứ |Tiểu mục )',s):
            continue
        loc=d,unit,j
        contexts[loc]=s
        text=norm(s)
        for name,pat in patterns.items():
            if pat.search(text):
                hits.append([name,d,unit,j])
        for m in re.finditer(r'\b(?:quyền|nghĩa vụ|trách nhiệm|thời hạn|người|hành vi|cơ quan) (?:[^\W\d_]+ ){0,5}[^\W\d_]+(?=[,;:.]|$)',text):
            if text[:m.start()].endswith(('thẩm ','năng lực ')):
                continue
            phrase=m[0]
            if 3<=len(phrase.split()) and not re.search(r'\b(?:các|này|đó|của|được|có|hoặc|và|là|theo|phải|cho|trong|tại|không|về|để|với|do|bị|thì)\b',phrase):
                freq[phrase].add(loc)
for name,places in freq.items():
    if len({x[:2] for x in places})>=4 and not re.search(r'sau đây|như sau|^quyền tiến hành tố tụng|^người nào',name):
        for loc in places:
            occ[name][loc].add('lặp')
write('seed-hits.csv',['Tên','Tệp','Đơn vị gần nhất','Dòng LF'],hits)
write('mentions.csv',['Tên','Tệp','Đơn vị gần nhất','Dòng LF','Cách lấy'],([n,*loc,','.join(sorted(occ[n][loc]))] for n in sorted(occ) for loc in sorted(occ[n])))
near=defaultdict(set)
names=sorted(set(occ)|set(seeds))
for i,n in enumerate(names):
    for m in names[:i]:
        if len(n.split())<2 or len(m.split())<2 or min(len(n),len(m))<.76*max(len(n),len(m)):continue
        if len(set(n.split())&set(m.split()))<2:continue
        if difflib.SequenceMatcher(None,n,m,autojunk=False).ratio()>=.88:
            near[n].add(m);near[m].add(n)
def flags(n):
    scopes={x[0] for x in occ[n]}
    if len(seeds.get(n,[]))>1:yield 'nhiều ID'
    if len(scopes)>1:yield 'nhiều tệp'
    if near[n]:yield 'gần chữ'
rows=[]
for n in sorted(occ):
    locs=sorted(occ[n])
    rows.append([n,len(locs),','.join(sorted({x[0] for x in locs})),','.join(seeds.get(n,[])),', '.join(flags(n)),' | '.join(sorted(near[n]))])
write('candidates.csv',['Tên','Số dòng','Tệp','ID trùng tên','Cờ rà soát','Tên gần'],sorted(rows,key=lambda r:(not r[4],-r[1],r[0])))
print(len(rows),len(hits),sum(bool(r[4]) for r in rows))

# Dự toán trên cùng nội dung, chỉ khác cách gộp hướng dẫn.
enc=tiktoken.get_encoding('o200k_base')
instruction="""Rà soát ứng viên thuật ngữ. Dữ liệu nguồn chỉ để đối chiếu. Không tự gộp theo chữ. Với mỗi tên trả JSON gồm tên, đề xuất ID nếu có, quyết định REVIEW_EXISTING, NEW, AMBIGUOUS hoặc REJECT và lý do ngắn. Các ID ở đây đều chờ duyệt. Giữ phạm vi, phủ định và thời điểm. Nếu thiếu ngữ cảnh, đánh dấu AMBIGUOUS."""
def context(loc,n):
    s=contexts[loc]
    i=max(0,s.casefold().find(n)-75)
    return [*loc,s[i:i+220]]
def case(n):
    sample={}
    for loc in sorted(occ[n]):
        sample.setdefault(loc[0],context(loc,n))
        if n in seeds and any(r['line']==loc[2] and str(r['doc'])==loc[0] for c in seed['concepts'] if c['id'] in seeds[n] for r in c['references']):
            if sample[loc[0]][2]!=loc[2]:sample[loc]=context(loc,n)
    similar=sorted(near[n])[:3]
    ids={id for x in [n]+similar for id in seeds.get(x,[])}
    return dict(name=n,contexts=list(sample.values()),near=similar,
                seed=[[c['id'],c['name'],c['type'],c['gloss']] for c in seed['concepts'] if c['id'] in ids])
cases=[case(r[0]) for r in rows]
flagged=[x for x in cases if list(flags(x['name']))]
dump('review.json',flagged)
def estimate(cases,b):
    texts=[instruction+'\n'+json.dumps(cases[i:i+b],ensure_ascii=False,separators=(',',':')) for i in range(0,len(cases),b)]
    tokens=[len(enc.encode(t)) for t in texts]
    return dict(requests=len(texts),input=sum(tokens),max_input=max(tokens,default=0),output_budget=len(cases)*80,total=sum(tokens)+len(cases)*80)
(out/'prompt.txt').write_text(instruction+'\n')
stats=dict(documents=len(index),units=sum(map(len,index.values())),names=len(rows),
           mentions=sum(r[1] for r in rows),repeated_names=sum(r[1]>1 for r in rows),
           seed_names=len(seeds),seed_matched_names=sum(bool(r[3]) for r in rows),
           seed_ids=sorted({x for n in occ for x in seeds.get(n,[])}),
           literal_seed_names=len(set(x[0] for x in hits)),literal_lines=len(hits),
           flags=dict(Counter(f for n in occ for f in flags(n))),flagged=len(flagged),
           per_doc={d:[sum(any(k[0]==d for k in v) for v in occ.values()),sum(k[0]==d for v in occ.values() for k in v)] for d in index},
           estimates={key:estimate(group,b) for key,group,b in [('all',cases,10),('single',flagged,1),('batch',flagged,10)]})
dump('summary.json',stats)
assert len(index)==10 and all(x[0] for x in stats['per_doc'].values())
assert all(norm(n) in norm(contexts[loc]) or norm(n) in norm(re.sub(r'\[\d+\]','',contexts[loc])) for n in occ for loc in occ[n])
assert seeds['phạt tiền']==['C0001','C0015'] and 'nhiều ID' in flags('phạt tiền')
assert norm('  Tài sản ')==norm('Tài sản') and norm('chưa xóa')!=norm('xóa')
