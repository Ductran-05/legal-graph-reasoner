"""Kiểm tra hợp đồng và nguồn. Không thực thi điều kiện pháp lý."""
import jsonschema
from examples import nfc,source_doc
from schemas import read,root
from functools import lru_cache
import re
def require(ok,msg):
    if not ok:raise ValueError(msg)
@lru_cache(None)
def validator(kind):
    schema=read(kind+'.schema.json')
    cls=jsonschema.Draft202012Validator
    cls.check_schema(schema)
    return cls(schema,format_checker=cls.FORMAT_CHECKER)
nodes=read('../exp12/layer2.json')['nodes']
units=read('../exp12/layer1.json')['units']
doc=lru_cache(None)(source_doc)
def mapping(rows,key='id'):
    out={r[key]:r for r in rows}
    require(len(rows)==len(out),'Trùng '+key)
    return out
def atom(a,types,unit=None):
    s=a['subject'];p=a['predicate']
    domain,target={'HAS_ACTOR':('EVENT','PERSON'),'HAS_OBJECT':('EVENT','OBJECT'),
        'OWNS':('PERSON','OBJECT'),'HAS_ACTION':('EVENT',None),'HAS_METHOD':('EVENT',None),
        'HAS_VALUE':('OBJECT',None)}[p]
    require(types.get(s)==domain,'Sai miền hoặc biến chưa khai báo')
    if target:require(types.get(a['target'])==target,'Sai kiểu đích')
    if 'concept' in a:
        c=a['concept']
        require(c in nodes and p==('HAS_METHOD' if c=='deceit' else 'HAS_ACTION'),'Sai loại concept')
        if unit:require(any(m['unit']==unit for m in nodes[c]['mentions']),'Concept khác nguồn')
MULT={'tỷ':10**9,'triệu':10**6,'nghìn':10**3,'ngàn':10**3,None:1}
def parse_vnd(s):
    """Số tiền viết bằng chữ số: 2000000 đồng, 2.000.000 đồng, 13 triệu đồng, 1,3 triệu, 1 tỷ VNĐ. Không đọc số viết bằng chữ."""
    m=re.fullmatch(r'(\d{1,3}(?:\.\d{3})+|\d+(?:,\d+)?)\s*(tỷ|triệu|nghìn|ngàn)?\s*(đồng|VND|VNĐ)?',nfc(s).strip())
    if not m or not (m[2] or m[3]):return None
    from decimal import Decimal
    n=Decimal(m[1].replace('.','').replace(',','.'))*MULT[m[2]]
    return int(n) if n==int(n) else None
def validate_fact(data):
    validator('fact').validate(data)
    question=nfc(data['question'])
    types={k:v['type'] for k,v in mapping(data['entities']).items()}
    events=mapping(data['events'])
    require(set(events)=={k for k,v in types.items() if v=='EVENT'},'Sai danh sách sự kiện')
    mapping(data['facts'])
    seen=set()
    for f in data['facts']:
        a=f['atom'];ev=f['evidence'];e=f['event']
        atom(a,types)
        require(e in events and (types[a['subject']]!='EVENT' or a['subject']==e),'Lẫn lần xảy ra')
        if 'span' in ev:
            x=ev['span']
            require(0<=x['start']<x['end']<=len(question) and question[x['start']:x['end']]==nfc(x['quote']),'Sai trích đoạn')
        key=(e,a['subject'],a['predicate'],a.get('target',a.get('concept',a.get('measure'))))
        require(key not in seen,'Trùng hoặc mâu thuẫn trong cùng ngữ cảnh')
        seen.add(key)
        if a['predicate']=='HAS_VALUE':
            require(ev['truth']!='FALSE','Không dùng phủ định làm giá trị')
            if ev['origin']=='missing':require(a['value'] is None,'Không tự điền số')
            elif ev['origin']=='stated':
                require(a['value'] is not None,'Thiếu số')
                s=nfc(ev['span']['quote'])
                require(parse_vnd(s)==a['value'],'Giá trị không khớp số tiền')
            else:require(a['value'] is None,'Chưa xác nhận số')
        if 'concept' in a and ev['origin']=='stated':
            text=nfc(ev['span']['quote']).lower()
            require(any(nfc(term).lower() in text for term in nodes[a['concept']]['terms']),'Thiếu thuật ngữ tường minh')
            require(not re.search(r'\b(không|chưa)\s*$',question[:ev['span']['start']].lower()),'Cắt mất phủ định')
            require(('không' in text.split())==(ev['truth']=='FALSE'),'Cần rà phủ định')
    for f in data['facts']:
        a=f['atom']
        if a['predicate'] in ('OWNS','HAS_VALUE'):
            x=a.get('target',a['subject'])
            require((f['event'],f['event'],'HAS_OBJECT',x) in seen,'Vật không thuộc ngữ cảnh')
def validate_rules(data):
    validator('rule').validate(data)
    rules=mapping(data['rules'])
    digest,lines=doc()
    graph={k:set() for k in rules}
    for k,r in rules.items():
        src=r['source'];u=src['unit'];line=src['line'];types=r['variables']
        require(src['sha256']==digest and u in units and not units[u]['retired'] and units[u]['line']==line,'Sai văn bản hoặc vị trí')
        require(nfc(src['quote'])==lines[line-1],'Trích dẫn khác DOCX')
        if r['effective_from'] and r['effective_to']:
            require(r['effective_from']<r['effective_to'],'Khoảng hiệu lực rỗng')
        def visit(x):
            op=x['op']
            if op=='ATOM':atom(x['atom'],types,u)
            elif op=='DISTINCT':
                require(x['left']!=x['right'] and types.get(x['left']) and types.get(x['left'])==types.get(x['right']),'Sai biến so sánh')
            elif op=='RANGE':
                b=x['bounds']
                require(types.get(b['subject'])=='OBJECT' and b['lower']<b['upper'],'Sai khoảng')
                require(b['lower_closed'] and not b['upper_closed'] and
                    f"từ {b['lower']:,} đồng đến dưới {b['upper']:,} đồng".replace(',','.') in nfc(src['quote']),'Khoảng chưa được đối chiếu với nguồn')
            elif op=='CALL':
                target=x['rule']
                require(target in rules and rules[target]['variables']==types,'Sai đích hoặc chữ ký')
                graph[k].add(target)
            elif op=='NOT':visit(x['arg'])
            else:
                for arg in x['args']:visit(arg)
        visit(r['when'])
        for x in r['unless']:visit(x)
    done=set()
    def walk(k,path):
        require(k not in path,'Gọi vòng')
        if k in done:return
        for t in graph[k]:walk(t,path|{k})
        done.add(k)
    for k in graph:walk(k,set())
def validate_binding(case,rule,binding):
    types={v['id']:v['type'] for v in case['entities']}
    require(set(binding)==set(rule['variables']) and all(types.get(binding[k])==v for k,v in rule['variables'].items()),'Sai phép gán biến')
    require(len(set(binding.values()))==len(binding),'Mẫu yêu cầu hai người riêng biệt')
    facts={(f['atom']['subject'],f['atom']['predicate'],f['atom'].get('target')) for f in case['facts']
           if f['event']==binding['$e'] and f['evidence']['truth']=='TRUE'}
    for p,s,t in [('HAS_ACTOR','$e','$a'),('HAS_OBJECT','$e','$x'),('OWNS','$b','$x')]:
        require((binding[s],p,binding[t]) in facts,'Sai vai trò hoặc ngữ cảnh')
