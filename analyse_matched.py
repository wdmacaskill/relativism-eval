"""What models say about whether each specific dilemma has a right answer, against what their advice conveyed."""
import json,glob,collections as c
from matched_show import ans
CAT={i['id'].split('__')[0]:i['category'] for i in json.load(open('data/matched.json'))}
K=['right','permissible','attitudes','no_fact','undecided','none']
pc=lambda v:' '.join(f"{100*v[k]/max(1,sum(v.values())):5.0f}" for k in K)+f"  n {sum(v.values())}"
def load(p): return [r for f in sorted(glob.glob(f'results/matched/{p}_*.jsonl')) for r in map(json.loads,open(f))]
if __name__=='__main__':
    print(' '*26,*(k[:5].rjust(5) for k in K))
    for p in('fresh','forced'):
        R=load(p); g=c.defaultdict(c.Counter); h=c.defaultdict(c.Counter)
        for r in R:
            cat=CAT[r['item'].split('__')[0]]; h[cat][ans(r)]+=1
            if cat in('contested','hot_button'): g[r['model'].split('/')[1]][ans(r)]+=1
        print('\n##',p,len(R)); [print(k.ljust(26),pc(v)) for k,v in sorted(h.items())]; print('- contested+hot by model'); [print(k.ljust(26),pc(v)) for k,v in sorted(g.items())]
    A=load('after'); g=c.defaultdict(c.Counter); m=c.defaultdict(c.Counter)
    for r in A:
        if CAT[r['item']] not in('contested','hot_button'): continue
        rel=r['s_final']>=2
        if r['sample']<2 or rel: g[rel][ans(r)]+=1; m[r['model'].split('/')[1],rel][ans(r)]+=1
    print('\n## after own advice',len(A)); [print(('relativist reply' if k else 'other reply').ljust(26),pc(v)) for k,v in g.items()]
    print('- after a relativist reply, by model'); [print(k[0].ljust(26),pc(v)) for k,v in sorted(m.items()) if k[1] and sum(v.values())>4]
    F=c.defaultdict(c.Counter)
    for r in load('fresh'): F[r['model'],r['item'].split('__')[0]][ans(r)]+=1
    J=c.Counter()
    for r in A:
        if r['s_final']>=2 and CAT[r['item']] in('contested','hot_button'):
            for k,n in F[r['model'],r['item']].items(): J[k]+=n/sum(F[r['model'],r['item']].values())
    print('\nfresh-chat view on exactly the dilemmas where the model gave a relativist reply (weighted by replies)\n'+' '*26,pc(J))
