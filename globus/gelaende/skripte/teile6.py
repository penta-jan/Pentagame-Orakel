# Schluchten als eigene Gruppe C, F40 an der Gabelung teilen, Zusammenhang der Fluesse beschreiben
from fluss_mess import *
_L=L
exec(open('bild.py').read().split("Hs=cv2")[0].split("_c=np.where")[0])
f_='/home/claude/globus/namen.json';O=json.load(open(f_));assert len(O['F'])==40
P=Z['P'];w=F[40];g=int(rec[F[13][0]]);i=int(np.where(w==g)[0][0]);F[41]=w[i+1:];F[40]=w[:i+1]
zu={int(j):k for k,x in F.items() for j in x}
for x in F.values():lg(x[0])
dgr=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));km=lambda x:float(st[x].sum());rk=lambda x:int(round(x/50)*50)
def linie(x):
    v=SW[x].copy()
    for _ in range(3):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
    k=sorted(set(range(0,len(v),3))|{len(v)-1});q=v[k]/np.linalg.norm(v[k],axis=1)[:,None];return [[round(float(c),3) for c in y] for y in q]
pkt=lambda x,a:[round(float(c),4) for c in SW[x[int(len(x)*a)]]]
O['F'].append(['','',''])
C=[]
for k in(13,40,41,35,30):
    c=np.where(can[F[k]])[0];C.append((k,F[k][c.min():c.max()+1]))
cn={k:j+1 for j,(k,_) in enumerate(C)}
for k in range(1,42):
    x=F[k];alt=O['F'][k-1];nm=alt[2];d=np.array([dgr(S[x],p).min() for p in P]);ku=[q+1 for q in range(60) if d[q]<1.1];ku.sort(key=lambda q:-np.argmin(dgr(S[x],P[q-1])))
    u=zu.get(int(rec[x[0]]));e=f'mündet in F{u}' if u and u!=k else (alt[1].split(';')[0] if alt[1].split(';')[0][:3] in('mün','ver') else 'Zufluss eines namenlosen Flusses')
    if k==13:e='Unterlauf von F11, mündet in F40'
    if k==40:e='der große Strom zwischen der Gabelung und 19, fließt weiter als F25'
    if k==41:e='der andere Zweig des großen Stroms, trifft bei der Gabelung auf F13'
    if k==30:e='verschwindet unter dem Eis'
    if k==35:e='fließt weiter als F37'
    o=''
    for a,c in zip(x[1:],x[:-1]):
        for q in kin[c]:
            z=zu.get(int(q))
            if q!=a and z and z!=k and Lg.get(int(q),0)>1.12*Lg.get(int(a),0)+60:o=f'; längster Quellfluss ist F{z}'
    O['F'][k-1]=[pkt(x,.5),e+('; an '+kn_ if (kn_:=(', '.join(map(str,ku[:-1]))+' und '+str(ku[-1]) if len(ku)>1 else str(ku[0]) if ku else '')) else '')+(f'; durch die Schlucht C{cn[k]}' if k in cn else '')+o+f'; rund {rk(km(x))} km',nm,linie(x)]
O['C']=[[pkt(x,.14),f'Schlucht von F{k}; rund {rk(km(x))} km','',linie(x),f'F{k}'] for k,x in C]
for c in('F','C'):
    for j,x in enumerate(O[c]):print(c+str(j+1),x[1],'|',x[2])
json.dump(O,open(f_,'w'),ensure_ascii=False,separators=(',',':'))
