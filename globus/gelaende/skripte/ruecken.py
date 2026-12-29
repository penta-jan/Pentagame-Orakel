import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');S,h,oz,A,rec,nb,lab,haupt=[Z[k] for k in('S','h','oz','A','rec','nb','lab','haupt')];n=len(S);lauf=json.load(open('lauf.json'))
D=json.load(open('dat_v9.json'));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']];dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));t=cKDTree(S)
P0=P.copy();FL={'Großer Strom':(38,37,39,6),'Trockenfluss':(48,44,41,9),'Eisfluss':(54,53,52,50),'Quellfluss':(19,10,25,35),'Klarer Fluss':(57,51,58,60),'Moorfluss':(23,4,32,31)}
sh=np.where((~oz)&oz[nb].any(1))[0];TO=json.load(open('/tmp/touren.json'));N={i:[] for i in range(1,61)}
for a,b in TO['E']:N[a].append(b);N[b].append(a)
frei=lambda q,x,m:np.delete(dg(P,x),q-1).min()>=m
info={}
P[21]=S[17023];info[22]='Hafen mit Fähre an einer Flussmündung'
P[25]=S[689629]
for f,(a,b,c,d) in FL.items():
    m=S[lauf[f][-1]];kn=[x for x in N[d] if art[x-1]=='Küste'][0];o=sh[dg(S[sh],m)<2.3];o=o[np.argsort(dg(S[o],P0[kn-1])+(dg(S[o],m)<1.0)*3)]
    for i in o[:400]:
        if frei(d,S[i],3.5):P[d-1]=S[i];break
    info[d]=f'Hafen an der Mündung ({f})';print(f,d,'zur Muendung',round(float(dg(P[d-1],m)),1),'versetzt',round(float(dg(P[d-1],P0[d-1])),1))
mu=np.where((~oz)&oz[rec])[0];mu=mu[A[mu]>np.quantile(A[~oz],.985)]
for q in(3,16,5,49,56):
    d=dg(S[mu],P[q-1]);o=[i for i in mu[d<9] if frei(q,S[i],5)]
    if o:i=max(o,key=lambda i:math.log(A[i])-.12*dg(S[i],P[q-1]));P[q-1]=S[i];info[q]='Hafen an einer Flussmündung'
    else:info[q]='Hafen'
    print(q,info[q],round(float(dg(P[q-1],P0[q-1])),1))
hk=t.query_ball_point(S[:1],1)  # warm
for q in range(1,61):
    if art[q-1]=='Gebirge' and q not in(26,40,42,47):
        j=np.array(t.query_ball_point(P[q-1],math.radians(5.5)));j=j[(~oz[j])&(h[j]>.08)];mx=np.array([h[x].max() for x in t.query_ball_point(S[j[::1]],math.radians(2.0))]) if len(j)<4000 else None
        sc=np.log(A[j]+1)*.6+2.2*np.clip(mx-h[j],0,.6)-.35*dg(S[j],P[q-1])
        for i in j[np.argsort(-sc)][:3000]:
            if frei(q,S[i],5):P[q-1]=S[i];break
        info[q]='Talausgang'
    if art[q-1]=='Vulkaninsel':
        ins=lab[sh]==lab[t.query(P[q-1])[1]];z=P[[x-1 for x in N[q]]].mean(0);z/=np.linalg.norm(z);c=sh[ins];c=c[dg(S[c],P[q-1])<8];P[q-1]=S[c[np.argmin(dg(S[c],z))]];info[q]='Inselhafen'
info[40]=info[42]=info[47]='Talausgang'
info[26]='Brücke am Talausgang'
for f,(a,b,c,d) in FL.items():info[a]=f'Furt am Oberlauf ({f})';info[b]=f'Brücke am Mittellauf ({f})';info[c]=f'Brücke am Unterlauf ({f})'
info[8]='Passhöhe'
for q in(1,15,34):info[q]='Kessel, wo drei Tunnel zusammenlaufen'
for q in(17,28):info[q]='Kessel mit Flughafen'
Fh={18,20,26,29,45,47}
for q in range(1,61):
    if art[q-1]=='Gebirge':info[q]+=', Flughafen' if q in Fh else ', Tunnelmund' if any(art[x-1]=='Kessel' for x in N[q]) else ', Fuß des Passes'
json.dump({q:[float(x) for x in P[q-1]] for q in range(1,61)},open('ruecken.json','w'));json.dump(info,open('lage.json','w'),ensure_ascii=False)
print('min',min(np.sort(dg(P,x))[1] for x in P),'verschoben im Mittel',round(float(np.degrees(np.arccos(np.clip((P*P0).sum(1),-1,1))).mean()),1));print(info)
