"""Exp24 · LLM lập phiếu sự kiện, bộ máy exp23 suy luận trên phiếu đó.

python3 run.py lock            khoá prompt, nhãn, bộ máy (trước mọi lần gọi API)
python3 run.py extract MODEL   gọi model, tối đa 3 lượt mỗi câu, lưu raw/ và sheets-MODEL.json
python3 run.py score           chấm, ghi report.json và report.md
"""
import hashlib, json, re, sys, time, unicodedata
from copy import deepcopy
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / 'exp23'))
import validate as V  # noqa: E402
from engine import Engine, T, F, U  # noqa: E402

MODELS = {  # mô hình chính khai báo trước: deepseek-v4-1-flash
    'deepseek-v4-1-flash': dict(temperature=0, max_tokens=4000, thinking={'type': 'disabled'}, reasoning_effort='low'),
    'gpt-6-luna': dict(max_tokens=4000, reasoning_effort='minimal'),
}
ATTEMPTS = 3
VERSION = 2  # v1: bản khoá đầu, lưu ở v1/. v2: hậu kiểm, xem README
APPROX_LEAD = r'(khoảng|hơn|gần|trên|dưới|tầm|chừng|xấp xỉ|ít nhất|tối đa)\s+'
APPROX = r'(khoảng|hơn|gần|trên|dưới|tầm|chừng|xấp xỉ|ít nhất|tối đa)\s*$'


def nfc(s):
    return unicodedata.normalize('NFC', s)


def read(p):
    return json.loads(Path(p).read_text(encoding='utf8'))


def save(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf8')


GOLD = read(HERE / 'gold.json')
NODES = read(EXP / 'exp12/layer2.json')['nodes']
VOCAB = {c: NODES[c]['terms'] + NODES[c].get('hints', []) for c in ('theft', 'take', 'deceit')}
STRICT = {c: NODES[c]['terms'] for c in VOCAB}


def cases():
    qs = read(EXP / 'exp18/questions.json')
    out = [dict(g, set='synthetic', cid=g['id'], question=nfc(g['question'])) for g in GOLD['synthetic']]
    out += [dict(g, set='real', cid='q' + g['id'], question=nfc(qs[g['id']]['question'])) for g in GOLD['real']]
    return out


EXAMPLE = {
    'entities': [{'id': 'a', 'type': 'PERSON'}, {'id': 'b', 'type': 'PERSON'}, {'id': 'x', 'type': 'OBJECT'}, {'id': 'e1', 'type': 'EVENT'}],
    'events': [{'id': 'e1', 'occurred_on': None}],
    'facts': [
        {'id': 'actor', 'event': 'e1', 'atom': {'subject': 'e1', 'predicate': 'HAS_ACTOR', 'target': 'a'}, 'evidence': {'truth': 'TRUE', 'origin': 'stated', 'quote': 'A lấy'}},
        {'id': 'object', 'event': 'e1', 'atom': {'subject': 'e1', 'predicate': 'HAS_OBJECT', 'target': 'x'}, 'evidence': {'truth': 'TRUE', 'origin': 'stated', 'quote': 'chiếc máy'}},
        {'id': 'owner', 'event': 'e1', 'atom': {'subject': 'b', 'predicate': 'OWNS', 'target': 'x'}, 'evidence': {'truth': 'TRUE', 'origin': 'stated', 'quote': 'chiếc máy của B'}},
        {'id': 'action', 'event': 'e1', 'atom': {'subject': 'e1', 'predicate': 'HAS_ACTION', 'concept': 'theft'}, 'evidence': {'truth': 'UNKNOWN', 'origin': 'assessment', 'quote': 'lấy', 'reason': 'Từ lấy chưa đủ để xác định hành vi.', 'ask': 'A lấy chiếc máy bằng cách nào, có lén lút không?'}},
        {'id': 'value', 'event': 'e1', 'atom': {'subject': 'x', 'predicate': 'HAS_VALUE', 'measure': 'asset_value', 'unit': 'VND', 'value': None, 'approximate': False}, 'evidence': {'truth': 'UNKNOWN', 'origin': 'missing', 'ask': 'Chiếc máy trị giá bao nhiêu?'}},
    ]}


def prompt(question):
    vocab = '\n'.join(f'- {c}: ' + ', '.join(f'"{w}"' for w in ws) for c, ws in VOCAB.items())
    return f"""Nhiệm vụ: lập phiếu sự kiện dạng JSON cho câu hỏi pháp lý bên dưới. Phiếu chỉ ghi lại tình tiết mà câu hỏi kể. Không áp dụng pháp luật, không kết luận tội danh, không thêm điều câu hỏi không nói.

Quy tắc:
1. Thực thể: id viết thường, không dấu (a, b, x, e1...). type là PERSON, OBJECT hoặc EVENT. Tổ chức, công ty coi là PERSON. Mỗi lần xảy ra hành vi là một EVENT và có mục tương ứng trong events (occurred_on dạng YYYY-MM-DD hoặc null).
2. Chỉ dùng các mệnh đề sau:
   - HAS_ACTOR: subject là EVENT, target là PERSON thực hiện hành vi.
   - HAS_OBJECT: subject là EVENT, target là OBJECT tài sản bị tác động.
   - OWNS: subject là PERSON chủ tài sản, target là OBJECT. event là lần xảy ra có OBJECT đó.
   - HAS_ACTION: subject là EVENT, concept là "theft" hoặc "take".
   - HAS_METHOD: subject là EVENT, concept là "deceit".
   - HAS_VALUE: subject là OBJECT, measure "asset_value", unit "VND", value là số nguyên hoặc null, approximate true/false.
   Mỗi fact có id riêng, event là lần xảy ra mà fact thuộc về.
3. evidence có một trong ba dạng:
   - {{"truth": "TRUE" hoặc "FALSE", "origin": "stated", "quote": "..."}}
   - {{"truth": "UNKNOWN", "origin": "assessment", "quote": "...", "reason": "...", "ask": "..."}} khi câu hỏi có nhắc nhưng chưa đủ rõ.
   - {{"truth": "UNKNOWN", "origin": "missing", "ask": "..."}} khi câu hỏi không nói.
   quote phải chép nguyên văn, liên tục, đúng chính tả từ câu hỏi.
4. Concept chỉ ghi "stated" TRUE khi tình tiết được kể bằng một trong các cụm sau (quote phải chứa cụm đó):
{vocab}
   Nếu tình tiết chỉ được kể bằng từ khác (ví dụ "lấy", "lừa", "trộm", "không trả"), ghi UNKNOWN dạng assessment. Phủ định tường minh như "không dùng thủ đoạn gian dối" ghi FALSE, quote phải chứa chữ "không". Không tự suy concept này từ concept khác.
5. Không lấy tình tiết từ phần người hỏi nêu tên tội, hỏi về pháp luật hay trích dẫn luật (ví dụ "có bị truy cứu tội trộm cắp tài sản không", "Điều 173 nói người nào trộm cắp..."). Đó không phải sự việc đã xảy ra.
6. Giá trị: quote của HAS_VALUE stated gồm đúng con số và đơn vị, ví dụ "13 triệu đồng", "2.000.000 đồng". value là số nguyên VND tương ứng. Nếu ngay trước con số có "khoảng", "hơn", "gần", "trên", "dưới", "tầm" thì approximate là true. Không tự cộng, không ước tính. Câu hỏi không nêu giá trị thì dùng dạng missing với value null.
7. Nếu câu hỏi không kể sự việc cụ thể nào, chỉ trả về {{"no_event": true, "reason": "..."}}.

Ví dụ với câu "A lấy chiếc máy của B.":
{json.dumps(EXAMPLE, ensure_ascii=False)}

Chỉ trả về một đối tượng JSON gồm entities, events, facts. Không giải thích.

Câu hỏi:
{question}"""


def sha(s):
    return hashlib.sha256(s.encode('utf8') if isinstance(s, str) else s).hexdigest()


def locked_files():
    return {p: sha((HERE / p).read_bytes()) for p in ['run.py', 'gold.json', '../exp23/engine.py', '../exp23/validate.py', '../exp23/rules.json']}


# ---------- gọi API ----------
def env():
    out = {}
    for line in (EXP.parent / '.env').read_text().splitlines():
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip().strip('"\'')
    return out


def call(model, messages, path):
    body = dict(model=model, messages=messages, **MODELS[model])
    key = sha(json.dumps(body, ensure_ascii=False, sort_keys=True))
    if path.exists():
        d = read(path)
        if d['request_sha256'] == key:
            return d
        path.rename(path.with_suffix('.stale-' + str(int(time.time()))))
    import requests
    e = env()
    for n in range(3):
        try:
            r = requests.post(e['TROLLLLM_BASE_URL'].rstrip('/') + '/chat/completions',
                              headers={'Authorization': 'Bearer ' + e['TROLLLLM_API_KEY']}, json=body, timeout=180)
            if r.status_code == 200:
                j = r.json()
                d = {'request_sha256': key, 'model': model, 'content': j['choices'][0]['message'].get('content') or '',
                     'finish': j['choices'][0].get('finish_reason'), 'usage': j.get('usage', {})}
                path.parent.mkdir(parents=True, exist_ok=True)
                save(path, d)
                return d
            print('HTTP', r.status_code, path.name)
        except Exception as ex:  # mạng lỗi: không lưu cache
            print('ERR', type(ex).__name__, path.name)
        time.sleep(15 * (n + 1))
    return None


def parse(text):
    t = re.sub(r'^```(?:json)?|```$', '', text.strip(), flags=re.M).strip()
    i, j = t.find('{'), t.rfind('}')
    if i < 0 or j < i:
        raise ValueError('Không có JSON')
    return json.loads(t[i:j + 1])


# ---------- dựng và kiểm tra phiếu ----------
HINTS = {
    'Giá trị không khớp số tiền': 'quote của HAS_VALUE chỉ gồm con số và đơn vị (ví dụ "13 triệu đồng"), value phải đúng bằng số đó.',
    'Vật không thuộc ngữ cảnh': 'OWNS và HAS_VALUE của một vật phải có event là lần xảy ra có HAS_OBJECT tới chính vật đó.',
    'Sai miền hoặc biến chưa khai báo': 'subject phải đúng kiểu đã khai báo: HAS_ACTOR/HAS_OBJECT/HAS_ACTION/HAS_METHOD có subject là EVENT, OWNS có subject là PERSON, HAS_VALUE có subject là OBJECT.',
    'Sai kiểu đích': 'target của HAS_ACTOR và subject của OWNS là PERSON, target của HAS_OBJECT và OWNS là OBJECT.',
    'Thiếu thuật ngữ tường minh': 'concept dạng stated cần quote chứa một cụm trong danh sách ở quy tắc 4. Nếu không có, đổi sang UNKNOWN dạng assessment.',
    'Cần rà phủ định': 'quote có chữ "không" thì truth là FALSE, và ngược lại.',
    'Cắt mất phủ định': 'quote phải bao gồm cả chữ "không"/"chưa" đứng trước.',
    'Lẫn lần xảy ra': 'fact có subject là EVENT thì event phải chính là EVENT đó.',
    'Trùng hoặc mâu thuẫn trong cùng ngữ cảnh': 'mỗi mệnh đề chỉ ghi một lần trong một lần xảy ra.',
    'Sai danh sách sự kiện': 'mỗi thực thể EVENT phải có đúng một mục trong events.',
    'Không tự điền số': 'missing thì value là null.', 'Chưa xác nhận số': 'assessment thì value là null.', 'Thiếu số': 'stated thì value phải là số.',
    'Sai trích đoạn': 'quote phải chép nguyên văn từ câu hỏi.',
}


def diagnose(sheet, msg):
    """v2: tìm fact gây lỗi bằng cách kiểm từng fact (kèm các HAS_OBJECT làm ngữ cảnh) và gợi ý cách sửa."""
    ctx = [f for f in sheet['facts'] if isinstance(f, dict) and f.get('atom', {}).get('predicate') == 'HAS_OBJECT']
    bad = None
    for f in sheet['facts']:
        try:
            V.validate_fact({**sheet, 'facts': [f] + [c for c in ctx if c is not f]})
        except Exception as ex:
            if str(ex) == msg:
                bad = f
                break
    where = f" ở fact {bad.get('id')}: {json.dumps(bad, ensure_ascii=False)}" if bad else ''
    return f"{msg}{where}. Cách sửa: {HINTS.get(msg, 'xem lại quy tắc.')}"


def build(c, out):
    """Đầu ra LLM -> phiếu exp23. Tính start/end từ quote. Ném ValueError nếu sai."""
    if out.get('no_event'):
        return None
    sheet = {'schema_version': 'exp23-v0.1', 'case_id': c['cid'], 'question': c['question'],
             'entities': out.get('entities'), 'events': out.get('events'), 'facts': deepcopy(out.get('facts'))}
    q = c['question']
    for f in sheet['facts'] or []:
        ev = f.get('evidence', {})
        if 'quote' in ev:
            quote = nfc(ev.pop('quote'))
            i = q.find(quote)
            if not quote or i < 0:
                raise ValueError(f"Fact {f.get('id')}: quote không có nguyên văn trong câu hỏi: {quote!r}")
            m = re.match(APPROX_LEAD, quote) if VERSION >= 2 and f.get('atom', {}).get('predicate') == 'HAS_VALUE' else None
            if m:  # v2: "khoảng 3 triệu đồng" -> span "3 triệu đồng", từ chỉ mức nằm ngay trước span
                i, quote = i + m.end(), quote[m.end():]
            span = {'start': i, 'end': i + len(quote), 'quote': quote}
            f['evidence'] = {**{k: ev[k] for k in ('truth', 'origin') if k in ev}, 'span': span,
                             **{k: ev[k] for k in ('reason', 'ask') if k in ev}}
    V.nodes = {**NODES, **{c_: {**NODES[c_], 'terms': VOCAB[c_]} for c_ in VOCAB}}  # quy tắc từ vựng lớp 2
    try:
        try:
            V.validate_fact(sheet)
        except ValueError as ex:
            if VERSION < 2:
                raise
            raise ValueError(diagnose(sheet, str(ex))) from None
    finally:
        V.nodes = NODES
    for f in sheet['facts']:
        a, ev = f['atom'], f['evidence']
        if a.get('concept') and ev['origin'] == 'stated':  # chặn tất định: không lấy tình tiết từ câu hỏi pháp lý hay lời luật
            s0, s1 = ev['span']['start'], ev['span']['end']
            lo = max(q.rfind(ch, 0, s0) for ch in '.?!\n,;') + 1  # xét theo vế câu
            hi = min([i for i in (q.find(ch, s1) for ch in '.?!\n,;') if i >= 0] or [len(q)])
            before = q[lo:s0].lower()
            if q[hi:hi + 1] == '?' or re.search(r'điều\s+\d', before) or re.search(r'\btội\b', before):
                raise ValueError(f"Fact {f['id']}: concept lấy từ câu hỏi pháp lý hoặc lời luật, không phải tình tiết")
        if a['predicate'] == 'HAS_VALUE' and ev['origin'] == 'stated' and not a['approximate'] \
                and re.search(APPROX, q[:ev['span']['start']].lower()):
            raise ValueError(f"Fact {f['id']}: trước số tiền có từ chỉ mức gần đúng, approximate phải là true")
    return sheet


def extract(model):
    want = json.loads((HERE / 'lock.json').read_text())
    assert want['files'] == locked_files(), 'Tệp đã đổi sau khi khoá'
    results = {}
    for c in cases():
        msgs = [{'role': 'user', 'content': prompt(c['question'])}]
        tries = []
        for n in range(1, ATTEMPTS + 1):
            d = call(model, msgs, HERE / 'raw' / model / f"{c['cid']}-{n}.json")
            if d is None:
                tries.append({'error': 'network'})
                break
            try:
                out = parse(d['content'])
                sheet = build(c, out)
                tries.append({'ok': True, 'usage': d['usage']})
                results[c['cid']] = {'attempts': tries, 'no_event': sheet is None, 'sheet': sheet}
                break
            except Exception as ex:
                err = f'{type(ex).__name__}: {str(ex)[:300]}'
                tries.append({'error': err, 'usage': d['usage']})
                msgs = msgs[:1] + [{'role': 'assistant', 'content': d['content']},
                                   {'role': 'user', 'content': f'Phiếu chưa hợp lệ: {err}\nHãy sửa và trả lại toàn bộ JSON theo đúng quy tắc.'}]
        else:
            results[c['cid']] = {'attempts': tries, 'failed': True}
        if c['cid'] not in results:
            results[c['cid']] = {'attempts': tries, 'failed': True}
        print(c['cid'], 'ok' if not results[c['cid']].get('failed') else 'FAIL', len(tries))
    save(HERE / f'sheets-{model}.json', results)


# ---------- suy luận ----------
BUNDLE = read(EXP / 'exp23/rules.json')
ENGINE = Engine(BUNDLE)
SHORT = {T: 'T', F: 'F', U: 'U'}


def true_facts(sheet, e, pred):
    return [f['atom'] for f in sheet['facts'] if f['event'] == e and f['atom']['predicate'] == pred and f['evidence']['truth'] == T]


def candidates(sheet):
    """v2: chỉ xét lần xảy ra có ghi nhận hành vi (HAS_ACTION/HAS_METHOD, mọi giá trị chân lý). Không có thì xét tất cả."""
    evs = [e['id'] for e in sheet['events']]
    if VERSION < 2:
        return evs
    act = [e for e in evs if any(f['event'] == e and f['atom']['predicate'] in ('HAS_ACTION', 'HAS_METHOD') for f in sheet['facts'])]
    return act or evs


def bindings(sheet):
    for e in candidates(sheet):
        actors = [a['target'] for a in true_facts(sheet, e, 'HAS_ACTOR')] or [None]
        objs = [a['target'] for a in true_facts(sheet, e, 'HAS_OBJECT')] or [None]
        for a, x in product(actors, objs):
            owners = [o['subject'] for o in true_facts(sheet, e, 'OWNS') if o['target'] == x] or [None]
            for b in owners:
                yield {'$e': e, '$a': a, '$b': b, '$x': x}


def infer(sheet):
    """Kết quả nhánh theo từng quy tắc: TRUE nếu có phép gán TRUE, rồi UNKNOWN, rồi FALSE. Không có phiếu: UNKNOWN."""
    out = {}
    for rid, key in (('branch_173_1', 'b173'), ('branch_174_1', 'b174')):
        if sheet is None:
            out[key] = 'U'
            continue
        rs = [ENGINE.evaluate(rid, sheet, b)['result'] for b in bindings(sheet)]
        out[key] = 'T' if T in rs else ('U' if U in rs or not rs else 'F')
    return out


def strict(sheet):
    """Hạ concept chỉ có từ gợi ý (không có thuật ngữ chính) xuống UNKNOWN."""
    if sheet is None:
        return None
    s = deepcopy(sheet)
    for f in s['facts']:
        c, ev = f['atom'].get('concept'), f['evidence']
        if c and ev['origin'] == 'stated' and ev['truth'] == T and not any(t in ev['span']['quote'].lower() for t in STRICT[c]):
            f['evidence'] = {'truth': U, 'origin': 'assessment', 'span': ev['span'], 'reason': 'Chỉ có từ gợi ý', 'ask': 'Cần làm rõ'}
    return s


def slots(sheet):
    if sheet is None:
        return {'events': 'none'}
    evs = [e['id'] for e in sheet['events']]
    out = {'events': 'single' if len(evs) == 1 else 'multi'}
    if len(evs) != 1:
        return out
    e = evs[0]
    for pred, c in (('HAS_ACTION', 'theft'), ('HAS_ACTION', 'take'), ('HAS_METHOD', 'deceit')):
        hit = [f for f in sheet['facts'] if f['event'] == e and f['atom']['predicate'] == pred and f['atom'].get('concept') == c]
        out[c] = SHORT[hit[0]['evidence']['truth']] if hit else 'U'
    vals = [f['atom'] for f in sheet['facts'] if f['event'] == e and f['atom']['predicate'] == 'HAS_VALUE']
    out['value'] = vals[0]['value'] if vals else None
    out['approx'] = bool(vals and vals[0]['approximate'])
    actors = {a['target'] for a in true_facts(sheet, e, 'HAS_ACTOR')}
    owners = {o['subject'] for o in true_facts(sheet, e, 'OWNS')}
    out['owner'] = 'T' if owners - actors else ('F' if owners else 'U')
    return out


def score():
    report = {}
    md = ['# Exp24 · Kết quả', '']
    for model in MODELS:
        p = HERE / f'sheets-{model}.json'
        if not p.exists():
            continue
        res = read(p)
        rows = []
        for c in cases():
            r = res[c['cid']]
            ok = not r.get('failed')
            sheet = r.get('sheet') if ok else None
            got = infer(sheet) if ok else {'b173': 'U', 'b174': 'U'}
            row = {'cid': c['cid'], 'set': c['set'], 'valid': ok, 'first_try': ok and len(r['attempts']) == 1,
                   'attempts': len(r['attempts']), 'no_event': r.get('no_event', False), 'got': got,
                   'strict': infer(strict(sheet)) if ok else got, 'slots': slots(sheet) if ok else {},
                   'gold': {k: c[k] for k in ('events', 'theft', 'take', 'deceit', 'value', 'approx', 'owner', 'b173', 'b174')},
                   'tokens': sum(a.get('usage', {}).get('total_tokens', 0) for a in r['attempts'])}
            if ok and sheet:
                row['errors'] = [a['error'] for a in r['attempts'] if 'error' in a]
            rows.append(row)
        summary = {}
        for part in ('synthetic', 'real'):
            rs = [r for r in rows if r['set'] == part]
            br = [(r['gold'][k], r['got'][k]) for r in rs for k in ('b173', 'b174') if r['gold'][k] != '?']
            brv = [(r['gold'][k], r['got'][k]) for r in rs for k in ('b173', 'b174') if r['gold'][k] != '?' and r['valid'] and not r['no_event']]
            over = sum(1 for g, p_ in br if g != p_ and (p_ == 'T' or (p_ == 'F' and g == 'U')))
            under = sum(1 for g, p_ in br if g != p_ and p_ == 'U')
            flip = sum(1 for g, p_ in br if {g, p_} == {'T', 'F'})
            sl = {}
            for k in ('theft', 'take', 'deceit', 'value', 'approx', 'owner'):
                pairs = [(r['gold'][k], r['slots'].get(k, 'MISSING')) for r in rs
                         if r['gold'][k] != '?' and r['gold']['events'] == 'single' and r['slots'].get('events') == 'single']
                sl[k] = [sum(g == p_ for g, p_ in pairs), len(pairs)]
            ev = [(r['gold']['events'], r['slots'].get('events')) for r in rs if r['gold']['events'] != '?']
            summary[part] = {
                'cases': len(rs), 'valid': sum(r['valid'] for r in rs), 'first_try': sum(r['first_try'] for r in rs),
                'branch_correct': [sum(g == p_ for g, p_ in br), len(br)], 'branch_correct_valid_sheets': [sum(g == p_ for g, p_ in brv), len(brv)], 'overclaim': over, 'underclaim': under, 'T_F_flip': flip,
                'strict_changed': sum(r['strict'][k] != r['got'][k] for r in rs for k in ('b173', 'b174')),
                'events_correct': [sum(g == p_ for g, p_ in ev), len(ev)], 'slots': sl,
                'tokens': sum(r['tokens'] for r in rs)}
        report[model] = {'summary': summary, 'rows': rows}
        md += [f'## {model}', '', '| Tập | Hợp lệ | Lượt đầu | Nhánh đúng (hỏng tính U) | Nhánh đúng trên phiếu hợp lệ | Khẳng định quá | Bỏ ngỏ | Đảo T/F | Số lần xảy ra | theft | take | deceit | value | approx | owner |',
               '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for part, s in summary.items():
            f_ = lambda x: f'{x[0]}/{x[1]}'
            md.append(f"| {part} | {s['valid']}/{s['cases']} | {s['first_try']}/{s['cases']} | {f_(s['branch_correct'])} | {f_(s['branch_correct_valid_sheets'])} | {s['overclaim']} | {s['underclaim']} | {s['T_F_flip']} | {f_(s['events_correct'])} | "
                      + ' | '.join(f_(s['slots'][k]) for k in ('theft', 'take', 'deceit', 'value', 'approx', 'owner')) + ' |')
        md += ['', '| Câu | Nhánh 173 (nhãn→máy) | Nhánh 174 (nhãn→máy) | Lượt | Ô sai |', '|---|---|---|---|---|']
        for r in rows:
            bad = [k for k in ('theft', 'take', 'deceit', 'value', 'approx', 'owner')
                   if r['gold'][k] != '?' and r['gold']['events'] == 'single' and r['slots'].get('events') == 'single' and r['gold'][k] != r['slots'].get(k)]
            mark = lambda k: f"{r['gold'][k]}→{r['got'][k]}" + ('' if r['gold'][k] in ('?', r['got'][k]) else ' ✗')
            wrong = ', '.join('%s: %s→%s' % (k, r['gold'][k], r['slots'].get(k)) for k in bad)
            fail = '' if r['valid'] else ' FAIL'
            md.append(f"| {r['cid']} | {mark('b173')} | {mark('b174')} | {r['attempts']}{fail} | {wrong} |")
        md.append('')
    save(HERE / 'report.json', report)
    (HERE / 'report.md').write_text('\n'.join(md), encoding='utf8')
    print('\n'.join(md))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'lock':
        save(HERE / 'lock.json', {'version': VERSION, 'date': time.strftime('%Y-%m-%d %H:%M'), 'files': locked_files(),
                                  'prompt_sha256': sha(prompt('{question}')), 'models': list(MODELS), 'primary': 'deepseek-v4-1-flash'})
        print('locked')
    elif cmd == 'extract':
        extract(sys.argv[2])
    elif cmd == 'score':
        score()
