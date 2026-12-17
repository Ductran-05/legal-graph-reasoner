"""Exp23C · Kiểm thử bộ máy ngoài 5 ca kỳ vọng. Không gọi API.

Toán tử được đối chiếu với một định nghĩa độc lập: thử mọi cách lấp UNKNOWN bằng TRUE/FALSE;
nếu mọi cách cho cùng kết quả thì đó là kết quả, ngược lại là UNKNOWN. Với các lá khác nhau,
định nghĩa này trùng logic ba giá trị Kleene, nên bảng chân trị không phụ thuộc cách cài đặt.
"""
import itertools
import json
from copy import deepcopy
from schemas import read, save
from engine import Engine, EngineError, T, F, U

bundle = read('rules.json')
base = read('cases/lower.json')
bind = read('bindings.json')
passed = []


def check(label, cond):
    if not cond:
        raise AssertionError(label)
    passed.append(label)


def raises(label, fn):
    try:
        fn()
    except EngineError:
        passed.append(label)
    else:
        raise AssertionError(label)


# ---- ca và quy tắc tổng hợp ----
LEAVES = [('HAS_ACTION', 'theft'), ('HAS_ACTION', 'take'), ('HAS_METHOD', 'deceit')]


def leaf(i):
    p, c = LEAVES[i]
    return {'op': 'ATOM', 'atom': {'subject': '$e', 'predicate': p, 'concept': c}}


def case_with(truths, value=2000000, **amount):
    c = deepcopy(base)
    c['facts'] = [f for f in c['facts'] if f['atom']['predicate'] not in ('HAS_ACTION', 'HAS_METHOD')]
    for i, t in enumerate(truths):
        if t is None:
            continue
        p, con = LEAVES[i]
        ev = {'truth': t, 'origin': 'stated', 'span': {'start': 0, 'end': 1, 'quote': 'A'}} if t != U else \
             {'truth': U, 'origin': 'missing', 'ask': 'Hỏi ' + con}
        c['facts'].append({'id': 'f' + str(i), 'event': 'e', 'atom': {'subject': 'e', 'predicate': p, 'concept': con}, 'evidence': ev})
    for f in c['facts']:
        if f['atom']['predicate'] == 'HAS_VALUE':
            f['atom']['value'] = value
            f['atom'].update(amount)
    return c


def bundle_with(when, unless=(), extra=()):
    b = deepcopy(bundle)
    r = b['rules'][0]
    r['when'], r['unless'] = when, list(unless)
    b['rules'] += list(extra)
    return b


def run(when, truths, unless=(), extra=(), **kw):
    return Engine(bundle_with(when, unless, extra)).evaluate('branch_173_1', case_with(truths, **kw), bind)


def oracle(op, vals):
    known = {T: [True], F: [False], U: [True, False]}
    fn = {'AND': all, 'OR': any, 'NOT': lambda v: not v[0],
          'EXACTLY_ONE': lambda v: sum(v) == 1}[op]
    outs = {fn(list(w)) for w in itertools.product(*(known[v] for v in vals))}
    return (T if outs.pop() else F) if len(outs) == 1 else U


# 1. Bảng chân trị đầy đủ so với định nghĩa độc lập
for op, n in [('AND', 2), ('AND', 3), ('OR', 2), ('OR', 3), ('EXACTLY_ONE', 2), ('EXACTLY_ONE', 3), ('NOT', 1)]:
    for vals in itertools.product([T, F, U], repeat=n):
        when = {'op': 'NOT', 'arg': leaf(0)} if op == 'NOT' else {'op': op, 'args': [leaf(i) for i in range(n)]}
        check(f'{op}{vals}', run(when, vals)['result'] == oracle(op, vals))

# 2. Không có dữ kiện là UNKNOWN (thế giới mở), không phải FALSE
r = run(leaf(1), [T, None, None])
check('Thiếu dữ kiện cho UNKNOWN', r['result'] == U and r['missing'][0]['gap'] == 'Không có dữ kiện')
check('Không suy theft ra take', r['result'] == U)

# 3. Biên khoảng giá trị [2.000.000; 50.000.000)
RANGE = bundle['rules'][0]['when']['args'][5]
for v, want in [(1999999, F), (2000000, T), (49999999, T), (50000000, F), (0, F)]:
    check(f'Cận {v}', run(RANGE, [], value=v)['result'] == want)
check('Số gần đúng cho UNKNOWN', run(RANGE, [], value=3000000, approximate=True)['result'] == U)
check('Khác đơn vị cho UNKNOWN', run(RANGE, [], value=3000000, unit='USD')['result'] == U)
check('Giá trị null cho UNKNOWN', run(RANGE, [], value=None)['result'] == U)

# 4. Chỉ dùng dữ kiện cùng lần xảy ra
c = case_with([T])
c['facts'][-1]['event'] = 'e2'
check('Bỏ qua dữ kiện của lần xảy ra khác', Engine(bundle_with(leaf(0))).evaluate('branch_173_1', c, bind)['result'] == U)

# 5. Ngoại lệ unless: kết quả = when AND NOT(OR(unless))
for w, u, want in [(T, F, T), (T, T, F), (T, U, U), (F, U, F), (U, F, U), (U, T, F)]:
    check(f'unless when={w} ngoại lệ={u}', run(leaf(0), [w, u], unless=[leaf(1)])['result'] == want)
check('unless nhiều ngoại lệ: một TRUE là đủ chặn', run(leaf(0), [T, F, T], unless=[leaf(1), leaf(2)])['result'] == F)

# 6. CALL, gọi vòng, quy tắc không tồn tại
callee = deepcopy(bundle['rules'][1])
callee['id'], callee['when'], callee['unless'] = 'helper', leaf(2), []
check('CALL lấy kết quả quy tắc được gọi', run({'op': 'CALL', 'rule': 'helper'}, [None, None, F], extra=[callee])['result'] == F)
check('CALL lồng trong NOT', run({'op': 'NOT', 'arg': {'op': 'CALL', 'rule': 'helper'}}, [None, None, F], extra=[callee])['result'] == T)
raises('Gọi vòng trực tiếp', lambda: run({'op': 'CALL', 'rule': 'branch_173_1'}, []))
loop = deepcopy(callee)
loop['when'] = {'op': 'CALL', 'rule': 'branch_173_1'}
raises('Gọi vòng gián tiếp', lambda: run({'op': 'CALL', 'rule': 'helper'}, [], extra=[loop]))
raises('Gọi vòng qua ngoại lệ', lambda: run(leaf(0), [T], unless=[{'op': 'CALL', 'rule': 'helper'}], extra=[loop]))
raises('Quy tắc không tồn tại', lambda: run({'op': 'CALL', 'rule': 'absent'}, []))

# 7. Mâu thuẫn dữ kiện thì dừng, không chọn bừa
c = case_with([T])
dup = deepcopy(c['facts'][-1])
dup['id'], dup['evidence']['truth'] = 'dup', F
c['facts'].append(dup)
raises('Mâu thuẫn TRUE/FALSE', lambda: Engine(bundle_with(leaf(0))).evaluate('branch_173_1', c, bind))

# 8. Danh sách còn thiếu chỉ gồm lá quyết định kết quả
r = run({'op': 'AND', 'args': [leaf(0), leaf(1)]}, [F, U])
check('AND đã FALSE thì không hỏi thêm', r['result'] == F and r['missing'] == [])
r = run({'op': 'OR', 'args': [leaf(0), leaf(1), leaf(2)]}, [U, F, U])
check('OR chỉ hỏi các lá UNKNOWN', [m['fact'] for m in r['missing']] == ['f0', 'f2'])

# 9. Đảo vai trò người thực hiện và chủ tài sản: không khớp, không tự sửa
r = Engine(bundle).evaluate('branch_173_1', base, dict(bind, **{'$a': 'b', '$b': 'a'}))
check('Đảo vai trò không cho TRUE', r['result'] != T)
raises('Phép gán thiếu biến', lambda: Engine(bundle).evaluate('branch_173_1', base, {'$e': 'e'}))

# 10. Tất định và không đọc lời văn
e = Engine(bundle)
a = json.dumps(e.evaluate('branch_173_1', base, bind), ensure_ascii=False, sort_keys=True)
check('Hai lần chạy giống hệt', a == json.dumps(e.evaluate('branch_173_1', base, bind), ensure_ascii=False, sort_keys=True))
c = deepcopy(base)
c['question'] = 'Câu hỏi bị thay hoàn toàn, không trộm cắp gì cả.'
check('Không suy từ lời câu hỏi', e.evaluate('branch_173_1', c, bind)['result'] == T)
b = deepcopy(bundle)
b['rules'][0]['source']['quote'] = 'Lời văn bị thay.'
check('Không suy từ lời văn luật', Engine(b).evaluate('branch_173_1', base, bind)['result'] == T)

# 11. Biến chưa gán (exp24): không rõ chủ tài sản hay vật thì UNKNOWN, không TRUE
e = Engine(bundle)
r = e.evaluate('branch_173_1', base, dict(bind, **{'$b': None}))
check('Chưa rõ chủ tài sản cho UNKNOWN', r['result'] == U)
check('DISTINCT với biến chưa gán cho UNKNOWN', r['trace']['when']['args'][3]['result'] == U)
check('Thiếu chủ thì hỏi lại', any('OWNS' in m['pattern'] for m in r['missing']))
r = e.evaluate('branch_173_1', base, dict(bind, **{'$x': None}))
check('Chưa rõ vật cho UNKNOWN', r['result'] == U)
c = deepcopy(base)
c['facts'] = [f for f in c['facts'] if f['id'] != 'action']
c['facts'][-1]['atom']['value'] = 1
check('Biến chưa gán vẫn để FALSE thắng trong AND', e.evaluate('branch_173_1', c, dict(bind, **{'$b': None}))['result'] == F)

save('engine-checks.json', {'total': len(passed), 'passed': passed})
print('OK', len(passed))
