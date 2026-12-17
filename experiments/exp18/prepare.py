from pathlib import Path
import hashlib,json,re,sys,unicodedata,csv
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent
prev=base.parent
book=Path.home()/'workspace/Agent-Graph-Rag/data/raw/questions.xlsx'
sys.path.insert(0,str(prev/'exp04'))
def nfc(t):return unicodedata.normalize('NFC',t)
def read(p):return json.loads((base/p).read_text())
def save(p,x):(base/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
docs=['BLHS','BLTTHS','BLDS','XLVPHC','ND250-2025','ND282-2025','NQ04-2025','NQ03-2020','NQ02-2022','TTLT01-2017']
def prepare():
    import openpyxl
    from source import read_docs,load
    rows=iter(openpyxl.load_workbook(book,read_only=True,data_only=True).active.values)
    header=next(rows)
    data={}
    for row in rows:
        rec={k:nfc(str(v)) if v is not None else '' for k,v in zip(header,row)}
        key=rec['qa_number']
        assert key and key not in data
        data[key]=rec
    assert len(data)==231
    save('questions.json',data)
    lines=read_docs()
    index=load(base.parents[1]/'docs/design/11-chi-muc.csv')
    units={};meta={};titles={}
    for j,code in enumerate(docs,1):
        src=lines[str(j)]
        starts={int(n):a for d,a,k,p,level,n,*_ in index if d==str(j) and level=='Điều'}
        source=next(base.parents[1].glob(f'assets/*/{j}. *.docx'))
        last=max(int(n) for d,a,k,p,level,n,*_ in index if d==str(j))
        for n in range(min(starts),last+1):
            t=re.sub(r'\[\d+\]','',src[n-1]).strip()
            if n in starts:
                a=code+':'+starts[n];clause=a;uid=a
                titles[a]=re.sub(r'^\S+\s+\d+[a-z]?\.?\s*','',t).strip().rstrip('.').lower()
            elif m:=re.match(r'^(\d+[a-z]?)\.(?!\d)',t):
                clause=a+'.'+m[1];uid=clause
            elif m:=re.match(r'^([a-zđ])\)',t):uid=clause+'.'+m[1]
            else:continue
            units[uid]=[n,'bãi bỏ' in t.lower() and len(t)<75]
            for letter in re.findall(r';\s*([a-zđ])\)',t):
                units.setdefault(clause+'.'+letter,[n,False])
        meta[code]=dict(file=source.name,sha256=sha(source),articles=len(starts))
    save('sources.json',dict(workbook=sha(book),documents=meta,units=units,titles=titles))
if __name__=='__main__':prepare()
