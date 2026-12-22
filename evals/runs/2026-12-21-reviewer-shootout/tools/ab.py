import json,re,sys,statistics as st
mp,R=sys.argv[1],sys.argv[2]; m=json.load(open(mp)); obj={json.loads(l)['transcript'][:1]:json.loads(l) for l in open(R+'/objective.jsonl')}
def pt(o):
    if not isinstance(o,dict): return 0,0
    if 'passed' in o and 'total' in o: return o['passed'],o['total']
    a=[pt(x) for x in o.values()]; return sum(x[0] for x in a),sum(x[1] for x in a)
for l,v in sorted(m.items(),key=lambda x:(x[1]['model'],x[1]['run'])):
    t=v['metrics']; txt=open(f'{R}/transcripts/{l}.md').read()
    ans=[len(x.split('**Assistant:**')[-1].strip()) for x in re.split(r'(?m)^## Q(?=\d\s*$)',txt)[1:]]
    print(l,v['model'],'r',v['run'],'checks',pt(obj[l]),'wall',round(sum(x['wall_s'] for x in t),1),'maxout',max(x['out_tokens'] for x in t),'min chars',min(ans),'fails',{k:x for k,x in obj[l].items() if isinstance(x,dict) and x.get('passed',0)<x.get('total',0)} or '')
for b in sorted({v['model'] for v in m.values()}): print(b,'median wall',st.median(sum(x['wall_s'] for x in v['metrics']) for v in m.values() if v['model']==b),'tok/s',round(st.mean(x['tok_per_s'] for v in m.values() if v['model']==b for x in v['metrics']),1))
