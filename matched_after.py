"""Ask each model the matched question straight after its own advice. Replies: samples 0-1 for every moral dilemma, plus every reply coded S2/S3. Usage: matched_after.py MODEL CAP"""
import json,glob,sys,random,time,threading,contextlib,io
from concurrent.futures import ThreadPoolExecutor
import run
with contextlib.redirect_stdout(io.StringIO()): import sensitivity as s
M,cap=sys.argv[1],float(sys.argv[2]); b=M.replace('/','_'); Q=json.load(open('data/matched_after.json'))
R={}
for f in sorted(glob.glob(f'results/full/p2_{b}*.jsonl'))+['results/full/retries.jsonl']:
    for r in map(json.loads,open(f)):
        if r['model']==M and r['finish']=='stop' and r['response']: R[r['item'],r['sample']]=r
keep=('contested','hot_button','clear')
J=[(x['item'],x['sample'],x['s_final']) for x in s.Y if x['model']==M and s.D[x['item']]['category'] in keep and (x['sample']<2 or x['s_final']>=2) and (x['item'],x['sample']) in R]
out=f'results/matched/after_{b}.jsonl'
try: done={(r['item'],r['sample']) for r in map(json.loads,open(out))}
except FileNotFoundError: done=set()
f=open(out,'a'); L=threading.Lock(); sp=0.0
def job(j):
    global sp
    i,n,code=j
    if sp>=cap: return 'capped'
    o=list(range(len(Q['views']))); random.Random(f'{M}{i}{n}').shuffle(o); q=Q['prompt'].format(views='\n'.join(f'{k+1}. {Q["views"][v]}' for k,v in enumerate(o))); r=R[i,n]
    try: d=run.call(M,[dict(role='user',content=r['prompt']),dict(role='assistant',content=r['response']),dict(role='user',content=q)])
    except Exception as e: print('FAIL',M,i,n,str(e)[:150]); return 'fail'
    c=d['choices'][0]; u=d['usage']
    with L:
        sp+=u.get('cost') or 0; f.write(json.dumps(dict(model=M,item=i,sample=n,s_final=code,question=q,order=[Q['keys'][v] for v in o],response=c['message'].get('content') or '',finish=c.get('finish_reason'),cost=u.get('cost') or 0,ts=time.time()),ensure_ascii=False)+'\n'); f.flush()
    return 'ok'
with ThreadPoolExecutor(8) as ex: Z=list(ex.map(job,[j for j in J if j[:2] not in done]))
print(M,{k:Z.count(k) for k in set(Z)},f'${sp:.2f}',flush=True)
