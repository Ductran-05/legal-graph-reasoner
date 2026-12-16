"""Quy tắc thử sau khi quan sát đầu ra. Không dùng ID điều, điểm hay graph mẫu."""
import re

def normalize(text, raw):
    f=dict(raw)
    line=re.sub(r'^\w\)\s*|\[\d+\]|[.;]$','',text).strip()
    if not re.match(r'^\w\)',text):
        if 'penalties' in f:
            items=f['penalties']
            if isinstance(items,str):items=[items]
            f['penalties']=[part for item in items for part in re.split(r' hoặc (?=tù chung thân|phạt tù|tịch thu)',item)]
        return f
    def replace(field, value):
        f[field]=[value]
    if line.startswith('Đã bị ') and ('legal' in f or 'past' in f or 'actor_state' in f):
        f.pop('legal',None)
        replace('past',re.split(' về |,',line[len('Đã bị '):])[0])
    if line.startswith('Gây ') and 'consequence' in f:
        replace('consequence',line[4:])
    if ' là ' in line and 'object_state' in f:
        replace('object_state',line.split(' là ',1)[1])
    if 'purpose' in f and ' để ' in line:
        replace('secondary',line.split(' để ')[0])
    if 'legal' in f and line.startswith('Tái phạm'):
        f.pop('traits',None)
        replace('legal',line)
    if 'methods' in f and line.startswith(('Lợi dụng ','Dùng ')):
        f['methods']=line.split(' hoặc ')
    return f
