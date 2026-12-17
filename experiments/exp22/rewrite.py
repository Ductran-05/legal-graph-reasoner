from judge import *
if __name__=='__main__':
    def run(n):
        items={i:P.norm(body(i)) for i in ids[n:n+P.REWRITE_BATCH]}
        w=P.Work(root)
        result,_=w.ask(f'rewrite/{n//P.REWRITE_BATCH}',P.REWRITE.format(items=json.dumps(items,ensure_ascii=False,indent=0)),
                         lambda d:d if isinstance(d,dict) else None,3000)
        assert result and all(isinstance(result.get(i),list) and result[i] for i in items)
        return {i:[s for a in result[i] if (s:=P.NUM.sub('',str(a)).strip())] for i in items}
    with ThreadPoolExecutor(2) as pool:
        out=list(pool.map(run,range(0,len(ids),P.REWRITE_BATCH)))
    save('rewrite.json',{i:v for d in out for i,v in d.items()})
