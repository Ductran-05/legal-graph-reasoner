from resolve_documents import resolve,units
from prepare import read,nfc
q,c,g,r=[read(x+'.json') for x in ('questions','citations','gold','report')]
assert len(q)==231 and q.keys()==c.keys()==g.keys()
for i,rows in c.items():
    text=q[i]['answer']
    assert text==nfc(text) and rows==resolve(text)
    for x in rows:
        assert text[x['start']:x['end']]==x['evidence']
        if x['state']=='matched':
            assert units[x['unit']]==[x['line'],False] and not units[x['key']][1]
    assert set(g[i]['matched'])=={x['key'] for x in rows if x['state']=='matched'}
assert [x['key'] for x in resolve('Điều 2 Nghị quyết 04/2025 và Điều 2 BLHS')]==['NQ04-2025:2','BLHS:2']
assert len(resolve('điểm a, c và e khoản 1 Điều 28 BLHS'))==3
assert resolve('Điều 2')[0]['state']=='review'
assert resolve('Điều 2 BLHS. Điều này')[-1]['state']=='review'
assert sum(len(v) for v in r['suspects'].values())==19
assert sum(len(v['removed']) for v in r['changes'].values())==26
m=r['metrics']['exp17/rewrite_only_auto_D/total']
assert [round(100*m[k]['R5'],1) for k in ('old','sensitivity','blhs','all_docs')]==[53,61.1,64.8,62.4]
print('OK · 231 câu, offset NFC, địa chỉ, đối chứng exp17')
