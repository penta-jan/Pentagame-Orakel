import json,math,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
Z=dict(np.load('netz_v16.npz'));S,h,oz,A,rec,E,can,fi,nb=[Z[k].copy() for k in('S','h','oz','A','rec','E','can','fi','nb')];n=len(S);t=cKDTree(S)
D=json.load(open('dat_v16b.json'));P=np.array([w['p'] for w in D['w']],float);P/=np.linalg.norm(P,axis=1)[:,None]
dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));V=lambda la,lo:np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)),math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la))])
lat=np.degrees(np.arcsin(S[:,2]));lon=np.degrees(np.arctan2(S[:,1],S[:,0]));ll=lambda i:(round(lat[i],1),round(lon[i],1))
G=np.random.default_rng(77).normal(size=(64,64,64)).astype('f4')
def nz(f0,ok,o0=0):
    q=np.zeros(n);a=1;s=0
    for o in range(ok):q+=a*map_coordinates(G,[(S[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)],order=1,mode='grid-wrap');s+=a;a*=.5
    return q/s
def lauf(i):
    w=[int(i)]
    while not oz[w[-1]] and rec[w[-1]]!=w[-1] and len(w)<4000:w.append(int(rec[w[-1]]))
    return w
L=json.load(open('lauf_v16.json'))
# --- Klarer Fluss = grosser Strom bis 60
ende=np.where(can&~can[rec]&(dg(S,V(-15,80))<14)&(E>4))[0];g=ende[np.argmax(E[ende])];w=lauf(g);print('Schluchtende',ll(g),'E',E[g].round(2),'Muendung',ll(w[-1]))
alt=[i for i in L['Klarer Fluss'] if not oz[i]];A[alt]=np.minimum(A[alt],E[alt]*8264);L['Klarer Fluss']=w
s=np.r_[0,np.cumsum(np.degrees(np.linalg.norm(np.diff(S[w],axis=0),axis=1)))];print('Laenge',s[-1].round(1),'60 Abstand',dg(S[w],P[59]).min().round(2))
for q,x in((57,1.3),(51,.45*s[-1]),(58,s[-1]-6.5)):P[q-1]=S[w[int(np.argmin(abs(s-x)))]]
land=~oz;kue=np.degrees(cKDTree(S[oz]).query(S)[0])
# 5: Hafen weiter suedlich an derselben Kueste
k=np.where(land&(oz[nb]).any(1)&(dg(S,V(73,-152))<4))[0];P[4]=S[k[np.argmin(dg(S[k],V(73,-152)))]]
# 26: Talausgang am Suedfuss des Kraterrands, wo es noch Wald gibt
k=np.where(land&(A>260)&(lat<-61.5)&(lat>-66.5)&(lon>-38)&(lon<-5)&(h<.35))[0];sc=E[k]-.03*np.abs(lat[k]+63.5)+.4*np.minimum(h[k],.2);P[25]=S[k[np.argmax(np.where(dg(S[k],P[18])>8,sc,-9))]]
for q in(57,51,58,5,26):j=t.query(P[q-1])[1];print(q,ll(j),'h',h[j].round(3),'E',E[j].round(2),'naechste',np.argsort(dg(P,P[q-1]))[1:4]+1,np.sort(dg(P,P[q-1]))[1].round(1))
# --- Endorheischer Fluss und Salzpfanne in der Wueste
k=np.where(land&(A>260)&(lat>8)&(lat<22)&(lon>43)&(lon<56))[0];j=k[np.argsort(-E[k])[:400]];st=np.where(land&(dg(S,V(14,52))<5)&(A>260))[0];st=st[np.argmax(E[st])];w2=lauf(st)
sal=st
print('Wuestenfluss bei',ll(st),E[st].round(2),'weiter',[ll(i) for i in w2[::25]][:12])
d0=dg(S,S[st])
r=[i for i in w2 if dg(S[i],V(2,45))>9 and lon[i]>38 and lat[i]>4];A[r]=0;can[r]=False
u=land&(lat>7)&(lat<18)&(lon>30)&(lon<51)&(A>0)&(dg(S,S[st])>1);
# Reste zwischen Salzpfanne, 7 und Kesselland loeschen, aber nicht den Fluss 13-7
def oben(i):return E[i]
halt=np.zeros(n,bool);x=t.query(V(28,45))[1]
for q0 in(13,18):
    c=np.where(land&(A>260)&(dg(S,P[q0-1])<2.5))[0]
    if len(c):
        for i in lauf(c[np.argmax(E[c])]):halt[i]=True
ab7=halt&(dg(S,P[6])>3.2)&(lat<18)&(lat>5)&(lon>28);A[ab7]=0;halt&=~ab7
u&=~halt&~((fi-h)>.006);A[u]=0;can[u]=False
# --- Temperatur auf Meereshoehe
T,s_=Z['T'],P[:,2];Tn=T-10*(s_**2-1/3);hp=np.maximum(h[t.query(P)[1]],0);LA=14.
T0=lambda z:28-35*np.abs(z)**2.8
re=np.clip(Tn+LA*hp-T0(s_),-14,18);warm=[11,19,20,26,42,46];TS=T0(S[:,2]);zu=np.zeros(n);ge=np.full(n,.35)
for q in range(60):
    d=dg(S,P[q]);
    if q in warm:continue
    g_=np.exp(-(d/7.)**2);zu+=g_*re[q];ge+=g_
TS=TS+zu/ge+1.5*nz(9,3)
for q in warm:
    d=dg(S,P[q])*(1+.4*nz(12,3,q));g_=np.exp(-(d/2.3)**4);TS=TS*(1-g_)+(Tn[q]+LA*np.maximum(h,0))*g_
HS=(TS+1+np.where(lat>0,8,2.5)*np.clip((np.abs(lat)-42)/14,0,1))/LA
# --- Eisschilde
dP=np.min([dg(S,p) for p in P],0);gr=np.where(land&(E>1)&(A>0))[0];dgr=np.degrees(cKDTree(S[gr]).query(S)[0])
sued=land&(lat<-71.5+4*nz(6,4,3))&(dP>3.5);nord=land&(lat>76+4*nz(6,4,5))&(dP>4)&(dgr>1.6)
eis=sued|nord;A[sued]=0;can[sued]=False;A[nord&(E<1)]=0;HS[eis]=-1;h[eis]=np.maximum(h[eis],.05)
for _ in range(14):
    m=h[nb].mean(1);h[eis]=.5*h[eis]+.5*np.where(oz[nb].any(1),h,m)[eis]
h[eis]+=.12*np.clip(kue[eis]/4,0,1)
klein=land&(h>HS)&(E<1.5)&~can;A[klein&(A>0)]=0
# --- Kesselland: grauer Fels, Kulissen als gruene Einbrueche
KE=[1,15,17,28,34];dK=np.min([dg(S,P[q-1]) for q in KE],0);dx=dg(S,V(3,2))
moor=Z['sumpf'];dm=np.degrees(cKDTree(S[moor]).query(S)[0]);bk=dK*(1+.35*nz(16,3,2))
grau=land&(dx+12*nz(4,5,7)+5*nz(18,3,1)<27)&(bk>1.7)&(dm>1.2)&(dg(S,P[7])>3.2+2*nz(12,3,9))
gl=np.exp(-(bk/1.75)**8);h-=.2*gl;fi[(gl>.01)&~((fi-h)>.3)]=h[(gl>.01)&~((fi-h)>.3)];h[land]=np.maximum(h[land],.012);fi=np.where(land&(bk<2.4),h,fi)
# --- Sandwueste im Sonnengebirge
se=((fi-h)>.006)&land;fl=np.where(land&(A>260)&(E>.045))[0];dfl=np.degrees(cKDTree(S[fl]).query(S)[0]);y=(lat-12)/15;x=(lon-55)/17
stl=np.zeros(n)
for k in range(8):stl=np.maximum(stl,np.abs(h-h[nb[:,k]]))
sand=land&(np.sqrt(x*x+y*y)+.42*nz(5,4,11)<1)&(h<.95)&~se&(dP>1.5)&(dg(S,P[6])*(1+nz(12,3,8))>3.6)
oase=sand&(dfl<.75);salz=land&(dg(S,S[st])*(1+.5*nz(14,3,4))<1.7);sand&=~oase&~salz;grau&=~sand
# --- Vulkane
rg=np.random.default_rng(4);fluss=np.where(land&(A>260))[0];df=np.degrees(cKDTree(S[fluss]).query(S)[0]);VK=[]
def berg(ort,um,r,hh,akt,ins=0,mind=1.5):
    k=np.where(land&(dg(S,ort)<um)&(dP>r*.55+(1.1 if not ins else .9))&(kue>(r*.55 if not ins else .5))&(df>(r*.6 if not ins else .3))&~se&~eis)[0]
    k=np.array([i for i in k if all(dg(S[i],S[j])>mind for j,_,_ in VK)])
    if not len(k):print('kein Platz',ort.round(2),um);return
    i=k[np.argmin(dg(S[k],ort)-2*h[k]*(ins>0))];d=dg(S,S[i])*(1+.10*nz(20,2,len(VK)));b=float(np.median(h[(d<r)&land]));m=land&(d<r);z=d[m]/r
    ke=hh*(1-z)**1.35;kr=.16;ke=np.where(z<kr,hh*(1-kr)**1.35-hh*.30*(1-z/kr),ke);h[m]=np.maximum(h[m]*np.clip(z*1.3,0.0 if not ins else .4,1),0)*1+(b*(1-np.clip(z*1.3,0,1)) if not ins else 0)+ke;fi[m]=h[m];VK.append((int(i),r,akt))
for a in((24,5,1.9,.6,1),(14,7,1.8,.55,0),(33,5,1.6,.5,1),(55,6,1.7,.5,0),(59,7,1.9,.6,1),(30,7,1.6,.45,0)):berg(P[a[0]-1],*a[1:],ins=1)
for la,lo,r,hh,ak in((14,-8,2.6,.45,1),(-9,14,2.5,.4,0),(4,24,2.7,.5,1),(-1,-24,2.4,.4,0),(-17,-14,2.4,.45,1)):berg(V(la,lo),7,r,hh,ak)
for q,um,r,hh,ak in((47,7,1.9,.5,1),(46,6,1.8,.5,0),(43,6,1.8,.5,1),(2,7,1.9,.55,1),(29,7,1.8,.5,0),(27,6,1.8,.5,1),(21,6,1.7,.45,0),(20,6,1.8,.5,0),(12,6,1.7,.5,0),(19,8,1.7,.5,1),(22,12,1.8,.5,0)):berg(P[q-1],um,r,hh,ak)
print('Vulkane',len(VK),[ll(i) for i,_,_ in VK])
grau|=land&np.any([dg(S,S[i])*(1+.5*nz(18,3,q))<r*(.75 if a else .4) for q,(i,r,a) in enumerate(VK)],0)&(dP>.8)
print('Anteile Land %',{k:round(100*v.sum()/land.sum(),1) for k,v in dict(sand=sand,grau=grau,eis=eis,salz=salz).items()})
Z.update(h=h,fi=fi,A=A,can=can,P=P,TS=TS,HS=HS,eis=eis,grau=grau,sand=sand,oase=oase,salz=salz);np.savez('netz.npz',**Z);json.dump(L,open('lauf.json','w'))
for i,w_ in enumerate(D['w']):w_['p']=[float(v) for v in P[i]]
json.dump(D,open('dat_v16.json','w'));json.dump([[[round(float(v),4) for v in S[i]],a] for i,_,a in VK],open('vulkane.json','w'))
