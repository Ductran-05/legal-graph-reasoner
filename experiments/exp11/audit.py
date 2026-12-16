from run import *
from collections import Counter
import json

def state(path):
    obj=s.read(path)
    if obj['finish']!='stop' or not obj['content']:return 'incomplete'
    try:data=json.loads(obj['content'].strip().removeprefix('```json').removesuffix('```'))
    except ValueError:return 'invalid_json'
    if not isinstance(data,dict) or not set(data)<=set(obj['keys']):return 'invalid_id'
    if not all(isinstance(v,dict) for v in data.values()):return 'invalid_format'
    return 'ok'

if __name__=='__main__':
    keys=Counter()
    log={}
    for folder in ('raw','failed'):
        for path in sorted((root/folder).glob('*.json')):
            obj=s.read(path)
            if folder=='raw':keys.update(obj['keys'])
            log[str(path.relative_to(root))]=dict(status=state(path),keys=obj['keys'],usage=obj['usage'])
    expected=set(s.read(root/'sample.json'))
    assert set(keys)<=expected and all(v==1 for v in keys.values())
    print(len(keys),[(k,v['status']) for k,v in log.items() if v['status']!='ok'])
    usage=sum((Counter({k:v for k,v in item['usage'].items() if type(v)==int}) for item in log.values()),Counter())
    print(usage)
    s.save(root/'audit.json',dict(usage=usage,batches=log,missing=sorted(expected-set(keys))))
