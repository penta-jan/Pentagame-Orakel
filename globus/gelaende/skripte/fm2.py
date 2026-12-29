from fluss_mess import *
rg=Z['rg'];lg(F[25][0]);w=F[40]
o=np.where(~oz)[0];o=o[np.argsort(-fi[o])]
Q=np.where(oz,0,np.maximum(rg-350,rg*.06))*4*np.pi*2600**2/n*1e3/3.15e7
rq=Z['rec']
for i in o:
    if rq[i]!=i:Q[rq[i]]+=Q[i]
for a,c in zip(w[1:],w[:-1]):
    for q in kin[c]:
        if q!=a and Lg.get(q,0)>300:print('Zufluss bei',ll(c),'F',zu.get(int(q)),round(Lg[q]),'km gegen',round(Lg[a]),'| Einzug',E[q].round(2),E[a].round(2),'| Wasser',round(Q[q]),round(Q[a]))
# ungezeichneter Oberlauf: laengster Weg ueberhaupt
ln=np.zeros(n)
for i in o:
    r=rq[i]
    if r!=i:ln[r]=max(ln[r],ln[i]+st[i])
c=rec[F[13][0]];print('mit allen Quellbaechen',{zu.get(int(q)):round(ln[q]) for q in np.where((rec==c)&(ln>300))[0]});print('Gesamtstrom bis Meer',round(Lg[F[25][0]]))
