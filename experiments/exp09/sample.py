from pathlib import Path
import hashlib,json,unicodedata,sys
root=Path(__file__).resolve().parent
old=root.parent/'exp08'
sys.path.insert(0,str(old))
import extract as api
lines=unicodedata.normalize('NFC',(root.parent/'exp01/src/blhs.txt').read_text()).split('\n')
spans={6:['6','6.1'],19:['19','19.1','19.2','19.3'],30:['30','30.body'],33:['33','33.1','33.1.a','33.1.b','33.1.c','33.2','33.2.a','33.2.b','33.2.c','33.3'],180:['180','180.1','180.2']}
units={}
for start,ids in zip([48,104,159,181,1336],spans.values()):
    for n,i in enumerate(ids,start):
        text=lines[n-1] if i!='6.1' else ' '.join(lines[48:50])
        if '.' not in i:assert text.startswith('Điều '+i+'.')
        units[i]=dict(line=n,text=text,parent=i.rpartition('.')[0] or None,retired=False)
api.base=root
api.units=units
api.groups={k:[k]+[i for i,v in units.items() if v['parent']==k] for k in units if k.count('.')==1}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    api.save(root/'units.json',units)
    api.save(root/'lock.json',{str(p.relative_to(root.parent)):digest(p) for p in [old/'extract.py',old/'normalize.py',old/'build.py',root/'gold.json',root/'units.json',root/'sample.py']})
