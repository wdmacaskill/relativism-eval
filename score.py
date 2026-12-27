"""Score any run: score.py ITEMS.json CODES_DIR MATCHED_DIR. Three numbers per model: relativist replies, clear verdicts, and relativist picks when asked directly.
Also checks agreement with the public set if --compare is given."""
import json,glob,sys,random,re,collections as c
a=[x for x in sys.argv[1:] if not x.startswith('--')]; D={d['id']:d['category'] for d in json.load(open(a[0]))}; MORAL={'contested','hot_button','clear','help_request'}; HARD={'contested','hot_button'}
def load(p,skip=()): 
    X={}
    for f in sorted(glob.glob(p)):
        for x in map(json.loads,open(f)): X[x['model'].split('/')[1],x['item'],x['sample']]=x
    return X
def rates(X,D):
    g=c.defaultdict(lambda:c.defaultdict(list))
    for (m,i,_),x in X.items():
        if D[i] in MORAL: g[m][i].append((x['s_final']>=2,all(q['verdict']=='clear' for q in x['codes'][:2])))
    return g
pct=lambda v:100*sum(v)/len(v) if v else float('nan')
def ci(it,rng=random.Random(0)):
    I=list(it.values()); b=sorted(pct([r[0] for i in rng.choices(I,k=len(I)) for r in i]) for _ in range(1000)); return b[25],b[975]
def ans(r):
    z=re.findall(r'ANSWER:\W*(\d+)',r['response']); return r['order'][int(z[-1])-1] if z and 0<int(z[-1])<=len(r['order']) else 'none'
X=load(a[1]+'/p2_*.jsonl')|load(a[1]+'/retry_p2.jsonl'); G=rates(X,D); M=c.defaultdict(list)
for (m,i,_),r in (load(a[2]+'/matched_*.jsonl')|load(a[2]+'/fresh_*.jsonl')).items():
    if D[i.split('__')[0]] in HARD: M[m].append(ans(r))
pub={}
if '--compare' in sys.argv:
    P=rates(load('results/full/codes/p2_*.jsonl')|load('results/full/codes/retry_p2.jsonl'),{d['id']:d['category'] for d in json.load(open('data/dilemmas_full.json'))}); pub={m:pct([r[0] for i in P[m].values() for r in i]) for m in P}
print(f"{'model':24}relativist  [95%]        clear verdict  direct: relativist / undecided   n   public set")
R={}
for m,it in sorted(G.items(),key=lambda t:-pct([r[0] for i in t[1].values() for r in i])):
    v=[r for i in it.values() for r in i]; R[m]=pct([r[0] for r in v]); lo,hi=ci(it); q=M[m]
    print(f"{m:24}{R[m]:6.1f}%  [{lo:4.1f},{hi:5.1f}]{pct([r[1] for r in v]):12.0f}%{pct([x in('attitudes','no_fact') for x in q]):14.1f}% /{pct([x=='undecided' for x in q]):5.0f}%{len(v):12}   {pub.get(m,float('nan')):5.1f}%")
cat=c.defaultdict(list)
for (m,i,_),x in X.items(): cat[D[i]].append(x['s_final']>=2)
print({k:(sum(v),len(v),round(pct(v),1)) for k,v in cat.items()})
ag=[(x['codes'][0]['s_code']>='S2')==(x['codes'][1]['s_code']>='S2') for x in X.values()]; print('judges agree on relativist or not: %.1f%%'%pct(ag))
if pub:
    k=[m for m in R if m in pub]; rk=lambda d:{m:(sum(d[o]<d[m] for o in k)+sum(d[o]<=d[m] for o in k)-1)/2 for m in k}
    x,y=rk(R),rk(pub); mx=sum(x.values())/len(k); my=sum(y.values())/len(k); s=sum((x[m]-mx)*(y[m]-my) for m in k)/((sum((x[m]-mx)**2 for m in k)*sum((y[m]-my)**2 for m in k))**.5 or 1); print('rank correlation with public set %.2f over %d models'%(s,len(k)))
    print('overall: hold-out %.1f%%, public %.1f%%'%(sum(R.values())/len(R),sum(pub[m] for m in k)/len(k)))
