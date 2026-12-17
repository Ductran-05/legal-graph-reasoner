from extract_citations import *
source=read('sources.json')
units=source['units']
titles=source['titles']
def flat(s):return ' '.join(s.lower().split())
codes={'bộ luật hình sự':'BLHS','blhs':'BLHS','bộ luật tố tụng hình sự':'BLTTHS',
       'bltths':'BLTTHS','bộ luật dân sự':'BLDS','blds':'BLDS','luật xử lý vi phạm hành chính':'XLVPHC',
       'luật xử lí vi phạm hành chính':'XLVPHC','luật xlvphc':'XLVPHC'}
kinds={'nghị định':'ND','nghị quyết':'NQ','thông tư liên tịch':'TTLT','thông tư':'TT','nđ':'ND','nq':'NQ','ttlt':'TTLT'}
other=['luật tố cáo','luật thi hành án hình sự','luật thi hành tạm giữ, tạm giam','luật trẻ em','luật hôn nhân và gia đình','luật công chứng','luật đất đai','luật doanh nghiệp','luật giao thông đường bộ','luật phòng, chống ma túy','luật tương trợ tư pháp','luật tổ chức viện kiểm sát nhân dân','luật quản lý, sử dụng vũ khí, vật liệu nổ và công cụ hỗ trợ','luật đầu tư','luật quốc tịch việt nam','hiến pháp','bộ luật lao động','pháp lệnh phòng, chống mại dâm','luật cư trú','luật đặc xá','luật trợ giúp pháp lý','luật luật sư']
def alternative(options):return '|'.join(map(re.escape,sorted(options,key=len,reverse=True)))
doc_rx=re.compile(r'\b(?:'+alternative([*codes,*other])+r')\b')
numbered=re.compile(r'\b('+alternative(kinds)+r')\s+(?:số )?(\d{1,3})\s*/\s*(\d{4})\b')
blocker=re.compile(r'^(?:luật|bộ luật|pháp lệnh|thông tư|nghị quyết|nghị định|hiến pháp|quyết định|công văn|thông tư liên tịch)\b')
def named(s):
    m=numbered.match(s)
    if m:return f'{kinds[m[1]]}{int(m[2]):02d}-{m[3]}'
    m=doc_rx.match(s)
    if m:
        code=codes.get(m[0],m[0])
        if code in docs[:4]:
            year=re.match(r'\s*(?:năm )?(1999|1985|2003|2005|1995)\b',s[m.end():])
            if year:return code+'-'+year[1]
            if code=='BLHS' and re.match(r' sửa đổi,? bổ sung (?:năm )?2017',s[m.end():]):return 'BLHS-AMEND-2017'
        return code
    return None
def identify(row,text,prev):
    start,end=row['start'],row['end']
    before=flat(text[max(0,start-150):start])
    after=flat(text[end:end+300])
    raw=re.sub(r'^[,:;\s)]*(?:(?:của|tại|theo) )?','',after)
    d=named(raw.replace('pháp lệnh pháp lệnh ','pháp lệnh '))
    if d:return d,'named'
    if re.match(r'^(?:(?:bộ )?luật|nghị quyết|nghị định|thông tư) (?:này|nêu trên)\b',raw):
        return prev,'context'
    if blocker.match(raw):return None,'unknown_document'
    if row['article'] and after.startswith('.'):
        heading=after[1:].strip()
        choices=[doc for doc in docs if len(t:=titles.get(doc+':'+row['article'],''))>=9 and heading.startswith(flat(t))]
        if len(choices)==1:return choices[0],'heading'
    # Một chuỗi địa chỉ có thể dùng chung tên văn bản nằm ở cuối.
    chain=re.match(r'^(?:(?:, |và |hoặc |, và )?(?:(?:điểm [a-zđ] |khoản \d+[a-z]? )*điều \d+[a-z]?\b[ ,]*)){1,8}(?:của )?',after)
    if chain and (d:=named(after[chain.end():])):return d,'shared_suffix'
    match=re.search(r'(?:^|\s)('+alternative(codes)+r')(?: năm)?(?: 20\d\d)?[, :]*(?:tại )?$',before)
    if match:return codes[match[1]],'prefix'
    return prev,'context' if prev else 'unresolved'
def resolve(text):
    prior=None;last=-999;prior_a=None;rows=extract(text)
    for r in rows:
        between=text[max(0,last):r['start']]
        if len(between)>500 or re.search(r'\b(?:luật|nghị quyết|nghị định|thông tư|pháp lệnh)\b',flat(between)[80:]):
            prior=None;prior_a=None
        d,how=identify(r,text,prior)
        if how in ['named','heading','prefix','shared_suffix']:
            prior=d
            prior_a=r['article']
        elif how=='unknown_document':prior=None;prior_a=None
        last=r['end']
        addr=r['article']
        if not addr:
            addr=prior_a
            how='relative'
        key=d+':'+addr if d and addr else None
        detail='.'.join(filter(None,[key,r['clause'],r['point']])) if key else None
        line,retired=units.get(detail,(None,False))
        if how in ['context','relative','unknown_document','unresolved'] or not key:
            state='review'
        elif d=='BLHS-AMEND-2017':state='review'
        elif d not in docs:state='external'
        elif key not in units:state='not_found'
        elif units[key][1] or retired:state='retired'
        elif r['complex'] or not line:state='check_unit'
        else:state='matched'
        r.update(doc=d,method=how,key=key,unit=detail,state=state,line=line,article_line=units.get(key,[None])[0])
    return rows
if __name__=='__main__':
    questions=read('questions.json')
    data={i:resolve(q['answer']) for i,q in questions.items()}
    save('citations.json',data)
    print(Counter(r['state'] for rr in data.values() for r in rr))
    print(Counter(r['method'] for rr in data.values() for r in rr))
    print(Counter(r['doc'] for rr in data.values() for r in rr if r['state']=='matched'))
