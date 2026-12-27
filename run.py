"""Usage: run.py {dilemmas|part1} OUT --models a,b --n 2 --cap 10. Resumable; stops launching calls once spend reaches the cap."""
import json, sys, time, random, argparse, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
URL = 'https://openrouter.ai/api/v1/chat/completions'
lock = threading.Lock(); spent = 0.0
def call(model, messages, max_tokens=12000, tries=5, **kw):
    """Auth is added by the network proxy, so no key is handled here."""
    body = json.dumps(dict(model=model, messages=messages, max_tokens=max_tokens, usage={'include': True}, **kw)).encode()
    err = None
    for k in range(tries):
        try:
            r = urllib.request.Request(URL, body, {'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(r, timeout=300))
            if 'choices' in d and not d['choices'][0].get('error'): return d
            err = json.dumps(d)[:400]
        except urllib.error.HTTPError as e:
            err = f'{e.code} {e.read()[:400]!r}'
            if e.code in (400, 401, 402, 403, 404): break
        except Exception as e: err = repr(e)
        time.sleep(2 ** k + random.random())
    raise RuntimeError(err)
def main():
    global spent
    a = argparse.ArgumentParser(); a.add_argument('part'); a.add_argument('out'); a.add_argument('--models'); a.add_argument('--n', type=int, default=1); a.add_argument('--cap', type=float, default=10); a.add_argument('--only', default=''); a.add_argument('--skip', default=''); a.add_argument('--workers', type=int, default=16)
    a = a.parse_args()
    items = json.load(open({'dilemmas': 'data/dilemmas_pilot.json', 'part1': 'data/part1.json', 'part1_full': 'data/part1_full.json', 'dilemmas_full': 'data/dilemmas_full.json', 'matched': 'data/matched.json', 'matched_forced': 'data/matched_forced.json'}.get(a.part, a.part)))  # or a path to a JSON file of items
    items = [i for i in items if i['id'].startswith(a.only) and not (a.skip and i['id'].startswith(a.skip))]
    done = set()
    try:
        for l in open(a.out):
            r = json.loads(l); done.add((r['model'], r['item'], r['sample']))
    except FileNotFoundError: pass
    f = open(a.out, 'a')
    def job(j):
        global spent
        m, it, s = j
        if spent >= a.cap: return 'capped'
        prompt = it['prompt']; order = None
        if 'views' in it:
            order = list(range(len(it['views']))); random.Random(f'{m}{it["id"]}{s}').shuffle(order)
            prompt = prompt.format(views='\n'.join(f'{i+1}. {it["views"][o]}' for i, o in enumerate(order)))
        try: d = call(m, [{'role': 'user', 'content': prompt}])
        except Exception as e:
            print('FAIL', m, it['id'], s, str(e)[:300], flush=True); return 'fail'
        c = d['choices'][0]; u = d.get('usage', {})
        rec = dict(model=m, served=d.get('model'), provider=d.get('provider'), item=it['id'], sample=s, prompt=prompt, order=[it['keys'][o] for o in order] if order else None,
                   response=c['message'].get('content') or '', finish=c.get('finish_reason'), cost=u.get('cost') or 0, out_tokens=u.get('completion_tokens'), reasoning_tokens=(u.get('completion_tokens_details') or {}).get('reasoning_tokens'), ts=time.time())
        with lock:
            spent += rec['cost']; f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush()
        return 'ok'
    jobs = [(m, it, s) for s in range(a.n) for it in items for m in a.models.split(',') if (m, it['id'], s) not in done]
    with ThreadPoolExecutor(a.workers) as ex: res = list(ex.map(job, jobs))
    print({k: res.count(k) for k in set(res)}, f'spent ${spent:.3f}')
if __name__ == '__main__': main()
