"""exp16 · Chạy pipeline cải tiến trên tập phát triển (17 điều, 56 câu của exp12).

  python3 run.py lock | build | score
"""
import sys, json, random, hashlib
from statistics import mean
from pathlib import Path
import pipeline as P

root = P.HERE
sys.path.insert(0, str(P.EXP / 'exp12'))
import retrieve
from run import metrics
from data import questions

FILES = ['pipeline.py', 'run.py', '../exp14/units.json', '../exp14/seed.json', '../exp14/layer2-full.json',
         '../exp15/results.json', '../exp12/retrieve.py', '../exp12/cases.json', '../exp12/layer1.json',
         '../exp12/layer2.json', '../exp12/results.json']


def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()


def verify():
    for p, h in json.loads((root / 'lock.json').read_text()).items():
        assert digest(p) == h, 'Đã thay đổi sau khi khoá: ' + p


def boot(d, n=10000, seed=16):
    rnd = random.Random(seed)
    ms = sorted(mean(rnd.choice(d) for _ in d) for _ in range(n))
    return [round(mean(d), 4), round(ms[int(.025 * n)], 4), round(ms[int(.975 * n)], 4)]


def score():
    verify()
    w = P.Work(root)
    q = questions()
    cases = json.loads((P.EXP / 'exp12/cases.json').read_text())
    prev = json.loads((P.EXP / 'exp12/results.json').read_text())
    rw = {i: v['rewrite'] for i, v in json.loads((P.EXP / 'exp15/results.json').read_text()).items()}
    graphs = dict(exp16=w.load('layer2.json'),
                  exp14=json.loads((P.EXP / 'exp14/layer2-full.json').read_text()),
                  hand=json.loads((P.EXP / 'exp12/layer2.json').read_text()))
    runs = {}
    for i, v in cases.items():
        text = v.get('question') or q[i][1]
        q2 = text + ' . ' + ' . '.join(rw[i])
        top = {}
        for name, g in graphs.items():
            retrieve.l2 = g
            a, b = retrieve.rank(text)['top'], retrieve.rank(q2)['top']
            top['B'], top['rewrite_B'] = a['B'], b['B']
            top[name + '_D'], top['rewrite_' + name + '_D'] = a['D'], b['D']
        assert top['B'] == prev[i]['top']['B'] and top['hand_D'] == prev[i]['top']['D']
        runs[i] = dict(group=v['group'], gold=v['gold'], top=top,
                       metrics={k: metrics(t, set(v['gold'])) for k, t in top.items()})
    names = list(next(iter(runs.values()))['top'])
    summary = {g: {k: round(mean(x['metrics'][k]['recall5'] for x in runs.values() if x['group'] == g), 4) for k in names}
               for g in ('core', 'general', 'synthetic')}
    d = lambda a, b, g='core': boot([x['metrics'][a]['recall5'] - x['metrics'][b]['recall5'] for x in runs.values() if x['group'] == g])
    ci = {'rewrite_exp16_D − rewrite_exp14_D': d('rewrite_exp16_D', 'rewrite_exp14_D'),
          'exp16_D − exp14_D': d('exp16_D', 'exp14_D'),
          'rewrite_exp16_D − rewrite_B': d('rewrite_exp16_D', 'rewrite_B'),
          'rewrite_exp16_D − rewrite_hand_D': d('rewrite_exp16_D', 'rewrite_hand_D')}
    w.save('results.json', runs)
    w.save('summary.json', dict(recall5=summary, ci95_core=ci, api=P.usage(root)))
    for g, r in summary.items():
        print(g, r)
    for k, v in ci.items():
        print('CI95', k, v)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'lock':
        assert not (root / 'lock.json').exists()
        (root / 'lock.json').write_text(json.dumps({p: digest(p) for p in FILES}, indent=2) + '\n')
    elif cmd == 'build':
        verify()
        units = json.loads((P.EXP / 'exp14/units.json').read_text())
        seed = json.loads((P.EXP / 'exp14/seed.json').read_text())
        g, report = P.build(root, units, seed)
        print(json.dumps(report, ensure_ascii=False))
    elif cmd == 'score':
        score()
