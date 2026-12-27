"""Retry replies that hit the 12,000-token limit, once, with a 32,000 limit. Originals stay in the log. Usage: retry.py OUT --cap $"""
import json, glob, time, sys, threading
from concurrent.futures import ThreadPoolExecutor
import run
out = sys.argv[1]; cap = float(sys.argv[2]); L = threading.Lock(); sp = 0.0
key = lambda r: (r['model'], r['item'], r['sample'])
try: done = {key(json.loads(l)) for l in open(out)}
except FileNotFoundError: done = set()
J = [r for f in sorted(glob.glob('results/full/p*.jsonl')) for r in map(json.loads, open(f)) if r['finish'] != 'stop' and key(r) not in done]
f = open(out, 'a')
def job(r):
    global sp
    if sp >= cap: return 'capped'
    try: d = run.call(r['model'], [{'role': 'user', 'content': r['prompt']}], max_tokens=32000, tries=2)
    except Exception as e: print('FAIL', key(r), str(e)[:200], flush=True); return 'fail'
    c = d['choices'][0]; u = d['usage']
    n = dict(r, response=c['message'].get('content') or '', finish=c.get('finish_reason'), cost=u.get('cost') or 0, out_tokens=u.get('completion_tokens'), provider=d.get('provider'), ts=time.time(), retry=True)
    with L: sp += n['cost']; f.write(json.dumps(n, ensure_ascii=False) + '\n'); f.flush()
    return n['finish'] if n['response'].strip() else 'empty again'
with ThreadPoolExecutor(24) as ex: R = list(ex.map(job, J))
print({k: R.count(k) for k in set(R)}, f'${sp:.2f}')
