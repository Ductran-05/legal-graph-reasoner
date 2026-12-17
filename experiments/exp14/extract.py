"""exp14 · Bước 1: LLM trích khái niệm theo từng điều. Gọi API có phí."""
from common import *
from prompts import extract_prompt
from concurrent.futures import ThreadPoolExecutor

RETRY_NOTE = '\n\nLưu ý: lần trước trả lời không dùng được. Chỉ trả JSON object, không có chữ nào khác.'


def jobs():
    units = load('units.json')
    seed = load('seed.json')
    for a in dict.fromkeys(u.split('.')[0] for u in units):
        rows = {k: v['text'] for k, v in units.items() if k.split('.')[0] == a}
        yield a, extract_prompt(seed, rows), set(rows)


def usable(resp, keys):
    if resp['finish'] != 'stop' or not resp['content']:
        return None
    try:
        data = parse_json(resp['content'])
    except ValueError:
        return None
    return data if isinstance(data, dict) and set(data) <= keys else None


def run(job):
    a, prompt, keys = job
    first = call(f'raw/extract/{a}.json', prompt)
    if usable(first, keys) is not None:
        return a, 'first'
    retry = call(f'raw/retry/{a}.json', prompt + RETRY_NOTE)
    return a, 'retry' if usable(retry, keys) is not None else 'failed'


def responses():
    """Phản hồi dùng được cho mỗi điều: lượt đầu, nếu hỏng thì lượt gọi lại."""
    out = {}
    for a, _, keys in jobs():
        for d in ('extract', 'retry'):
            p = root / 'raw' / d / f'{a}.json'
            if p.exists():
                data = usable(json.loads(p.read_text()), keys)
                if data is not None:
                    out[a] = (d, data)
                    break
    return out


if __name__ == '__main__':
    verify()
    with ThreadPoolExecutor(3) as pool:
        for a, status in pool.map(run, list(jobs())):
            print(a, status, flush=True)
