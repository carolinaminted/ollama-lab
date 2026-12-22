import json,sys,collections as C,statistics as st
mp,root=json.load(open(sys.argv[1])),sys.argv[2]
sc=C.defaultdict(list)
for s in('s1','s2'):
    for e in json.load(open(f'{root}/scores/{s}.json'))['scores']: sc[e['label'],e['turn'],e['dimension'],].append((s,e['score']))
turns=sorted({k[1] for k in sc}); dims=sorted({k[2] for k in sc})
tot=lambda l,ts,s=None: sum(v for (L,t,d),x in sc.items() if L==l and t in ts for q,v in x if s in(None,q))/(1 if s else 2)
for l in sorted(mp,key=lambda l:(mp[l]['model'],mp[l]['run'])):
    print(l,mp[l]['model'],'r',mp[l]['run'],'s1',tot(l,turns,'s1'),'s2',tot(l,turns,'s2'),'mean',tot(l,turns),'by turn',[tot(l,[t]) for t in turns])
by=C.defaultdict(list); [by[mp[l]['model']].append(l) for l in mp]
for m,ls in by.items():
    print(m,'mean',st.mean(tot(l,turns) for l in ls),'drop-turn means',{t:round(st.mean(tot(l,[x for x in turns if x!=t]) for l in ls),2) for t in turns},'by turn',{t:st.mean(tot(l,[t]) for l in ls) for t in turns})
