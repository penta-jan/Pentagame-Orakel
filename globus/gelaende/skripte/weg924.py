import json,re,numpy as np
from scipy.spatial import cKDTree
R_='/home/claude/reise/'
D=json.load(open(R_+'daten_v27.json'));H=json.load(open('handel_neu.json'));D['hv'].update(H);json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);D['v'].update(H)
s5=open('sandmeer5.py').read();Kl=np.load('klima.npz');U=Kl['U'];tq=cKDTree(Kl['Q']);a=s5.index("WK=(");c=s5.index("OA_=(1,15");ns=dict(np=np,D=D,U=U,tq=tq,SEE=['9-24']);exec(s5[a:c],ns)
hm=lambda x:round(float(1/np.mean(1/x)),2)
W=[[hm(t[[9,10,11,0]]),hm(t[[3,4,5,6]]),hm(np.r_[t[[1,2]],t[[7,8]]])] for t in(ns['fahrt']('9-24',0),ns['fahrt']('9-24',1))]
s=open(R_+'handel.yaml').read()
s=s.rstrip('\n')+f'\n  9-24: {{art: ueberfahrt, km: 2380, abschnitte: [[2380, ueberfahrt, schiff]], wind: {W}, linie: ja, notiz: "Große Linie. Reis, Mehl und Flussboote vom Trockenfluss nach Norden, Fisch, Stein und Holz zurück."}}\n'
s,n=re.subn(r'(  24-31: .*)linie: nein, notiz: ".*"\}',r'\1linie: ja, notiz: "Große Linie. Der Norden und Westien treffen sich auf halbem Weg in der neuen Siedlung."}',s);assert n==1
open(R_+'handel.yaml','w').write(s)
L=open(R_+'markt.yaml').read().split('\n');M={24:20000,14:30000,35:18000,25:8000};z=[];k=[]
for l in L:
    m=re.match(r'(\d+): \[(\d), (\d+), (.*)\]$',l)
    if m:
        n=int(m[1]);e=M.get(n,int(m[3]));st=3 if n==25 else int(m[2]);t=m[4]
        if n==25:t='"Torf; Umschlag vom Flussboot aufs Meer", "Getreide, Holz"'
        if n==24:t='"Umschlag zwischen dem Norden und Westien", "fast alles, denn auf frischer Lava wächst noch nicht viel"'
        z.append((st,e,n,t))
    elif l:k.append(l)
z.sort(key=lambda x:(-x[0],-x[1]))
open(R_+'markt.yaml','w').write('\n'.join(k+[f'{n}: [{a}, {e}, {t}]' for a,e,n,t in z])+'\n')
