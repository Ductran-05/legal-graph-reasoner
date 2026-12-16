from pathlib import Path
import csv,json,re,subprocess,unicodedata as u
here=Path(__file__).resolve().parent
root=here.parents[1]
prev=here.parent/'exp02'
def norm(s):return ' '.join(u.normalize('NFC',s).casefold().split())
def load(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(p,head,items):
 with (here/p).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(items)
def dump(p,data):(here/p).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def read_docs():
 return {str(i):u.normalize('NFC',subprocess.check_output(['textutil','-convert','txt','-stdout',str(next(root.glob(f'assets/*/{i}. *.docx')))]).decode()).split('\n') for i in range(1,11)}
