from parse import targets
from run import *
import random
def test():
    lock()
    g=read('layer1.json');units=g['units']
    for phrase,values in [('điểm a, c và e khoản 1 Điều 28','28.1.a 28.1.c 28.1.e'),('các Điều 25, 26 và 27','25 26 27'),('khoản 1 và khoản 2 Điều này','9.1 9.2'),('các khoản 2, 3 và 4 Điều 206, Điều 207, Điều 208','206.2 206.3 206.4 207 208')]:
        assert [v for _,v in targets(phrase,'9')]==values.split()
    assert units['169.2.a']['line']==1165
    assert units['169.2']['line']==1164
    assert not g['unresolved']
    assert all(u in units and n in units[u]['lines'] and v in units for u,p,v,n,text in g['links'])
    assert any(u=='NQ/2.21' and v=='51.1.x' for u,p,v,*_ in g['links'])
    assert all(norm(m['match']) in norm(units[m['unit']]['text']) for v in read('layer2.json')['nodes'].values() for m in v['mentions'])
    sample=[]
    for p,n in [('DAN_CHIEU',40),('HUONG_DAN',10)]:
        sample.extend(random.Random(12).sample([row for row in g['links'] if row[1]==p],n))
    save('audit50.json',sample)
    result=read('results.json')
    assert len(result)==56 and len(read('inventory.json'))==231
    assert len(set(result))==56
    for v in result.values():
        for articles in v['top'].values():
            assert len(articles)==len(set(articles))==10
            assert all(a in units and not units[a]['retired'] and '/' not in a and '.' not in a for a in articles)
        assert all(a in units for a in v['gold'])
    print('OK',len(result))
if __name__=='__main__':test()
