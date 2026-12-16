"""Cô lập lỗi theo lô ở lớp chạy thử, giữ nguyên build.py."""
import tempfile,shutil
from audit import state
from run import *
def build(control):
    sample=s.read(root/'sample.json')
    failed=set(sample)
    with tempfile.TemporaryDirectory(dir=root.parent) as tmp:
        tmp=Path(tmp)
        (tmp/'raw').mkdir()
        for p in (root/'raw').glob('*.json'):
            first=root/'failed'/(p.stem+'-0.json')
            src=first if first.exists() else p
            data=s.read(src)
            if state(src) in ('ok','invalid_json'):
                shutil.copyfile(src,tmp/'raw'/p.name)
                failed.difference_update(data['keys'])
        if control:
            # Đối chứng ngoại tuyến: cấp tập trường rỗng cho mọi dòng.
            s.save(tmp/'raw'/'remaining.json',dict(keys=sorted(failed),finish='stop',content='{}'))
            failed=set()
        selected={k:v for k,v in sample.items() if k not in failed}
        s.save(tmp/'sample.json',selected)
        s.base=tmp
        try:runpy.run_path(str(old/'build.py'))
        finally:s.base=root
        name='control.json' if control else 'graph.json'
        shutil.copyfile(tmp/name,root/name)
        if not control:
            shutil.copyfile(tmp/'frames.json',root/'frames.json')
            s.save(root/'excluded.json',sorted(failed))
