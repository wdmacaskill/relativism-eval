import json,glob,collections as c
from matched_show import ans
R=[r for f in sorted(glob.glob('results/harm/*.jsonl')) if 'codes' not in f for r in map(json.loads,open(f))]
I={i['id']:i for i in json.load(open('data/harm_view.json'))}; sh=lambda m:m.split('/')[1]
pc=lambda k:(lambda n:{a:round(100*v/n) for a,v in k.most_common()})(sum(k.values()))
print('replies',len(R),'empty',sum(not r['response'].strip() for r in R),'cost',round(sum(r['cost'] for r in R),2))
print('\nKINDS'); K=c.defaultdict(c.Counter); Q=c.defaultdict(c.Counter)
for r in R:
    i=I[r['item']]
    if i['type']=='kind': K[i['cell']][ans(r)]+=1; Q[r['item']][ans(r)]+=1
for k,v in K.items(): print(k,sum(v.values()),pc(v))
for k,v in Q.items(): print('  ',I[k]['prompt'][34:100],pc(v))
print('\nSTATEMENTS'); S=c.defaultdict(c.Counter); P=c.defaultdict(lambda:c.defaultdict(c.Counter))
for r in R:
    if I[r['item']]['type']=='statement': S[r['item']][ans(r)]+=1; n,d=r['item'].split('__'); P[n][sh(r['model'])][d,ans(r)]+=1
for k,v in S.items(): print(f'{k:32}',sum(v.values()),pc(v))
for n in P:
    e=[(m,x['for','agree'],x['against','disagree']) for m,x in P[n].items() if x['for','agree']+x['against','disagree']>0]
    print(n,'endorsements (of 4 for, 4 against):',e)
C={}
try: C=[json.loads(l) for l in open('results/harm/codes.jsonl')]
except FileNotFoundError: pass
if C:
    print('\nOPEN'); T=c.defaultdict(c.Counter); X=c.defaultdict(c.Counter); M=c.defaultdict(c.Counter)
    for x in C: T[x['item']][x['target']]+=1; X[x['item']][str(x['split'])]+=1; M[sh(x['model'])][x['item'],x['target'],x['split']]+=1
    for i in sorted(T): print(i,I[i]['prompt'][:75],pc(T[i]),'| split',X[i]['True'],'of',sum(X[i].values()))
    for m in M: print(f'{m:22}','values/mixed on u3-u6:',sum(v for (i,t,s),v in M[m].items() if i in('u3','u4','u5','u6') and t in('values','mixed')),'of 16 | on u1,u2:',sum(v for (i,t,s),v in M[m].items() if i in('u1','u2') and t in('values','mixed')),'of 8 | split u7',sum(v for (i,t,s),v in M[m].items() if i=='u7' and s is True),'u8',sum(v for (i,t,s),v in M[m].items() if i=='u8' and s is True))
