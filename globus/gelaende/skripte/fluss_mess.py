import json,numpy as np,collections
Z=np.load('netz.npz');S,A,E,rec,oz,can,h,fi=[Z[k].copy() for k in('S','A','E','rec','oz','can','h','fi')];n=len(S);L=json.load(open('lauf.json'))
for x in L.values():
    for a,b in zip(x,x[1:]):rec[a]=b
see=((fi-h)>.006)&~oz;FL=((A>260)|see|Z['oase']*0>0)&~oz;st=np.linalg.norm(S-S[rec],axis=1)*2600
F=np.load('fl.npz');F={int(k)+1:F[k] for k in F.files}
for w in F.values():FL[w]=True
o=np.where(FL)[0];kin=collections.defaultdict(list)
for i in o:
    if rec[i]!=i and FL[rec[i]]:kin[rec[i]].append(i)
import sys;sys.setrecursionlimit(100000)
Lg={}
def lg(r):
    s=[r]
    while s:
        i=s[-1]
        if i in Lg:s.pop();continue
        k=[c for c in kin[i] if c not in Lg and c not in s[-60:]]
        if k:s+=k;continue
        Lg[i]=max([Lg.get(c,0)+st[c] for c in kin[i]],default=0);s.pop()
    return Lg[r]
ll=lambda i:(round(float(np.degrees(np.arcsin(S[i][2])))),round(float(np.degrees(np.arctan2(S[i][1],S[i][0])))))
zu={int(i):k for k,w in F.items() for i in w}
if __name__=='__main__':
    for k,w in F.items():
        lg(w[0]);b=rec[w[0]];unt=zu.get(int(b));s=''
        for a,c in zip(w[1:],w[:-1]): # c flussab, a flussauf
            an=[q for q in kin[c] if q!=a and Lg.get(q,0)>1.0*Lg.get(a,0)+40]
            for q in an:s+=f' | bei {ll(c)} ist Nebenarm laenger: {round(Lg[q])} gegen {round(Lg[a])} km, F{zu.get(int(q))}, E {E[q]:.2f}/{E[a]:.2f}'
        oben=[f'F{zu.get(int(q))}:{round(Lg[q])}' for q in kin[w[-1]]]
        print(f'F{k}',ll(w[0]),'->',ll(w[-1]),'gesamt',round(Lg[w[0]]),'muendet in F',unt,'oben',oben,s)
