"""exp16 · Pipeline dựng lớp 2 bằng LLM, bản cải tiến từ exp14. Code thực nghiệm.

Thay đổi so với exp14:
1. Gọi lại tới khi JSON hợp lệ (tối đa 3 lượt mỗi yêu cầu).
2. Trích thêm hành vi lõi ngắn bên cạnh tên tội đầy đủ.
3. Sinh cách nói đời thường ở bước riêng, theo concept, có ví dụ (ngoài lĩnh vực dev và test).
4. Gợi ý trùng giữa nhiều concept được gán cho concept gần nghĩa nhất (embedding), không loại.
5. Viết lại câu hỏi lúc truy vấn (prompt exp15 v2) là một phần của pipeline.

Mọi đường dẫn đầu ra nằm trong thư mục làm việc truyền vào, để exp17 chạy lại đúng bản đóng băng.
"""
from pathlib import Path
import json, re, sys, time, hashlib, unicodedata, os
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
PROJECT = EXP.parent

# ---------- tiện ích ----------
TONE = {'oá': 'óa', 'oà': 'òa', 'oả': 'ỏa', 'oã': 'õa', 'oạ': 'ọa',
        'oé': 'óe', 'oè': 'òe', 'oẻ': 'ỏe', 'oẽ': 'õe', 'oẹ': 'ọe',
        'uý': 'úy', 'uỳ': 'ùy', 'uỷ': 'ủy', 'uỹ': 'ũy', 'uỵ': 'ụy'}
TONE_RE = re.compile('(' + '|'.join(TONE) + r')(?![^\W\d_])')


def norm(s):
    s = ' '.join(unicodedata.normalize('NFC', str(s)).casefold().split())
    return TONE_RE.sub(lambda m: TONE[m[1]], s)


def words(s):
    return re.findall(r'[^\W_]+', norm(s))


def clean(s):
    return norm(s).strip(' ,.;:“”"()')


def parse_json(content):
    t = content.strip()
    blocks = re.findall(r'```(?:json)?\s*(.*?)```', t, re.S)
    if len(blocks) == 1:
        t = blocks[0]
    starts = [i for i in (t.find('{'), t.find('[')) if i >= 0]
    return json.loads(t[min(starts):] if starts else t)


class Work:
    def __init__(self, folder):
        self.dir = Path(folder)

    def load(self, p):
        return json.loads((self.dir / p).read_text())

    def save(self, p, obj):
        f = self.dir / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

    def call(self, path, prompt, max_tokens):
        """Gọi API có phí, lưu phản hồi. Không gọi lại nếu đã có tệp."""
        f = self.dir / path
        h = hashlib.sha256(prompt.encode()).hexdigest()
        if f.exists():
            old = json.loads(f.read_text())
            if old.get('prompt_sha256') == h:
                return old
            f.rename(f.with_name(f.name + '.stale-' + old.get('prompt_sha256', 'x')[:8]))
        import requests
        env = dict(l.split('=', 1) for l in (PROJECT / '.env').read_text().splitlines() if l.startswith('TROLLLLM_'))
        cl = lambda v: v.strip().strip('"').strip("'")
        start = time.monotonic()
        try:
            r = requests.post(cl(env['TROLLLLM_BASE_URL']) + '/chat/completions',
                              headers={'Authorization': 'Bearer ' + cl(env['TROLLLLM_API_KEY'])},
                              json=dict(model='gpt-6-luna', messages=[dict(role='user', content=prompt)],
                                        reasoning_effort='minimal', max_tokens=max_tokens),
                              timeout=240, allow_redirects=False)
            r.raise_for_status()
            d = r.json()
            ch = d['choices'][0]
            out = dict(model=d.get('model'), seconds=round(time.monotonic() - start, 1),
                       prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                       finish=ch['finish_reason'], usage=d.get('usage'), content=ch['message']['content'])
        except Exception as e:  # lỗi mạng hoặc HTTP: không lưu, chờ rồi để lượt sau gọi lại
            print('lỗi gọi API', path, type(e).__name__, str(e)[:120], flush=True)
            time.sleep(20)
            return dict(finish='error', error=type(e).__name__, content='', usage={})
        self.save(path, out)
        return out

    def ask(self, name, prompt, check, max_tokens, tries=3):
        """Gọi tới khi check(data) trả về dữ liệu hợp lệ, tối đa `tries` lượt."""
        note = '\n\nLưu ý: lần trước trả lời không dùng được. Chỉ trả JSON, không có chữ nào khác.'
        for k in range(tries):
            resp = self.call(f'raw/{name}.{k}.json', prompt + (note if k else ''), max_tokens)
            if resp['finish'] != 'stop' or not resp['content']:
                continue
            try:
                data = check(parse_json(resp['content']))
            except (ValueError, TypeError, AttributeError, KeyError):
                data = None
            if data is not None:
                return data, k
        return None, -1


# ---------- prompt ----------
TYPES = ('PERSON ORGANIZATION ACTION OBJECT STATE MENTAL_STATE CHARACTERISTIC LEGAL_CONCEPT '
         'METHOD PURPOSE CONSEQUENCE QUANTITY TIME LOCATION SANCTION CATEGORY').split()
RELS = 'MENTIONS REQUIRES HAS_SANCTION DEFINED_IN'.split()

EXTRACT = """Trích xuất khái niệm từ Bộ luật Hình sự Việt Nam để xây chỉ mục khái niệm dùng chung giữa các điều luật. Xử lý ngay dữ liệu.

Đầu vào là các dòng của MỘT điều luật, khoá là mã dòng (điều.khoản.điểm). Với mỗi dòng, liệt kê 0 đến 8 khái niệm pháp lý mà dòng đó nêu.

Quy tắc:
1. "span" là cụm NGUYÊN VĂN, liên tục, nằm trong đúng dòng đó. Ngắn, thường 1 đến 7 từ. Không lấy cả câu, không lấy cả mệnh đề.
2. Tách mệnh đề dài thành các khái niệm nhỏ dùng lại được. Ví dụ "đã bị kết án về tội này ..., chưa được xóa án tích mà còn vi phạm" có hai khái niệm "đã bị kết án" và "chưa được xóa án tích".
3. BẮT BUỘC với dòng tiêu đề tội danh và dòng mô tả hành vi phạm tội: ghi cả cụm đầy đủ VÀ hành vi lõi ngắn nhất còn mang nghĩa riêng của tội đó, mỗi cụm một mục. Ví dụ dòng "Tội tổ chức đánh bạc" cho hai mục "tổ chức đánh bạc" và "đánh bạc". Dòng "Tội vận chuyển trái phép chất ma túy" cho "vận chuyển trái phép chất ma túy" và "vận chuyển trái phép". Hành vi lõi phải là cụm nguyên văn có trong dòng.
4. Giữ nguyên phủ định và trạng thái: "chưa được xóa án tích" khác "đã được xóa án tích".
5. Lấy hành vi phạm tội, tội danh, thủ đoạn, đối tượng, hậu quả, dấu hiệu định khung, tình tiết, trạng thái, khái niệm pháp lý, loại hình phạt. Không lấy con số, mức tiền, thời hạn tù, số điều.
6. Không lấy từ quá chung như "người", "hành vi", "tài sản" khi đứng một mình, trừ khi dòng định nghĩa chính từ đó.
7. "type" thuộc: {types}.
8. "rel": REQUIRES nếu là điều kiện hay dấu hiệu bắt buộc; HAS_SANCTION nếu là loại hình phạt; DEFINED_IN nếu dòng định nghĩa khái niệm đó; còn lại MENTIONS.
9. Không suy diễn ngoài văn bản. Không giải thích.

Trả về DUY NHẤT một JSON object hợp lệ: khoá là mã dòng, giá trị là mảng các object {{"span": ..., "type": ..., "rel": ...}}. Có đủ mọi mã dòng, kể cả dòng không có khái niệm (mảng rỗng).

Danh mục khái niệm đã có (tham khảo, không giới hạn khái niệm mới):
{seed}

Các dòng:
{rows}"""

ALIASES = """Lập danh sách cách nói đời thường cho các khái niệm của Bộ luật Hình sự Việt Nam, để khớp câu hỏi người dân với điều luật. Xử lý ngay dữ liệu.

Mỗi mục gồm mã, tên khái niệm và một dòng luật nơi khái niệm xuất hiện. Với từng mục, liệt kê 0 đến 5 cách người dân thường nói khi kể sự việc hoặc hỏi luật về đúng khái niệm đó.

Ví dụ:
- "đánh bạc" → ["chơi bài ăn tiền", "cá độ bóng đá", "đánh lô đề"]
- "tàng trữ trái phép chất ma túy" → ["giữ ma túy trong người", "cất giấu ma túy"]

Quy tắc: mỗi cách nói 2 đến 8 từ, tiếng Việt thông dụng. Cùng nghĩa hoặc là trường hợp cụ thể thường gặp của khái niệm. Không lặp lại nguyên tên khái niệm. Không dùng cụm chung chung như "phạm tội", "vi phạm pháp luật". KHÔNG dùng tên hoặc cách gọi của một tội danh khác, kể cả tội gần giống (ví dụ không gọi "đánh bạc" là "tổ chức đánh bạc"). Không dùng cụm có nghĩa rộng hơn khái niệm. Để mảng rỗng nếu là thuật ngữ kỹ thuật không có cách nói đời thường hoặc nếu không chắc.

Trả về DUY NHẤT một JSON object hợp lệ: khoá là mã, giá trị là mảng chuỗi.

Các mục:
{items}"""

JUDGE = """Rà soát từ điển khái niệm Bộ luật Hình sự Việt Nam. Xử lý ngay dữ liệu. Mỗi cặp gồm hai cụm, kèm một dòng luật nơi cụm xuất hiện.

Với từng cặp, trả lời:
- SAME: cùng một khái niệm pháp lý, có thể dùng chung một mã (chỉ khác cách viết, chính tả, số ít/nhiều, cách bỏ dấu).
- DIFFERENT: khác nghĩa, khác phạm vi, khác vai trò, khác phủ định, hoặc một bên rộng hơn bên kia.
- UNSURE: không đủ căn cứ.
Gộp sai nguy hiểm hơn bỏ sót. Khi phân vân chọn DIFFERENT hoặc UNSURE.

Trả về DUY NHẤT một JSON object, khoá là số thứ tự cặp, giá trị là "SAME", "DIFFERENT" hoặc "UNSURE".

Các cặp:
{pairs}"""

RELATE = """Dưới đây là danh sách khái niệm đã trích từ một số điều Bộ luật Hình sự Việt Nam. Xử lý ngay dữ liệu. Mỗi mục có mã, tên, loại và các điều xuất hiện.

Đề xuất tối đa 40 liên kết có hướng "source → target" dùng cho TÌM KIẾM: khi câu hỏi nhắc tới source thì nên xem thêm các điều chứa target. Chỉ đề xuất khi quan hệ rõ ràng theo luật, ví dụ một thủ đoạn đặc trưng của một hành vi phạm tội, hoặc một dạng cụ thể của một khái niệm rộng hơn. Không nối hai khái niệm chỉ vì cùng chủ đề chung. Chỉ dùng mã có trong danh sách.

Trả về DUY NHẤT một JSON array các object {{"source": mã, "target": mã}}.

Danh sách:
{concepts}"""

REWRITE = """Viết lại câu hỏi để tra cứu Bộ luật Hình sự Việt Nam (BLHS). Mỗi câu hỏi dưới đây do người dân viết. Xử lý ngay dữ liệu.

Với từng câu, viết lại thành danh sách cụm từ tìm kiếm bằng THUẬT NGỮ PHÁP LÝ như trong BLHS: tội danh, hành vi phạm tội, thủ đoạn, tình tiết, khái niệm pháp lý có thể liên quan. Ví dụ: "trộm cắp tài sản", "chưa được xóa án tích", "tình tiết giảm nhẹ", "đồng phạm".

Quy tắc: tối đa 12 cụm mỗi câu. KHÔNG ghi số điều, khoản, điểm. Không trả lời câu hỏi. Không giải thích.

Trả về DUY NHẤT một JSON object: khoá là mã câu, giá trị là mảng cụm từ.

Các câu hỏi:
{items}"""

# ---------- tham số chốt trước ----------
COSINE = 0.85
MAX_WORDS = 10
POLARITY = {'không', 'chưa', 'đã', 'được', 'bị'}
GENERIC = 0.05
JUDGE_BATCH, ALIAS_BATCH, REWRITE_BATCH = 30, 40, 8
NUM = re.compile(r'\b(điều|khoản|điểm)\s+\d+\w*', re.I)


def encode(texts):
    sys.path.insert(0, str(EXP / 'exp04'))
    os.environ['HF_HUB_OFFLINE'] = '1'
    import numpy as np
    from lookup import encode as enc
    return np.concatenate([enc(texts[i:i + 16]) for i in range(0, len(texts), 16)])


def blhs_texts():
    l1 = json.loads((EXP / 'exp12/layer1.json').read_text())['units']
    return [' ' + ' '.join(words(v['text'])) + ' ' for v in l1.values() if not v['retired']]


# ---------- bước 1: trích ----------
def extract(w, units, seed):
    rows, issues, status = [], [], {}
    for a in dict.fromkeys(u.split('.')[0] for u in units):
        lines = {k: v['text'] for k, v in units.items() if k.split('.')[0] == a}
        prompt = EXTRACT.format(types=', '.join(TYPES), seed=json.dumps(seed, ensure_ascii=False),
                                rows=json.dumps(lines, ensure_ascii=False, indent=0))
        check = lambda d: d if isinstance(d, dict) and set(d) <= set(lines) else None
        data, k = w.ask(f'extract/{a}', prompt, check, 6000)
        status[a] = k
        for u, items in (data or {}).items():
            for it in items if isinstance(items, list) else []:
                span = it.get('span') if isinstance(it, dict) else None
                if not isinstance(span, str) or not clean(span):
                    issues.append(['format', u, it]); continue
                key = clean(span)
                if key not in norm(units[u]['text']):
                    issues.append(['not_in_source', u, span]); continue
                if len(key.split()) > MAX_WORDS:
                    issues.append(['clause', u, span]); continue
                rows.append(dict(unit=u, key=key, span=span.strip(),
                                 type=it.get('type') if it.get('type') in TYPES else 'UNKNOWN',
                                 rel=it.get('rel') if it.get('rel') in RELS else 'MENTIONS',
                                 lines=units[u]['lines']))
    return rows, issues, status


# ---------- bước 2: gộp ----------
def merge(w, rows, units):
    keys = sorted({r['key'] for r in rows})
    ctx = {}
    for r in rows:
        ctx.setdefault(r['key'], units[r['unit']]['text'])
    v = encode(keys)
    sim = v @ v.T
    pairs, blocked = [], []
    pol = lambda k: frozenset(set(k.split()) & POLARITY)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if sim[i, j] >= COSINE:
                row = [keys[i], keys[j], round(float(sim[i, j]), 4)]
                (pairs if pol(keys[i]) == pol(keys[j]) else blocked).append(row)
    decisions = []
    for n in range(0, len(pairs), JUDGE_BATCH):
        chunk = pairs[n:n + JUDGE_BATCH]
        data = {str(i): [a, b, ctx[a][:220], ctx[b][:220]] for i, (a, b, _) in enumerate(chunk, 1)}
        res, _ = w.ask(f'judge/{n // JUDGE_BATCH}', JUDGE.format(pairs=json.dumps(data, ensure_ascii=False, indent=0)),
                       lambda d: d if isinstance(d, dict) else None, 2000)
        for i, (a, b, s) in enumerate(chunk, 1):
            d = (res or {}).get(str(i))
            decisions.append(dict(a=a, b=b, cosine=s, decision=d if d in ('SAME', 'DIFFERENT', 'UNSURE') else 'MISSING'))
    return decisions, blocked


def concepts(rows, decisions, seed):
    seed_ids = {norm(n): cid for cid, (n, t) in seed.items()}
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            x = parent[x]
        return x
    for p in decisions:
        if p['decision'] == 'SAME':
            a, b = find(p['a']), find(p['b'])
            if a != b:
                parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for r in rows:
        groups[find(r['key'])].append(r)
    out = {}
    for rk, items in groups.items():
        keys = sorted({r['key'] for r in items})
        sid = next((seed_ids[k] for k in keys if k in seed_ids), None)
        cid = sid or 'X' + hashlib.sha256(rk.encode()).hexdigest()[:8]
        out[cid] = dict(name=Counter(r['span'] for r in items).most_common(1)[0][0],
                        types=dict(Counter(r['type'] for r in items)), seed=bool(sid), terms=keys,
                        mentions=[dict(unit=r['unit'], match=r['span'], rel=r['rel'], lines=r['lines']) for r in items])
    return out


# ---------- bước 3: cách nói đời thường ----------
def aliases(w, cs, units):
    ids = sorted(cs)
    out, status = {}, {}
    for n in range(0, len(ids), ALIAS_BATCH):
        chunk = ids[n:n + ALIAS_BATCH]
        items = {cid: [cs[cid]['name'], units[cs[cid]['mentions'][0]['unit']]['text'][:200]] for cid in chunk}
        res, k = w.ask(f'alias/{n // ALIAS_BATCH}', ALIASES.format(items=json.dumps(items, ensure_ascii=False, indent=0)),
                       lambda d: d if isinstance(d, dict) else None, 5000)
        status[n // ALIAS_BATCH] = k
        for cid in chunk:
            vals = (res or {}).get(cid, [])
            out[cid] = sorted({clean(x) for x in vals if isinstance(x, str) and clean(x)}) if isinstance(vals, list) else []
    return out, status


# ---------- bước 4: liên kết ----------
def relate(w, cs):
    items = [dict(id=cid, name=c['name'], type=max(c['types'], key=c['types'].get),
                  articles=sorted({m['unit'].split('.')[0] for m in c['mentions']}, key=lambda x: int(re.match(r'\d+', x)[0])))
             for cid, c in cs.items()]
    res, _ = w.ask('relate', RELATE.format(concepts=json.dumps(items, ensure_ascii=False, indent=0)),
                   lambda d: d if isinstance(d, list) else None, 4000)
    return sorted({(d['source'], d['target']) for d in res or []
                   if isinstance(d, dict) and isinstance(d.get('source'), str) and isinstance(d.get('target'), str)})


# ---------- bước 5: xuất lớp 2 ----------
def layer2(cs, als, links):
    texts = blhs_texts()
    limit = GENERIC * len(texts)
    freq = lambda p: sum(' ' + ' '.join(words(p)) + ' ' in t for t in texts)
    term_owner = defaultdict(set)
    for cid, c in cs.items():
        for t in c['terms']:
            term_owner[t].add(cid)
    claims = defaultdict(set)
    for cid, vals in als.items():
        for a in vals:
            if len(a) >= 3 and a not in cs[cid]['terms']:
                claims[a].add(cid)
    dropped, owner = [], {}
    contested = [a for a, o in claims.items() if len(o) > 1]
    if contested:  # gán gợi ý trùng cho concept gần nghĩa nhất
        names = {cid: cs[cid]['name'] for o in claims.values() for cid in o}
        nid = sorted(names)
        va, vn = encode(contested), encode([names[c] for c in nid])
        idx = {c: i for i, c in enumerate(nid)}
        for i, a in enumerate(contested):
            best = max(claims[a], key=lambda c: float(va[i] @ vn[idx[c]]))
            owner[a] = best
            dropped += [['alias_reassigned', c, a] for c in claims[a] if c != best]
    nodes = {}
    for cid, c in cs.items():
        terms = [t for t in c['terms'] if freq(t) <= limit]
        dropped += [['generic_term', cid, t] for t in c['terms'] if t not in terms]
        hs = []
        for a, o in claims.items():
            if cid not in o or owner.get(a, cid) != cid:
                continue
            if term_owner[a] - {cid}:
                dropped.append(['alias_is_other_term', cid, a]); continue
            wa = ' ' + ' '.join(words(a)) + ' '
            if any(wa in ' ' + ' '.join(words(t)) + ' ' for t, o in term_owner.items() if o - {cid}):
                dropped.append(['alias_inside_other_term', cid, a]); continue
            if freq(a) > limit:
                dropped.append(['generic_alias', cid, a]); continue
            hs.append(a)
        mentions = {}
        for m in c['mentions']:
            mentions.setdefault(m['unit'], dict(unit=m['unit'], match=m['match'], lines=m['lines']))
        if terms or hs:
            nodes[cid] = dict(terms=terms, hints=sorted(hs), mentions=list(mentions.values()))
    ls = [dict(source=a, target=b, relation='related_for_retrieval', status='cần xác nhận')
          for a, b in links if a in nodes and b in nodes and a != b]
    return dict(nodes=nodes, links=ls), dropped


def build(folder, units, seed):
    """Chạy toàn bộ bước dựng lớp 2 cho `units`, ghi kết quả vào `folder`."""
    w = Work(folder)
    rows, issues, status = extract(w, units, seed)
    decisions, blocked = merge(w, rows, units)
    cs = concepts(rows, decisions, seed)
    als, astatus = aliases(w, cs, units)
    links = relate(w, cs)
    g, dropped = layer2(cs, als, links)
    w.save('concepts.json', cs)
    w.save('layer2.json', g)
    arts = lambda c: {m['unit'].split('.')[0] for m in c['mentions']}
    report = dict(
        articles=len(status), extract_attempt=status, extract_failed=[a for a, k in status.items() if k < 0],
        mentions=len(rows), keys=len({r['key'] for r in rows}), issues=dict(Counter(i[0] for i in issues)),
        concepts=len(cs), nodes=len(g['nodes']), concepts_2plus_articles=sum(len(arts(c)) >= 2 for c in cs.values()),
        seed_linked=sum(c['seed'] for c in cs.values()), type_conflicts=sum(len(c['types']) > 1 for c in cs.values()),
        pairs=dict(Counter(p['decision'] for p in decisions)), blocked=len(blocked),
        alias_attempt=astatus, hints=sum(len(n['hints']) for n in g['nodes'].values()),
        links=len(g['links']), dropped=dict(Counter(d[0] for d in dropped)))
    report['review_items'] = (report['concepts'] + report['pairs'].get('SAME', 0) + report['pairs'].get('UNSURE', 0)
                              + report['type_conflicts'] + report['hints'] + report['links'])
    w.save('build-report.json', dict(report, issues_detail=issues, decisions=decisions, blocked=blocked, dropped_detail=dropped))
    return g, report


def rewrite(folder, questions):
    """questions: {mã: văn bản}. Trả {mã: [cụm]}."""
    w = Work(folder)
    out, status = {}, {}
    items = list(questions.items())
    for n in range(0, len(items), REWRITE_BATCH):
        data = dict(items[n:n + REWRITE_BATCH])
        res, k = w.ask(f'rewrite/{n // REWRITE_BATCH}', REWRITE.format(items=json.dumps(data, ensure_ascii=False, indent=0)),
                       lambda d: d if isinstance(d, dict) else None, 3000)
        status[n // REWRITE_BATCH] = k
        for i in data:
            v = (res or {}).get(i, [])
            v = [NUM.sub('', str(x)).strip() for x in v] if isinstance(v, list) else []
            out[i] = [x for x in v if x]
    return out, status


def usage(folder):
    tot = Counter()
    calls = 0
    for p in (Path(folder) / 'raw').rglob('*.json'):
        calls += 1
        tot.update({k: v for k, v in (json.loads(p.read_text()).get('usage') or {}).items() if isinstance(v, int)})
    return dict(calls=calls, usage=dict(tot))
