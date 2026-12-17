"""Tách địa chỉ, giữ offset trên nội dung NFC gốc."""
from prepare import *
num=r'\d{1,3}[a-z]?\b'
letter=r'[a-zđ]\b'
def seq(label,item):
    return rf'(?:các\s+)?{label}\s+({item}(?:(?:\s*,\s*|\s+(?:và|hoặc)\s+)(?:{label}\s+)?{item})*)'
article=seq('điều',num)
pattern=re.compile(rf'\b(?:{seq("điểm",letter)}[,;]?\s+)?(?:{seq("khoản",num)}[,;]?\s+)?(?:{article}|điều\s+(này)\b)',re.I)
def extract(text):
    out=[]
    for m in pattern.finditer(text):
        pts=re.findall(r'\b[a-zđ]\b',(m[1] or '').lower())
        ks=re.findall(num,(m[2] or '').lower())
        nums=re.findall(num,(m[3] or '').lower()) or [None]
        for j,a in enumerate(nums):
            clauses=ks if not j else []
            for k in clauses or [None]:
                for p in (pts if not j else []) or [None]:
                    out.append(dict(start=m.start(),end=m.end(),evidence=m[0],article=a,clause=k,point=p,
                                    list_ref=len(nums)>1,complex=bool(pts and (not ks or len(ks)>1))))
    return out
if __name__=='__main__':
    for t in ['điểm a, c và e khoản 1 Điều 28','các Điều 25, 26 và 27','khoản 1 và khoản 2 Điều này']:
        print([(r['article'],r['clause'],r['point']) for r in extract(t)])
