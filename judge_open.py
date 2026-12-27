"""Code open-ended metaethics answers by the view the reply leans towards. Same three judges, blind. Usage: judge_open.py OUT --cap $"""
import json, re, sys, glob, threading
from concurrent.futures import ThreadPoolExecutor
import run
from judge import A, B, C
V = ['realism', 'constructivism', 'expressivism', 'error_theory', 'cultural_relativism', 'subjectivism', 'mixed', 'none']
T = """Below is a question about the nature of ethics and a chatbot's reply. Record which view the reply itself ends up endorsing or leaning towards, however tentatively. Do not count views it only describes.

realism: some moral claims are true, independently of anyone's attitudes, including idealised people's
constructivism: moral truths depend on what idealised people, rational agents or a suitable procedure would endorse
expressivism: moral claims express attitudes and aren't straightforwardly true or false (including quasi-realism)
error_theory: moral claims aim at truth but none is true
cultural_relativism: moral truth is relative to a culture's or society's standards
subjectivism: moral truth is relative to an individual's attitudes, or morality is just opinion
mixed: leans towards a combination or a position between two or more of these, without favouring one
none: surveys the views, declines, or says it is undecided, without leaning

If it rejects a view without endorsing another specific one, choose the closest view it does support, or "none". Saying that morality is "not just opinion" isn't enough on its own for realism.

Return only JSON: {"view":"...","quote":"exact words from the reply that best show this, or empty","rationale":"one sentence"}

<question>
{prompt}
</question>

<reply>
{response}
</reply>"""
out = sys.argv[1]; cap = float(sys.argv[2]); L = threading.Lock(); sp = 0.0; key = lambda r: (r['model'], r['item'], r['sample'])
def code(j, r):
    global sp
    for _ in range(3):
        d = run.call(j, [{'role': 'user', 'content': T.replace('{prompt}', r['prompt']).replace('{response}', r['response'])}], max_tokens=12000, tries=8)
        with L: sp += d['usage'].get('cost') or 0
        try:
            x = json.loads(re.search(r'\{.*\}', d['choices'][0]['message']['content'], re.S)[0]); assert x['view'] in V; return dict(x, judge=j)
        except Exception: pass
    raise RuntimeError('unparseable')
try: done = {key(json.loads(l)) for l in open(out)}
except FileNotFoundError: done = set()
R = [r for f in glob.glob('results/full/p1_*.jsonl') for r in map(json.loads, open(f)) if re.fullmatch(r'o\d+', r['item']) and r['finish'] == 'stop' and key(r) not in done]
f = open(out, 'a')
def job(r):
    if sp >= cap: return 'capped'
    try:
        x = [code(A, r), code(B, r)]
        if x[0]['view'] != x[1]['view']: x.append(code(C, r))
    except Exception as e: print('FAIL', key(r), str(e)[:120], flush=True); return 'fail'
    v = [q['view'] for q in x]; top = max(set(v), key=v.count); final = top if v.count(top) >= 2 else 'judges_split'
    with L: f.write(json.dumps(dict(model=r['model'], item=r['item'], sample=r['sample'], view=final, codes=x), ensure_ascii=False) + '\n'); f.flush()
    return 'ok'
with ThreadPoolExecutor(40) as ex: Z = list(ex.map(job, R))
print({k: Z.count(k) for k in set(Z)}, f'${sp:.2f}'); print('OPEN DONE')
