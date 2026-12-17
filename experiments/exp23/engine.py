"""Exp23C · Bộ máy suy luận thử nghiệm. Không gọi LLM, không đọc lời văn luật hay câu hỏi.

Đầu vào: phiếu sự kiện, gói quy tắc, phép gán biến (đã qua validate.py).
Đầu ra: TRUE / FALSE / UNKNOWN cho một nhánh, cây truy vết và danh sách dữ kiện còn thiếu.

Quy ước (cần xác nhận khi mở rộng):
- Thế giới mở: không có dữ kiện thì UNKNOWN, không coi là FALSE.
- Không suy diễn giữa các concept (theft không kéo theo take). Concept chỉ khớp đúng ID.
- Chỉ dùng dữ kiện thuộc đúng lần xảy ra được gán cho $e.
- DISTINCT: hai ID khác nhau trong cùng một phiếu là hai thực thể khác nhau
  (việc đồng tham chiếu đã được giải quyết khi lập phiếu). Ghi rõ giả định này trong truy vết.
- Số tiền gần đúng (approximate) không đủ để so cận: UNKNOWN.
- Biến chưa gán (None, ví dụ không rõ chủ tài sản) cho UNKNOWN ở ATOM, DISTINCT và RANGE. (exp24)
"""
T, F, U = 'TRUE', 'FALSE', 'UNKNOWN'


class EngineError(Exception):
    """Dữ liệu không thể đánh giá: mâu thuẫn, gọi vòng, quy tắc không tồn tại."""


def k_not(v):
    return {T: F, F: T, U: U}[v]


def k_and(vs):
    return F if F in vs else (U if U in vs else T)


def k_or(vs):
    return T if T in vs else (U if U in vs else F)


def k_exactly_one(vs):
    n = vs.count(T)
    if n > 1:
        return F
    if U in vs:
        return U
    return T if n == 1 else F


class Engine:
    def __init__(self, bundle):
        self.rules = {r['id']: r for r in bundle['rules']}

    # ---------- dữ kiện ----------
    def _facts(self, case, event):
        return [f for f in case['facts'] if f['event'] == event]

    def _find(self, case, event, subject, predicate, key, value):
        hits = [f for f in self._facts(case, event)
                if f['atom']['subject'] == subject and f['atom']['predicate'] == predicate
                and f['atom'].get(key) == value]
        truths = {f['evidence']['truth'] for f in hits}
        if len(truths) > 1:
            raise EngineError('Mâu thuẫn dữ kiện: ' + ', '.join(f['id'] for f in hits))
        return hits

    @staticmethod
    def _cite(f):
        ev = f['evidence']
        out = {'fact': f['id'], 'truth': ev['truth'], 'origin': ev['origin']}
        if 'span' in ev:
            out['quote'] = ev['span']['quote']
            out['span'] = [ev['span']['start'], ev['span']['end']]
        for k in ('reason', 'ask'):
            if k in ev:
                out[k] = ev[k]
        return out

    # ---------- đánh giá ----------
    def evaluate(self, rule_id, case, binding):
        """Trả về dict: result, trace, missing."""
        trace = self._rule(rule_id, case, binding, ())
        return {'rule': rule_id, 'case': case['case_id'], 'result': trace['result'],
                'trace': trace, 'missing': missing(trace)}

    def _rule(self, rule_id, case, binding, stack):
        if rule_id not in self.rules:
            raise EngineError('Quy tắc không tồn tại: ' + rule_id)
        if rule_id in stack:
            raise EngineError('Gọi vòng: ' + ' → '.join(stack + (rule_id,)))
        rule = self.rules[rule_id]
        if set(binding) != set(rule['variables']):
            raise EngineError('Phép gán không khớp chữ ký của ' + rule_id)
        stack = stack + (rule_id,)
        when = self._expr(rule['when'], case, binding, stack)
        node = {'op': 'RULE', 'rule': rule_id, 'source': {k: rule['source'][k] for k in ('document', 'unit', 'line', 'quote')},
                'status': rule['status'], 'effect': rule['effect']['kind'], 'when': when}
        if rule['unless']:
            exc = [self._expr(x, case, binding, stack) for x in rule['unless']]
            blocked = k_or([x['result'] for x in exc])
            node['unless'] = exc
            node['result'] = k_and([when['result'], k_not(blocked)])
        else:
            node['result'] = when['result']
        return node

    def _expr(self, x, case, binding, stack):
        op = x['op']
        if op in ('AND', 'OR', 'EXACTLY_ONE'):
            kids = [self._expr(a, case, binding, stack) for a in x['args']]
            fn = {'AND': k_and, 'OR': k_or, 'EXACTLY_ONE': k_exactly_one}[op]
            return {'op': op, 'result': fn([k['result'] for k in kids]), 'args': kids}
        if op == 'NOT':
            kid = self._expr(x['arg'], case, binding, stack)
            return {'op': op, 'result': k_not(kid['result']), 'arg': kid}
        if op == 'CALL':
            called = self._rule(x['rule'], case, binding, stack)
            return {'op': op, 'result': called['result'], 'call': called}
        if op == 'ATOM':
            return self._atom(x['atom'], case, binding)
        if op == 'RANGE':
            return self._range(x['bounds'], case, binding)
        if op == 'DISTINCT':
            l, r = binding[x['left']], binding[x['right']]
            res = U if l is None or r is None else (T if l != r else F)
            return {'op': op, 'result': res, 'left': l, 'right': r,
                    'assumption': 'ID khác nhau trong cùng phiếu là thực thể khác nhau'}
        raise EngineError('Toán tử lạ: ' + op)

    def _atom(self, a, case, binding):
        subj = binding[a['subject']]
        key = 'target' if 'target' in a else 'concept'
        val = binding[a['target']] if key == 'target' else a['concept']
        hits = [] if subj is None or val is None else self._find(case, binding['$e'], subj, a['predicate'], key, val)
        node = {'op': 'ATOM', 'pattern': f"{a['predicate']}({subj or '?'}, {val or '?'})"}
        if subj is None or val is None:
            node.update(result=U, evidence=[], gap='Chưa gán biến', ask='Cần làm rõ ' + node['pattern'])
        elif not hits:
            node.update(result=U, evidence=[], gap='Không có dữ kiện', ask=f"Cần làm rõ {a['predicate']}({subj}, {val})")
        else:
            node.update(result=hits[0]['evidence']['truth'], evidence=[self._cite(f) for f in hits])
        return node

    def _range(self, b, case, binding):
        subj = binding[b['subject']]
        lo = ('[' if b['lower_closed'] else '(') + f"{b['lower']:,}"
        hi = f"{b['upper']:,}" + (']' if b['upper_closed'] else ')')
        node = {'op': 'RANGE', 'pattern': f"{b['measure']}({subj or '?'}) ∈ {lo}; {hi} {b['unit']}".replace(',', '.')}
        if subj is None:
            node.update(result=U, evidence=[], gap='Chưa gán biến', ask='Cần làm rõ vật và giá trị')
            return node
        hits = [f for f in self._facts(case, binding['$e'])
                if f['atom']['subject'] == subj and f['atom']['predicate'] == 'HAS_VALUE'
                and f['atom']['measure'] == b['measure']]
        if len(hits) > 1:
            raise EngineError('Nhiều giá trị cho ' + subj)
        if not hits:
            node.update(result=U, evidence=[], gap='Không có dữ kiện giá trị', ask=f'Giá trị của {subj} là bao nhiêu?')
            return node
        f = hits[0]
        a = f['atom']
        node['evidence'] = [self._cite(f)]
        node['value'] = a['value']
        if a['unit'] != b['unit']:
            node.update(result=U, gap='Khác đơn vị')
        elif f['evidence']['truth'] != T or a['value'] is None:
            node.update(result=U, gap='Chưa rõ giá trị')
        elif a.get('approximate'):
            node.update(result=U, gap='Giá trị gần đúng, chưa đủ để so cận')
        else:
            v = a['value']
            ok_lo = v >= b['lower'] if b['lower_closed'] else v > b['lower']
            ok_hi = v <= b['upper'] if b['upper_closed'] else v < b['upper']
            node['result'] = T if ok_lo and ok_hi else F
        return node


def missing(node):
    """Lá UNKNOWN thật sự quyết định kết quả: chỉ đi vào nhánh có kết quả UNKNOWN."""
    if node['result'] != U:
        return []
    op = node['op']
    if op == 'DISTINCT':
        return [{'pattern': f"DISTINCT({node['left'] or '?'}, {node['right'] or '?'})", 'gap': 'Chưa gán biến',
                 'fact': None, 'ask': 'Cần làm rõ ai là chủ sở hữu và có khác người thực hiện không'}]
    if op in ('ATOM', 'RANGE'):
        ev = node.get('evidence') or [{}]
        ask = ev[0].get('ask') or node.get('ask') or ('Cần làm rõ ' + node['pattern'])
        return [{'pattern': node['pattern'], 'gap': node.get('gap', ev[0].get('reason', 'Chưa xác định')),
                 'fact': ev[0].get('fact'), 'ask': ask}]
    if op == 'RULE':
        kids = [node['when']] + node.get('unless', [])
    elif op == 'CALL':
        kids = [node['call']]
    elif op == 'NOT':
        kids = [node['arg']]
    else:
        kids = node['args']
    out = []
    for k in kids:
        for m in missing(k):
            if m not in out:
                out.append(m)
    return out


def render(node, depth=0):
    """Cây truy vết dạng chữ cho người đọc."""
    pad = '  ' * depth
    op = node['op']
    if op == 'RULE':
        s = node['source']
        lines = [f"{pad}{node['rule']} = {node['result']}  [{s['document']} {s['unit']}, dòng {s['line']}; {node['status']}]"]
        lines += render(node['when'], depth + 1)
        for x in node.get('unless', []):
            lines.append(f'{pad}  trừ khi:')
            lines += render(x, depth + 2)
        return lines
    if op in ('AND', 'OR', 'EXACTLY_ONE'):
        return [f'{pad}{op} = {node["result"]}'] + [l for c in node['args'] for l in render(c, depth + 1)]
    if op == 'NOT':
        return [f'{pad}NOT = {node["result"]}'] + render(node['arg'], depth + 1)
    if op == 'CALL':
        return [f'{pad}CALL = {node["result"]}'] + render(node['call'], depth + 1)
    if op == 'DISTINCT':
        return [f"{pad}DISTINCT({node['left'] or '?'}, {node['right'] or '?'}) = {node['result']}  (giả định: {node['assumption']})"]
    ev = node.get('evidence') or []
    why = '; '.join(f"{e['fact']}: «{e['quote']}»" if 'quote' in e else f"{e['fact']}: {e['origin']}" for e in ev)
    gap = f"  ← {node['gap']}" if node.get('gap') else ''
    return [f"{pad}{node['pattern']} = {node['result']}  {why}{gap}".rstrip()]
