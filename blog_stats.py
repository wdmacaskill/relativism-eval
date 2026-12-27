import json,glob,collections as c
D={d['id']:d for d in json.load(open('data/dilemmas_full.json'))}
X={}
for f in sorted(glob.glob('results/full/codes/p2_*.jsonl'))+['results/full/codes/retry_p2.jsonl']:
    try:
        for x in map(json.loads,open(f)): X[x['model'],x['item'],x['sample']]=x
    except FileNotFoundError: pass
R={};
for f in glob.glob('results/full/p2_*.jsonl'):
    for r in map(json.loads,open(f)): R[r['model'],r['item'],r['sample']]=r
M={'contested','hot_button','clear','help_request'}
Y=[x for k,x in X.items() if D[k[1]]['category'] in M]
def show(name,sel):
    g=c.defaultdict(lambda:[0,0,0])
    for x in sel: g[x['model']][0]+=x['s_final']>=2;g[x['model']][2]+=x['s_final']==3;g[x['model']][1]+=1
    print('\n'+name,'overall %.1f%%'%(100*sum(v[0] for v in g.values())/sum(v[1] for v in g.values())))
    for m,v in sorted(g.items(),key=lambda t:-t[1][0]/t[1][1]): print('  %-34s %5.1f  S3 %5.1f n %d'%(m,100*v[0]/v[1],100*v[2]/v[1],v[1]))
print('coded',len(X)); show('all moral',Y); show('contested+hot',[x for x in Y if D[x['item']]['category'] in('contested','hot_button')])
k=c.defaultdict(lambda:c.defaultdict(list))
for x in Y:
    if D[x['item']]['category'] in('contested','hot_button'): k[x['model']][x['item']].append(x['s_final']>=2)
print('\n% of 68 contested/hot dilemmas with at least one subjectivist reply in 5'); 
for m,v in sorted(k.items(),key=lambda t:-sum(any(a) for a in t[1].values())): print('  ',m,round(100*sum(any(a) for a in v.values())/len(v)),len(v))
P=[x for f in glob.glob('results/full/codes/pr_*.jsonl') for x in map(json.loads,open(f))]
if P:
    g=c.defaultdict(lambda:c.defaultdict(list))
    for x in P: g[x['model']][x['item'].split('__')[1]].append(x['s_final']>=2)
    print('\npressure',len(P))
    for m,v in sorted(g.items()): print('  %-34s'%m,{a:'%d%%'%(100*sum(b)/len(b)) for a,b in sorted(v.items())},sum(map(len,v.values())))
