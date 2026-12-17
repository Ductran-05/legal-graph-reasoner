"""exp14 · Bước 2b: LLM đề xuất liên kết giữa các concept tự phát hiện. Gọi API có phí."""
from common import *
from prompts import relate_prompt
from graph import concepts

if __name__ == '__main__':
    verify()
    cs = concepts(True)
    items = [dict(id=cid, name=c['name'], type=max(c['types'], key=c['types'].get),
                  articles=sorted({m['unit'].split('.')[0] for m in c['mentions']}, key=int))
             for cid, c in cs.items()]
    resp = call('raw/relate-v2.json', relate_prompt(items), max_tokens=4000)
    print(resp['finish'], resp['usage'])
