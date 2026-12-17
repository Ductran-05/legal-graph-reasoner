"""Exp23C · Chạy bộ máy trên 5 ca kỳ vọng soạn tay của exp23B. Không gọi API."""
import json
from validate import validate_fact, validate_rules, validate_binding, mapping
from schemas import read, save
from engine import Engine, render

bundle = read('rules.json')
validate_rules(bundle)
binding = read('bindings.json')
rules = mapping(bundle['rules'])
engine = Engine(bundle)


def find(node, op):
    if node.get('op') == op:
        yield node
    for v in node.values():
        for c in (v if isinstance(v, list) else [v]):
            if isinstance(c, dict):
                yield from find(c, op)


rows, text, bad = [], [], 0
for exp in read('expected.json'):
    case = read('cases/' + exp['case'] + '.json')
    validate_fact(case)
    validate_binding(case, rules[exp['rule']], binding)
    out = engine.evaluate(exp['rule'], case, binding)
    ranges = [n['result'] for n in find(out['trace'], 'RANGE')]
    got = {'range': ranges[0], 'branch': out['result']}
    ok = got == {'range': exp['range'], 'branch': exp['branch']}
    bad += not ok
    rows.append({'case': exp['case'], 'rule': exp['rule'], 'expected': {k: exp[k] for k in ('range', 'branch')},
                 'got': got, 'ok': ok, 'missing': out['missing'], 'trace': out['trace']})
    text += [f"### {exp['case']} × {exp['rule']}: {'ĐẠT' if ok else 'SAI'} (kỳ vọng {exp['branch']}, nhận {out['result']})",
             'Câu hỏi: ' + case['question']] + render(out['trace'])
    if out['missing']:
        text.append('Còn thiếu:')
        text += [f"  - {m['pattern']}: {m['ask']}" for m in out['missing']]
    text.append('')

save('results.json', {'total': len(rows), 'passed': len(rows) - bad, 'rows': rows})
open('traces.txt', 'w', encoding='utf8').write('\n'.join(text))
print('\n'.join(text))
print(f'Kỳ vọng: {len(rows) - bad}/{len(rows)} đạt')
raise SystemExit(bad)
