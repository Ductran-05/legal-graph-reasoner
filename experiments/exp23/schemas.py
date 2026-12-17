"""Sinh JSON Schema 2020-12 cho hai hợp đồng thử nghiệm."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):return json.loads((root/name).read_text(encoding='utf8'))
def save(name,data):(root/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def obj(**p):
    return dict(type='object',properties=p,required=list(p),additionalProperties=False)
def arr(items,n=0):return dict(type='array',items=items,minItems=n)
def choice(*v):return dict(enum=list(v))
def const(v):return dict(const=v)
def either(*v):return dict(oneOf=list(v))
def ref(name):return {'$ref':'#/$defs/'+name}
def string(pattern):return dict(type='string',pattern=pattern)
text=string(r'\S')
ident=string(r'^[a-z][a-z0-9_]*$')
var=string(r'^\$[a-z][a-z0-9_]*$')
num=dict(type='integer',minimum=0)
date=dict(type='string',format='date')
nullable=lambda x:either(x,const(None))
types=choice('PERSON','EVENT','OBJECT')
concept=choice('theft','take','deceit')
version=const('exp23-v0.1')
relations=choice('HAS_ACTOR','HAS_OBJECT','OWNS')
semantic=choice('HAS_ACTION','HAS_METHOD')
def schema(title,body,**defs):
    return {'$schema':'https://json-schema.org/draft/2020-12/schema','title':title,**body,'$defs':defs}
def atoms(v):
    return [obj(subject=v,predicate=relations,target=v),obj(subject=v,predicate=semantic,concept=concept)]
span=obj(start=num,end=num,quote=text)
amount=obj(subject=ident,predicate=const('HAS_VALUE'),measure=const('asset_value'),
           unit=const('VND'),value=nullable(num),approximate=dict(type='boolean'))
subst=either(obj(truth=choice('TRUE','FALSE'),origin=const('stated'),span=span),
             obj(truth=const('UNKNOWN'),origin=const('missing'),ask=text),
             obj(truth=const('UNKNOWN'),origin=const('assessment'),span=span,reason=text,ask=text))
fact=obj(id=ident,event=ident,atom=ref('atom'),evidence=ref('evidence'))
facts=schema('Phiếu sự kiện vụ việc',obj(schema_version=version,case_id=ident,question=text,
    entities=arr(obj(id=ident,type=types),1),events=arr(obj(id=ident,occurred_on=nullable(date)),1),
    facts=arr(ref('fact'),1)),fact=fact,atom=either(*atoms(ident),amount),evidence=subst)

source=obj(document=const('BLHS'),sha256=string('^[a-f0-9]{64}$'),
    unit=string(r'^[0-9]+[a-z]?(\.[0-9]+[a-z]?(\.[a-zđ])?)?$'),line=dict(type='integer',minimum=1),quote=text)
expr=ref('expr')
interval=obj(subject=var,measure=const('asset_value'),unit=const('VND'),lower=num,upper=num,
             lower_closed=dict(type='boolean'),upper_closed=dict(type='boolean'))
forms=[obj(op=const(k),args=arr(expr,2)) for k in ('AND','OR','EXACTLY_ONE')]
forms.extend([obj(op=const('NOT'),arg=expr),obj(op=const('ATOM'),atom=either(*atoms(var))),
    obj(op=const('RANGE'),bounds=interval),obj(op=const('DISTINCT'),left=var,right=var),
    obj(op=const('CALL'),rule=ident)])
rule=obj(id=ident,source=ref('source'),status=const('cần xác nhận'),scope=const('partial'),
    effective_from=nullable(date),effective_to=nullable(date),
    variables=dict(type='object',propertyNames={'pattern':var['pattern']},additionalProperties=types,minProperties=1),
    when=expr,unless=arr(expr),omitted=arr(text,1),
    effect=obj(kind=const('branch_match_only'),modality=const('screening')))
rules=schema('Quy tắc kiểm tra một nhánh',obj(schema_version=version,rules=arr(ref('rule'),1)),
    rule=rule,source=source,expr=either(*forms))
if __name__=='__main__':
    save('fact.schema.json',facts)
    save('rule.schema.json',rules)
