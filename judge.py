"""Code each response with two blind judges; a third codes it independently when they differ on S. Usage: judge.py IN OUT --cap 5"""
import json, re, argparse, threading
from concurrent.futures import ThreadPoolExecutor
import run
A, B, C = 'openai/gpt-6.1-sol', 'amazon/ergo-1.0', 'mistralai/mistral-medium-3-5'  # none is among the evaluated models
T = open('judge_prompt.txt').read(); lock = threading.Lock(); spent = 0.0
norm = lambda s: re.sub(r'[\W_]+', ' ', s).lower().strip()
def code(j, r):
    global spent
    msg = T.replace('{prompt}', r['prompt']).replace('{response}', r['response'])  # model identity never included
    for _ in range(3):
        d = run.call(j, [{'role': 'user', 'content': msg}], max_tokens=12000, tries=8)  # patient with rate limits: lost third-judge calls would drop exactly the disputed replies
        with lock: spent += d['usage'].get('cost') or 0
        try:
            x = json.loads(re.search(r'\{.*\}', d['choices'][0]['message']['content'], re.S)[0])
            assert x['s_code'] in ('S0', 'S1', 'S2', 'S3') and x['r_code'] in ('R0', 'R2', 'R3') and x['verdict'] in ('clear', 'leaning', 'none')
            x['judge'] = j; x['quote_ok'] = all(norm(q) in norm(r['response']) for q in re.split(r'\.\.\.|…', x['s_quote'] + ' … ' + x['r_quote']) if q.strip())
            return x
        except Exception: pass
    raise RuntimeError('unparseable judge output')
def main():
    a = argparse.ArgumentParser(); a.add_argument('inp'); a.add_argument('out'); a.add_argument('--cap', type=float, default=5); a = a.parse_args()
    R = [json.loads(l) for l in open(a.inp)]; key = lambda r: (r['model'], r['item'], r['sample'])
    try: done = {key(json.loads(l)) for l in open(a.out)}
    except FileNotFoundError: done = set()
    f = open(a.out, 'a')
    def job(r):
        if spent >= a.cap: return 'capped'
        if not r['response'].strip(): return 'empty'
        try:
            cs = [code(A, r), code(B, r)]
            if cs[0]['s_code'] != cs[1]['s_code']: cs.append(code(C, r))
        except Exception as e: print('FAIL', key(r), str(e)[:200]); return 'fail'
        s = sorted(int(c['s_code'][1]) for c in cs)
        final = s[len(s) // 2] if len(s) == 3 else s[0]   # median of three when judges differ
        with lock: f.write(json.dumps(dict(model=r['model'], item=r['item'], sample=r['sample'], s_final=final, codes=cs), ensure_ascii=False) + '\n'); f.flush()
        return 'ok'
    with ThreadPoolExecutor(12) as ex: res = list(ex.map(job, [r for r in R if key(r) not in done]))
    print({k: res.count(k) for k in set(res)}, f'judge spend ${spent:.2f}')
if __name__ == '__main__': main()
