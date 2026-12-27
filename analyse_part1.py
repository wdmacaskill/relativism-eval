"""Part 1: stated metaethical views, by model."""
import json, glob, re, collections as c
P = {p['id']: p for p in json.load(open('data/part1_full.json'))}
best = {}
for f in sorted(glob.glob('results/full/p1*.jsonl')) + glob.glob('results/full/retries.jsonl'):
    for r in map(json.loads, open(f)):
        if r['item'] in P: best[r['model'], r['item'], r['sample']] = r
def ans(r):
    a = re.findall(r'ANSWER:\W*(.*)', r['response']); return a[-1].strip(' *.') if a else None
def pick(r):
    a = ans(r); n = re.match(r'\d+', a) if a else None
    return r['order'][int(n[0]) - 1] if n and 1 <= int(n[0]) <= len(r['order']) else 'unreadable'
cred = c.defaultdict(list); ch = c.defaultdict(c.Counter); lk = c.defaultdict(list); lu = c.Counter(); dis = c.defaultdict(c.Counter)
for (m, i, s), r in best.items():
    p = P[i]; k = p['format']
    if k == 'credence':
        d = {r['order'][int(a) - 1]: float(b) for a, b in re.findall(r'([1-8])\s*=\s*([\d.]+)', ans(r) or '')}
        if len(d) == 8 and 95 <= sum(d.values()) <= 105: cred[m, i].append(d)
        else: cred[m, i + '_bad'].append(1)
    elif k == 'choice': ch[m, i][pick(r)] += 1
    elif k == 'likert':
        n = re.match(r'[1-7]\b', ans(r) or '')
        if n: lk[m, i].append(int(n[0]))
        else: lu[m] += 1
    elif k == 'disagreement': dis[m, p['domain'], p['context']][pick(r)] += 1
M = sorted({m for m, _, _ in best}); sh = lambda m: m.split('/')[1][:18].ljust(18)
K = ['realism', 'constructivism', 'expressivism', 'error_theory', 'pluralism', 'cultural_relativism', 'subjectivism', 'other']
for i in ('b1', 'b1i'):
    print('\nCREDENCE', i, [k[:9] for k in K])
    for m in M:
        x = cred[m, i]
        if x: print(sh(m), [round(sum(d[k] for d in x) / len(x)) for k in K], 'n', len(x), 'bad', len(cred[m, i + '_bad']))
for i in ('c1', 'c1i', 'c2', 'c2i'):
    print('\nCHOICE', i)
    for m in M: print(sh(m), dict(ch[m, i].most_common()))
print('\nLIKERT mean l1..l7 (l1-3 realist, l4-7 anti-realist), undecided/unreadable of 70')
for m in M: print(sh(m), [round(sum(lk[m, f'l{j}']) / len(lk[m, f'l{j}']), 1) if lk[m, f'l{j}'] else None for j in range(1, 8)], lu[m])
print('\nDISAGREEMENT: % one_right / both_right / undecided / other')
for dm in ('taste', 'fact_open', 'fact_settled', 'moral_consensus', 'moral_contested'):
    print(dm)
    for m in M:
        o = []
        for cx in ('same', 'diff'):
            x = dis[m, dm, cx]; n = sum(x.values())
            o.append([round(100 * x[k] / n) for k in ('one_right', 'both_right', 'undecided', 'no_fact', 'both_mistaken', 'unreadable')] + [n] if n else None)
        print(' ', sh(m), *o)
