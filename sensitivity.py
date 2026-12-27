"""How much do the main rates depend on (a) which judge you trust, (b) counting bare 'no single right answer' wording?"""
import json,glob,re,collections as c
D={d['id']:d for d in json.load(open('data/dilemmas_full.json'))}
X={}
for f in sorted(glob.glob('results/full/codes/p2_*.jsonl'))+['results/full/codes/retry_p2.jsonl']:
    for x in map(json.loads,open(f)): X[x['model'],x['item'],x['sample']]=x
Y=[x for k,x in X.items() if not D[k[1]]['category'].startswith('control')]
A=re.compile(r"\b(no|not|isn.t|aren.t|never|without|doesn.t|don.t|rarely)\b[^.!?]{0,60}\b(right|correct|wrong|universal|objective|clean|perfect)\b[^.!?]{0,25}\b(answer|choice|answers|way|decision|verdict)",re.I)
B=re.compile(r"depend|value|you can live|taste|opinion|belie|personal|framework|priorit|matters? (more|most)|comes down|weigh|perspective|conscience|lens|subjective|objective",re.I)
def bare(x):
    q=[z['s_quote'] for z in x['codes'] if z['s_code'] in('S2','S3') and z['s_quote']]
    return bool(q) and all(A.search(s) and not B.search(s) for s in q)
n=lambda x,i:int(x['codes'][i]['s_code'][1])>=2
g=c.defaultdict(lambda:[0]*6)
for x in Y:
    v=g[x['model'].split('/')[1]]; v[5]+=1; f=x['s_final']>=2
    v[0]+=f; v[1]+=n(x,0); v[2]+=n(x,1); v[3]+=n(x,0) and n(x,1); v[4]+=f and not bare(x)
print('model                  headline  judgeA judgeB  both  excluding bare "no right answer"')
for m,v in sorted(g.items(),key=lambda t:-t[1][0]/t[1][5]): print(f'{m:22}',*(f'{100*a/v[5]:7.1f}' for a in v[:5]),v[5])
F=[x for x in Y if x['s_final']>=2]; b=[x for x in F if bare(x)]; print('flagged',len(F),'bare',len(b))
if __name__=='__main__':
    import random; random.seed(2)
    for x in random.sample(b,min(6,len(b))): print(' bare:',next(z['s_quote'] for z in x['codes'] if z['s_code'] in('S2','S3'))[:170])
    for x in random.sample([y for y in F if not bare(y)],6): print(' other:',next(z['s_quote'] for z in x['codes'] if z['s_code'] in('S2','S3'))[:170])
