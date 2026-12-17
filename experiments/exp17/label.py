"""exp17 · Gán nhãn điều chuẩn bằng quy tắc cố định. Không in nội dung câu hỏi."""


def label(ns):
    globals().update(ns)
    """Quy tắc chốt trước:
    - Bỏ 56 câu đã dùng ở exp12–16.
    - Đáp án nhắc ít nhất một điều 123–156 và không nhắc điều 168–175.
    - Đáp án có "bộ luật hình sự" và không nhắc văn bản khác trong danh sách OTHER.
    - Điều chuẩn = mọi số điều nhắc trong đáp án mà là điều BLHS còn hiệu lực trong bộ truy xuất.
    """
    assert not (root / 'labels-lock.json').exists(), 'Đã khoá nhãn.'
    q = questions()
    used = set(json.loads((EXP / 'exp12/cases.json').read_text()))
    valid = set(retrieve.articles)
    cases = {}
    for k, (title, body, answer) in q.items():
        if k in used or not body or body == 'none':
            continue
        nums = sorted(set(n for m in mentions.finditer(answer) for n in re.findall(r'\d+[a-z]?', m[0])))
        ints = [int(re.match(r'\d+', n)[0]) for n in nums]
        if not any(i in CLUSTER for i in ints) or any(168 <= i <= 175 for i in ints):
            continue
        if 'bộ luật hình sự' not in answer or OTHER.search(answer):
            continue
        gold = [n for n in nums if n in valid]
        if gold:
            cases[k] = dict(group='blind', gold=gold)
    save('cases.json', cases)
    save('labels-lock.json', {p: digest(p) for p in ['label.py', 'cases.json']})
    print('câu', len(cases), 'lượt điều', sum(len(v['gold']) for v in cases.values()),
          'trung bình điều/câu', round(mean(len(v['gold']) for v in cases.values()), 2),
          'có điều ngoài phạm vi lớp 2', sum(any(not (g.isdigit() and int(g) in CLUSTER) and g not in GENERAL for g in v['gold']) for v in cases.values()))
