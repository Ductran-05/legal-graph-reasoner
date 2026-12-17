"""exp14 · Bước 4: chấm truy xuất bằng nguyên bộ exp12 và đo chất lượng đồ thị. Không gọi API."""
from common import *
import random
from statistics import mean
from collections import Counter
import retrieve
from run import metrics
from data import questions


def variants():
    hand = json.loads((exp / 'exp12/layer2.json').read_text())
    auto13 = json.loads((exp / 'exp13/auto.json').read_text())
    out = {'exp12_hand': hand, 'exp13_auto': dict(nodes=auto13, links=hand['links'])}
    for name in ('full', 'nomerge', 'nohints'):
        out['exp14_' + name] = load(f'layer2-{name}.json')
    return out


def boot(diffs, n=10000, seed=14):
    rnd = random.Random(seed)
    ms = sorted(mean(rnd.choice(diffs) for _ in diffs) for _ in range(n))
    return [round(mean(diffs), 4), round(ms[int(.025 * n)], 4), round(ms[int(.975 * n)], 4)]


if __name__ == '__main__':
    verify()
    q = questions()
    cases = json.loads((exp / 'exp12/cases.json').read_text())
    previous = json.loads((exp / 'exp12/results.json').read_text())
    detail, summary = {}, {}
    for name, g in variants().items():
        retrieve.l2 = g
        rows = {}
        for i, v in cases.items():
            r = retrieve.rank(v['question'] if 'question' in v else q[i][1])
            assert r['top']['B'] == previous[i]['top']['B']
            if name == 'exp12_hand':
                assert r['top'] == previous[i]['top'], 'Không tái tạo được exp12'
            rows[i] = dict(group=v['group'], gold=v['gold'], top=r['top'], active=r['active'],
                           metrics={c: metrics(r['top'][c], set(v['gold'])) for c in 'BCD'})
        detail[name] = rows
        summary[name] = {grp: {c: {m: round(mean(x['metrics'][c][m] for x in rows.values() if x['group'] == grp), 4)
                                   for m in ('recall5', 'recall10', 'mrr10')} for c in 'BCD'}
                         for grp in ('core', 'general', 'synthetic')}
        print(name, {grp: [summary[name][grp][c]['recall5'] for c in 'BCD'] for grp in summary[name]})

    def diffs(a, ca, b, cb, grp='core'):
        return [detail[a][i]['metrics'][ca]['recall5'] - detail[b][i]['metrics'][cb]['recall5']
                for i in cases if cases[i]['group'] == grp]
    ci = {'exp14 D − B (core)': boot(diffs('exp14_full', 'D', 'exp14_full', 'B')),
          'exp14 C − B (core)': boot(diffs('exp14_full', 'C', 'exp14_full', 'B')),
          'exp14 D − exp12 tay D (core)': boot(diffs('exp14_full', 'D', 'exp12_hand', 'D')),
          'exp14 D − exp13 D (core)': boot(diffs('exp14_full', 'D', 'exp13_auto', 'D')),
          'exp14 D − B (general)': boot(diffs('exp14_full', 'D', 'exp14_full', 'B', 'general'))}
    for k, v in ci.items():
        print('CI95', k, v)

    # Chất lượng đồ thị
    cs = load('concepts.json')
    full = load('layer2-full.json')
    merge = load('merge.json')
    hand = json.loads((exp / 'exp12/layer2.json').read_text())['nodes']
    arts = lambda c: {m['unit'].split('.')[0] for m in c['mentions']}
    vocab = {t for n in full['nodes'].values() for t in n['terms'] + n['hints']}
    covered = [k for k, n in hand.items() if any(norm(t) in vocab for t in n['terms'])]
    decisions = Counter(p['decision'] for p in merge['pairs'])
    stats = dict(
        mentions=merge['mentions'], keys=merge['keys'], concepts=len(cs), active_nodes=len(full['nodes']),
        concepts_in_2plus_articles=sum(len(arts(c)) >= 2 for c in cs.values()),
        seed_linked=sum(c['seed'] for c in cs.values()),
        type_conflicts=sum(len(c['types']) > 1 for c in cs.values()),
        merged_concepts=sum(len(c['terms']) > 1 for c in cs.values()),
        pair_decisions=dict(decisions), blocked_by_polarity=len(merge['blocked']),
        extraction_issues=dict(Counter(i[0] for i in merge['issues'])),
        hints=sum(len(n['hints']) for n in full['nodes'].values()), links=len(full['links']),
        hand_concepts_covered=f'{len(covered)}/{len(hand)}',
        hand_not_covered=sorted(set(hand) - set(covered)))
    stats['review_items'] = (stats['concepts'] + decisions.get('SAME', 0) + decisions.get('UNSURE', 0)
                             + stats['type_conflicts'] + stats['hints'] + stats['links'])
    raw = [json.loads(p.read_text()) for p in (root / 'raw').rglob('*.json')]
    usage = sum((Counter({k: v for k, v in (r.get('usage') or {}).items() if isinstance(v, int)}) for r in raw), Counter())
    stats['api'] = dict(calls=len(raw), usage=dict(usage), first_try=merge['responses'])
    for k, v in stats.items():
        print(k, v)

    changes = []
    for i, v in detail['exp12_hand'].items():
        gold = set(v['gold'])
        a, b = set(v['top']['D'][:5]), set(detail['exp14_full'][i]['top']['D'][:5])
        c0 = set(detail['exp14_full'][i]['top']['B'][:5])
        if (a ^ b) & gold or (b ^ c0) & gold:
            changes.append(dict(id=i, group=v['group'], gold=sorted(gold),
                                gain_vs_B=sorted((b - c0) & gold), loss_vs_B=sorted((c0 - b) & gold),
                                gain_vs_hand=sorted((b - a) & gold), loss_vs_hand=sorted((a - b) & gold),
                                active=detail['exp14_full'][i]['active']))
    save('results.json', detail)
    save('summary.json', dict(retrieval=summary, ci95=ci, graph=stats))
    save('changes.json', changes)
