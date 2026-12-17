from pathlib import Path
import sys,json,hashlib,re,unicodedata
root=Path(__file__).resolve().parent
prev=root.parent/'exp12'
sys.path.insert(0,str(prev))
def load(p):return json.loads((root/p).read_text())
def save(p,obj):(root/p).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
def digest(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def verify():
    for p,h in load('lock.json').items():assert digest(p)==h,p
