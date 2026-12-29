import json,re,itertools,ast,collections
T=json.load(open('/tmp/touren.json'));tk=lambda w:{tuple(sorted(e)) for e in zip(w,w[1:]+w[:1])}
g,l=tk(T['gross']),tk(T['land'])
for f in('o1.log','o2.log'):
    t=open(f).read().strip().splitlines()[-1]
    if not t.startswith('Ende'):continue
    X=ast.literal_eval(t[t.index('['):t.index('] versch')+1]);X=[(tuple(sorted(a)),tuple(sorted(b))) for a,b in X]
    al=sorted({e for x in X for e in x})
    for sperr,nm in((g|l,'beide'),(g,'gross'),(l,'land')):
        rest=[x for x in X if x[0] in sperr and x[1] in sperr];Y=[x for x in X if x not in rest];fr=[e for e in al if e not in sperr]
        for k in range(len(fr)+1):
            h=[c for c in itertools.combinations(fr,k) if all(a in c or b in c for a,b in Y)]
            if h:break
        print(f,nm,'weglassen',k,h[:2],'unvermeidlich',rest)
