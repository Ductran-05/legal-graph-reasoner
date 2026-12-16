from prepare import *
from concurrent.futures import ThreadPoolExecutor
import runpy
def verify():
    for name,digest in s.read(root/'lock.json').items():
        assert hashlib.sha256((root.parent/name).read_bytes()).hexdigest()==digest,name
verify()
s.base=root
if __name__=='__main__':
    import collect
    def call(i):
        try:collect.call(i)
        except Exception as exc:print(i,type(exc).__name__,flush=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(call,range(len(collect.batches))))
