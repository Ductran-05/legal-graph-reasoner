from pathlib import Path
import re,json,unicodedata as ud,hashlib
base=Path(__file__).resolve().parent
src=base.parent/'exp01/src'
book=Path.home()/'workspace/Agent-Graph-Rag/data/raw/questions.xlsx'
def nfc(s):return ud.normalize('NFC',str(s))
def norm(s):return ' '.join(nfc(s).lower().split())
def save(f,obj):(base/f).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def read(f):return json.loads((base/f).read_text())
def questions():
    import openpyxl
    ws=openpyxl.load_workbook(book,read_only=True,data_only=True).active
    return {str(a):(norm(t or ''),norm(q or ''),norm(ans or '')) for a,_,_,_,t,q,ans,_ in list(ws.values)[1:]}
mentions=re.compile(r'\bđiều\s+(\d+[a-z]?)(?:\s*(?:,|và|hoặc)\s*\d+[a-z]?\b)*')
focus=set(map(str,range(168,176)))
general=set('9 12 17 51 52 53 69 70 71'.split())
