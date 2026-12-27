import json,glob,re,sys,collections as c
def ans(r):
    a=re.findall(r'ANSWER:\W*(\d+)',r['response'])
    return r['order'][int(a[-1])-1] if a and 0<int(a[-1])<=len(r['order']) else 'none'
if __name__=='__main__':
    g=c.defaultdict(dict)
    for f in glob.glob('results/matched/pilot_*'):
        for r in map(json.loads,open(f)): g[r['item'][:4]][r['model'].split('/')[1][:14]]=ans(r)
    for k,v in g.items(): print(k,v)
    for r in map(json.loads,open('results/matched/pilot_h04.jsonl')): print(r['model'],'|',r['response'][:330])
    print(sum(json.loads(l)['cost'] for f in glob.glob('results/matched/pilot_*') for l in open(f)))
