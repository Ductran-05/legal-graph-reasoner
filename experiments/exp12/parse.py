from data import *
import csv,collections
index=base.parents[1]/'docs/design/11-chi-muc.csv'
digit=r'\d+[a-z]?\b'
point=r'[a-zđ]\b'
def series(tag,atom):
    return rf'(?:các )?{tag} ({atom}(?:(?:, | và | hoặc )(?:{tag} )?{atom})*)'
article_id=rf'(?:{digit}|này)'
refs=re.compile(rf'(?:{series("điểm",point)} )?(?:{series("khoản",digit)} )?{series("điều",article_id)}')
def targets(text,article):
    for m in refs.finditer(norm(text)):
        pts=re.findall(r'\b[a-zđ]\b',m[1] or '') or ['']
        ks=re.findall(digit,m[2] or '') or ['']
        for j,a in enumerate(re.findall(digit+'|này',m[3])):
            # Trong danh sách hỗn hợp, khoản chỉ đi với điều đầu.
            if j and m[2]:
                yield m[0],a
                continue
            for k in ks:
                for p in pts:
                    yield m[0],'.'.join(filter(None,[article if a=='này' else a,k,p]))
def parse():
    rows=list(csv.reader(index.open(encoding='utf-8-sig')))
    units={};edges=[];unresolved=[]
    for d,name,last in [('1','blhs',4734),('7','nq04',162)]:
        lines=nfc((src/(name+'.txt')).read_text()).split('\n')
        starts={int(r[5]):'.'.join(filter(None,r[1:4])) for r in rows if r[0]==d}
        heads={n:i for n,i in starts.items() if '.' not in i}
        starts={}
        for n in range(min(heads),last+1):
            body=re.sub(r'\[\d+\]','',lines[n-1]).strip()
            if n in heads:
                a=heads[n];clause=a;starts[n]=a
            elif m:=re.match(r'^(\d+[a-z]?)\.(?!\d)',body):
                clause=a+'.'+m[1];starts[n]=clause
            elif m:=re.match(r'^([a-zđ])\)',body):
                starts[n]=clause+'.'+m[1]
        assert len(starts)==len(set(starts.values()))
        prefix='' if d=='1' else 'NQ/'
        for n in range(min(starts),last+1):
            raw=lines[n-1]
            text=re.sub(r'\[\d+\]','',raw).strip()
            text=re.split('Điều này được sửa đổi, bổ sung lần',text)[0].strip()
            if n in starts:
                uid=prefix+starts[n]
                units[uid]=dict(line=n,doc=name,parent=uid.rpartition('.')[0] or None,lines=[],text='')
            if not text or re.match(r'^(Chương |Mục |Phần thứ )',text) or text.isupper():continue
            v=units[uid]
            v['text']=(v['text']+' '+text).strip()
            v['lines'].append(n)
            if n in starts and '.' not in uid:text=re.sub(r'^[ĐÐ]iều \d+[a-z]?\.\s*','',text)
            if name=='nq04' and ('Ví dụ' in text or not re.match(r'^(?:\d+\.|Về )',text)):continue
            for phrase,dest in targets(text,uid.split('.')[0]):
                if name=='nq04' and (dest.split('.')[0] not in ('51','52') or 'bộ luật hình sự' not in norm(text)):continue
                if dest==uid:continue
                kind='HUONG_DAN' if name=='nq04' else 'DAN_CHIEU'
                edge=[uid,kind,dest,n,phrase]
                if dest in units or dest in starts.values():edges.append(edge)
                else:unresolved.append(edge)
    for u,v in units.items():
        v['retired']='(được bãi bỏ)' in norm(v['text'])
        assert v['text'] and (not v['parent'] or v['parent'] in units),u
    edges=[e for e in edges if not units[e[0]]['retired'] and not units[e[2]]['retired']]
    assert sum('.' not in i and '/' not in i for i in units)==410
    assert all(i in units for i in ['33','69','317','217a','256a'])
    print(len(units),collections.Counter(e[1] for e in edges),len(unresolved),unresolved[:3])
    save('layer1.json',dict(units=units,links=edges,unresolved=unresolved))
if __name__=='__main__':parse()
