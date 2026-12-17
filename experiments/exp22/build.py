from cohort import *
sys.path.insert(0,str(exp/'exp19'))
from diagnose import trace,rank,R
sys.path.insert(0,str(exp/'exp21a'))
import embed
def labels():
    codex=read('review.json')
    judge=read('judge.json')
    assert set(ids)==set(codex)==set(judge)
    out={}
    for i in ids:
        c,d=set(codex[i]),set(judge[i])
        assert c|d<=set(g[i]['blhs'])
        out[i]=dict(consensus=sorted(c&d),codex=sorted(c),judge=sorted(d),all=g[i]['blhs'],
                    exact=sorted(c) if c==d else [],disputed=sorted(c^d))
    return out
def verify():
    for f,h in read('lock.json').items():assert sha(f)==h,f
def build():
    R.l2=graph
    pools={}
    rewrites=read('rewrite.json')
    for i in ids:
        text=' . '.join(rewrites[i]) or body(i)
        result,parts=trace(text)
        b=rank(parts,0,0)[0]
        c=rank(parts,1,0)[0]
        assert result['top']['B']==b[:10] and result['top']['C']==c[:10]
        direct={a for a,v in parts.items() if 'concept' in v}
        union=list(dict.fromkeys(b[:10]+[a for a in b if a in direct]+sorted(direct-set(b))))
        assert set(c[:10])<=set(union)
        equal=b[:len(union)]
        assert len(equal)==len(union)
        pools[i]=dict(B10=b[:10],equal=equal,union=union,C=c[:10])
    save('pools.json',pools)
    return pools
def configure(pools):
    embed.cases={i:{'union':sorted(set(x['union']+x['equal']))} for i,x in pools.items()}
    embed.root=root
    original=embed.inputs
    def inputs():
        texts,groups=original()
        for i in ids:texts['q/'+i]=body(i)
        return texts,groups
    embed.inputs=inputs
if __name__=='__main__':
    if sys.argv[1:]==['lock']:
        assert not (root/'lock.json').exists()
        save('labels.json',labels())
        files=['../exp17/'+f for f in ['layer2.json','concepts.json']]+['../exp12/retrieve.py','../exp12/layer1.json','../exp16/pipeline.py','../exp19/diagnose.py','../exp21a/embed.py','../exp21b/infer.py','../exp18/questions.json','../exp18/gold.json','../exp18/citations.json','../exp03/metadata.json','cohort.json','review.json','judge.json','labels.json','rewrite.json','cohort.py','judge.py','rewrite.py','build.py','score.py','protocol.md']
        save('lock.json',{p:sha(p) for p in files})
    else:
        verify()
        configure(build())
        embed.run()
