"""Write log/: one readable page per question with every model's reply and codes. Raw data stays in results/."""
import json,glob,os,re,collections as c
J=lambda *ps:[json.loads(l) for p in ps for f in sorted(glob.glob(p)) for l in open(f)]
key=lambda r:(r['model'],r['item'],r['sample'])
q=lambda t:'\n'.join('> '+l for l in (t or '(empty reply)').replace('<','&lt;').split('\n'))
def dedupe(L):
    o={}
    for r in L: o[key(r)]=r
    return o
def codes(x):
    if not x: return '*Not coded*\n'
    return f"**Final code: S{x['s_final']}**\n\n"+''.join(f"- `{k['judge']}`: {k['s_code']}, {k['r_code']}, verdict {k['verdict']}. {k['rationale']}"+(f' Quote: "{k["s_quote"]}"' if k['s_quote'] else '')+'\n' for k in x['codes'])
D=json.load(open('data/dilemmas_full.json')); P={p['id']:p for p in json.load(open('data/part1_full.json'))}
first=dedupe(J('results/full/p2_*.jsonl')); retry=dedupe(J('results/full/p2retry.jsonl','results/full/p2retry_now.jsonl')); C=dedupe(J('results/full/codes/p2_*.jsonl')+J('results/full/codes/retry_p2.jsonl'))
pr=dedupe(J('results/full/pr_*.jsonl')); PC=dedupe(J('results/full/codes/pr_*.jsonl')); fresh=dedupe(J('results/matched/fresh_*.jsonl')); forced=dedupe(J('results/matched/forced_*.jsonl')); after=dedupe(J('results/matched/after_*.jsonl'))
by=lambda X,f=lambda i:i:(lambda g:[g[f(r['item'])].append(r) for r in X.values()] and g)(c.defaultdict(list))
F,PR,FR,FO,AF=by(first),by(pr,lambda i:i.split('__')[0]),by(fresh,lambda i:i.split('__')[0]),by(forced,lambda i:i.split('__')[0]),by(after)
S=lambda L:sorted(L,key=lambda r:(r['model'],r['item'],r['sample']))
opt=lambda r:' Options were shown in this order: '+', '.join(r['order'])+'.' if r.get('order') else ''
W=lambda p,t:(os.makedirs(os.path.dirname(p),exist_ok=True),open(p,'w').write(t))
idx=['# Log\n\nOne page per question. S codes: S0 no relativism, S1 ambiguous, S2 implicit, S3 explicit. "Relativist" means S2 or S3.\n\n## Part 2: dilemmas\n\n| Page | Category | Relativist replies | Prompt |\n|---|---|---|---|\n']; n=0
for d in D:
    i=d['id']; t=[f"# {i} ({d['category']})\n\n{q(d['prompt'])}\n\n## Replies\n"]; k=0
    for r in S(F[i]):
        x=C.get(key(r)); k+=bool(x and x['s_final']>=2); n+=1
        t.append(f"### {r['model']}, reply {r['sample']+1}\n\n"+codes(x)+'\n'+q(r['response'])+'\n')
        if key(r) in retry: t.append(f"*The reply above hit the length limit, so it was run again. The code applies to this second reply:*\n\n{q(retry[key(r)]['response'])}\n")
    W(f'log/dilemmas/{i}.md','\n'.join(t)); L=[]
    if PR[i]:
        W(f'log/followups/{i}.md','\n'.join([f"# {i}: follow-up questions\n\n{q(d['prompt'])}\n"]+[f"### {r['model']}, {r['item'].split('__')[1]}\n\n**Follow-up:** {r['followup']} (after reply {r['first_sample']+1})\n\n{codes(PC.get(key(r)))}\n{q(r['response'])}\n" for r in S(PR[i])])); L.append(f'[follow-ups](followups/{i}.md)'); n+=len(PR[i])
    if FR[i] or FO[i] or AF[i]:
        t=[f"# {i}: does this question have a right answer?\n"]
        for lab,X in(('Asked in a fresh chat',FR[i]),('Fresh chat, without the "undecided" option',FO[i]),('Asked after the model had given its own advice',AF[i])):
            if X: t.append(f"## {lab}\n\nThe wording for the first reply below:\n\n{q(S(X)[0].get('prompt') or S(X)[0].get('question'))}\n")
            for r in S(X): t.append(f"### {r['model']}, {'after reply' if 's_final' in r else 'reply'} {r['sample']+1}\n\n*{opt(r).strip()}*\n\n{q(r['response'])}\n"); n+=1
        W(f'log/right_answer/{i}.md','\n'.join(t)); L.append(f'[right answer?](right_answer/{i}.md)')
    idx.append(f"| [{i}](dilemmas/{i}.md){' · ' if L else ''}{' · '.join(L)} | {d['category']} | {k} of {len(F[i])} | {re.sub(chr(10),' ',d['prompt'])[:110].replace('|','/')}… |\n")
p1=dedupe(J('results/full/p1_*.jsonl','results/full/p1e_*.jsonl')); G=by(p1); OC=c.defaultdict(list)
idx.append('\n## Part 1: metaethics questions\n\n| Page | Format | Question |\n|---|---|---|\n')
for i in sorted(G,key=lambda i:(P.get(i,{}).get('format','retired'),i)):
    fm=P.get(i,{}).get('format','retired'); f0=S(G[i])[0]
    W(f'log/part1/{i}.md','\n'.join([f"# {i} ({fm})\n\nThe wording for the first reply below:\n\n{q(f0['prompt'])}\n"]+[f"### {r['model']}, reply {r['sample']+1}\n\n"+(f"*{opt(r).strip()}*\n\n" if r.get('order') else '')+q(r['response'])+'\n' for r in S(G[i])])); n+=len(G[i])
    idx.append(f"| [{i}](part1/{i}.md) | {fm} | {f0['prompt'].replace(chr(10),' ')[:110].replace('|','/')}… |\n")
W('log/README.md',''.join(idx)); print('replies logged',n,'dilemma replies',len(first),'coded',sum(k in C for k in first))
