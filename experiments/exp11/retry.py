from audit import state,root
from run import verify
import collect,sys
verify()
for n in sys.argv[1:]:
    p=root/'raw'/(n+'.json')
    if p.exists():
        assert state(p) in ('incomplete','invalid_id','invalid_format')
        folder=root/'failed'
        folder.mkdir(exist_ok=True)
        p.rename(folder/(n+'-'+str(len(list(folder.glob(n+'-*.json'))))+'.json'))
    collect.call(int(n))
