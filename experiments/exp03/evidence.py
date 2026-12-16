from pathlib import Path
import subprocess,unicodedata,csv,re
here=Path(__file__).resolve().parent
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).lower().split())
with (here/'new.csv').open(encoding='utf-8-sig') as f:
    rows=[r for r in list(csv.reader(f))[1:] if float(r[2])>=.9]
docs={};evidence=[]
for i,r in enumerate(rows,1):
    for side,start in enumerate((9,12)):
        d,a,j=r[start:start+3]
        if d not in docs:
            file,=here.parents[1].glob('assets/*/'+d+'. *.docx')
            docs[d]=unicodedata.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(file)]).decode()).split('\n')
        s=docs[d][int(j)-1].strip()
        n=r[side]; pos=norm(re.sub(r'\[\d+\]','',s)).find(n)
        assert pos>=0,(n,s)
        evidence.append([i,n,d,a,j,s])
        if i in (2,5,12,13,17,18,22,30,42):print(i,s[max(0,pos-26):pos+len(n)+43])
with (here/'labels.csv').open(encoding='utf-8-sig') as f:
    labels={(a,b):(d,why) for a,b,d,why in list(csv.reader(f))[1:]}
assert set(labels)=={tuple(r[:2]) for r in rows}
with (here/'evidence.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['STT','Tên','Tệp','Đơn vị gần nhất','Dòng LF','Nguyên dòng NFC'])
    w.writerows(evidence)
with (here/'review42.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['STT','A','B','Cosine','Đề xuất','Lý do','Tệp A','Đơn vị A','Dòng A','Tệp B','Đơn vị B','Dòng B'])
    for i,r in enumerate(rows,1):w.writerow([i,*r[:3],*labels[tuple(r[:2])],*r[9:]])
