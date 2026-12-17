from schemas import *
import hashlib,subprocess,unicodedata
def nfc(s):return unicodedata.normalize('NFC',s)
def source_doc():
    path=next(root.parents[1].glob('assets/*/1. *.docx'))
    lines=nfc(subprocess.check_output(['textutil','-convert','txt','-stdout',str(path)]).decode()).split('\n')
    return hashlib.sha256(path.read_bytes()).hexdigest(),lines
def triple(s,p,t):
    return dict(subject=s,predicate=p,**({'concept':t} if p in semantic['enum'] else {'target':t}))
def rule(k,digest,lines):
    line=read('../exp12/layer1.json')['units'][k]['line']
    src=dict(document='BLHS',sha256=digest,unit=k,line=line,quote=lines[line-1])
    def atom(*args):return dict(op='ATOM',atom=triple(*args))
    conditions=[atom('$e','HAS_ACTOR','$a'),atom('$e','HAS_OBJECT','$x'),
        atom('$b','OWNS','$x'),dict(op='DISTINCT',left='$a',right='$b'),
        atom('$e','HAS_ACTION','theft' if k=='173.1' else 'take')]
    if k=='174.1':conditions.append(atom('$e','HAS_METHOD','deceit'))
    conditions.append(dict(op='RANGE',bounds=dict(subject='$x',measure='asset_value',unit='VND',
        lower=2000000,upper=50000000,lower_closed=True,upper_closed=False)))
    return dict(id='branch_'+k.replace('.','_'),source=src,status='cần xác nhận',scope='partial',
        effective_from=None,effective_to=None,variables={'$e':'EVENT','$a':'PERSON','$b':'PERSON','$x':'OBJECT'},
        when=dict(op='AND',args=conditions),unless=[],
        omitted=['Nhánh giá trị thấp và các điểm đi kèm','Khung khác, điều kiện chung, ngoại lệ, hiệu lực và chế tài'],
        effect=dict(kind='branch_match_only',modality='screening'))
def case(name,s,action,amount,method=None):
    entities=[dict(id=k,type=t) for k,t in [('a','PERSON'),('b','PERSON'),('x','OBJECT'),('e','EVENT')]]
    fs=[]
    def add(key,atom,phrase=None,truth='TRUE',ask=None,reason=None):
        ev=dict(truth=truth,origin='stated')
        if phrase:
            start=s.index(phrase)
            ev['span']=dict(start=start,end=start+len(phrase),quote=phrase)
        if ask:ev.update(truth='UNKNOWN',origin='missing',ask=ask)
        if reason:ev.update(origin='assessment',reason=reason)
        fs.append(dict(id=key,event='e',atom=atom,evidence=ev))
    add('actor',triple('e','HAS_ACTOR','a'),s.split('.')[0])
    add('asset',triple('e','HAS_OBJECT','x'),'chiếc máy')
    add('owner',triple('b','OWNS','x'),'chiếc máy của B')
    if action:
        add('action',triple('e','HAS_ACTION',action),'trộm cắp' if action=='theft' else 'chiếm đoạt tài sản')
    else:
        add('action',triple('e','HAS_ACTION','theft'),'lấy',ask='Cần làm rõ cách lấy và mục đích nào?',
            reason='Từ lấy chưa đủ để gắn nhãn hành vi.')
    if method is not None:
        add('method',triple('e','HAS_METHOD','deceit'),'dùng thủ đoạn gian dối' if method else 'không dùng thủ đoạn gian dối',
            truth='TRUE' if method else 'FALSE')
    add('amount',dict(subject='x',predicate='HAS_VALUE',measure='asset_value',unit='VND',value=amount,approximate=False),
        str(amount)+' đồng' if amount is not None else None,ask='Chiếc máy có giá trị bao nhiêu tại thời điểm xảy ra sự việc?' if amount is None else None)
    return dict(schema_version='exp23-v0.1',case_id=name,question=s,entities=entities,
        events=[dict(id='e',occurred_on=None)],facts=fs)
if __name__=='__main__':
    doc=source_doc()
    save('rules.json',dict(schema_version='exp23-v0.1',rules=[rule(k,*doc) for k in ['173.1','174.1']]))
    examples=[case('lower','A trộm cắp chiếc máy của B trị giá 2000000 đồng.','theft',2000000),
        case('upper','A dùng thủ đoạn gian dối chiếm đoạt tài sản là chiếc máy của B trị giá 50000000 đồng.','take',50000000,True),
        case('negative','A chiếm đoạt tài sản là chiếc máy của B trị giá 3000000 đồng. A không dùng thủ đoạn gian dối.','take',3000000,False),
        case('unknown','A lấy chiếc máy của B. Chưa rõ giá trị.',None,None)]
    (root/'cases').mkdir(exist_ok=True)
    for c in examples:save('cases/'+c['case_id']+'.json',c)
