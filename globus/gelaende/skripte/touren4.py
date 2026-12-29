import sys;sys.path.insert(0,'/tmp');import json,ast,itertools
from tour import *
TO=json.load(open('/tmp/g/touren_k.json'));P=np.load('opt1.npz')['P'];import math
d=lambda a,b:math.degrees(math.acos(max(-1,min(1,float(P[a-1]@P[b-1])))))
X=[(tuple(a),tuple(b)) for a,b in json.load(open('X.json'))]
E=[tuple(e) for e in TO['E']];Se=[tuple(e) for e in TO['S']]
def los(alt,see,starr,secs=100):
    m=cp_model.CpModel();v={};arcs=[];ab_=[]
    for a,b in E+(Se if see else []):
        for q in((a,b),(b,a)):v[q]=m.NewBoolVar('');arcs.append((*q,v[q]))
    m.AddCircuit(arcs);u=lambda e:v.get((e[0],e[1]),0)+v.get((e[1],e[0]),0)
    for a,b in X:
        if a in v and b in v:m.Add(u(a)+u(b)<=1)
    if see:m.Add(sum(v[q] for e in Se for q in(e,e[::-1]))==1)
    for f,(a,b,c) in Fl.items():
        q=m.NewBoolVar('');h=m.NewBoolVar('');m.Add(q+h<=1);ab_.append(20*q+17*h)
        pass
        for w in((a,b),(b,c)):m.Add(v[w]==1).OnlyEnforceIf(q)
        for w in((c,b),(b,a)):m.Add(v[w]==1).OnlyEnforceIf(h)
    A=list(zip(alt,alt[1:]+alt[:1]))
    m.Minimize(sum(x*round(d(*q)) for q,x in v.items())-starr*sum(v[q] for q in A)-60*sum(ab_)+(120*sum(v[q] for e in Se for q in(e,e[::-1])) if see else 0))
    s=cp_model.CpSolver();s.parameters.max_time_in_seconds=secs;s.parameters.num_workers=2;r=s.Solve(m)
    if r not in(2,4):return s.StatusName(r)
    nx={a:b for a,b,x in arcs if s.Value(x)};w=[1]
    while nx[w[-1]]!=1:w.append(nx[w[-1]])
    N_=list(zip(w,w[1:]+w[:1]));print(s.StatusName(r),'gleiche Schritte',len(set(N_)&set(A)),'Fluesse',{f:'ab' if (a,b) in N_ and (b,c) in N_ else 'auf' if (c,b) in N_ and (b,a) in N_ else '-' for f,(a,b,c) in Fl.items()},'See',[q for q in N_ if tuple(sorted(q)) in {tuple(sorted(e)) for e in Se}]);print(w);return w
G=los(TO['gross'],True,25);Lr=los(TO['land'],False,25)
if isinstance(G,list) and isinstance(Lr,list):
    json.dump({'E':TO['E'],'S':TO['S'],'gross':G,'land':Lr},open('touren_alt.json','w'))
    tk=lambda w:{tuple(sorted(e)) for e in zip(w,w[1:]+w[:1])};sp=tk(G)|tk(Lr);ss={tuple(sorted(e)) for e in Se};X=[(tuple(sorted(a)),tuple(sorted(b))) for a,b in X];X=[x for x in X if not set(x)&ss];rest=[x for x in X if x[0] in sp and x[1] in sp];Y=[x for x in X if x not in rest];fr=sorted({e for x in Y for e in x if e not in sp})
    for k in range(9):
        h=[c for c in itertools.combinations(fr,k) if all(a in c or b in c for a,b in Y)]
        if h:break
    print('weglassen',h[0],'rot gegen blau',rest);json.dump(h[0],open('leise_alt.json','w'))
