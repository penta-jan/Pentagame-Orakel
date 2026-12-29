import json,math,ctypes,numpy as np,collections,re
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
Z=dict(np.load('netz.npz'));lauf=json.load(open('lauf.json'));L=ctypes.CDLL('./ero.so');c_=lambda a:a.ctypes.data_as(ctypes.c_void_p)
S,nb,dd,h,oz,A,P,fi,T,J,reg60=[Z[k] for k in('S','nb','dd','h','oz','A','P','fi','T','J','reg60')];n,K=nb.shape;tr=cKDTree(S)
D=json.load(open('basis.json'));TO=json.load(open('/tmp/touren.json'));art=[w['a'] for w in D['w']]
deg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
N=collections.defaultdict(list)
for a,b in TO['E']:N[a].append(b);N[b].append(a)
P=np.array([w['p'] for w in json.load(open('dat_v16.json'))['w']]);P/=np.linalg.norm(P,axis=1)[:,None]
import os
if False:
    for q,x in json.load(open('ruecken.json')).items():P[int(q)-1]=np.array(x)/np.linalg.norm(x)
import pickle;KO=pickle.load(open('optw1.pkl','rb'))
rng=np.random.default_rng(5);G=rng.normal(size=(64,64,64)).astype('f4')
def fbm(f0,ok,o0=0):
    q=np.zeros(n,'f4');a=1;s=0
    for o in range(ok):q+=a*map_coordinates(G,[(S[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)],order=1,mode='grid-wrap');s+=a;a*=.5
    return q/s
sl=np.zeros(n);
for k in range(K):sl=np.maximum(sl,np.abs(h-h[nb[:,k]])/dd[:,k])
sl/=np.quantile(sl[~oz],.9);nah=np.degrees(cKDTree(S[oz]).query(S)[0]);vom=np.degrees(cKDTree(S[~oz]).query(S)[0]);see=(fi-h>.006)&~oz
stem=np.concatenate(list(lauf.values()));ds=np.degrees(cKDTree(S[stem]).query(S)[0]);bach=np.zeros(n);bach[(A>300)&~oz]=1
KE=[i for i in range(60) if art[i]=='Kessel'];dk=np.min([deg(S,P[i]) for i in KE],0)
land=(np.exp(.7*fbm(9,3))*(1+2.2*np.clip(sl,0,2.5)+2.5*np.clip(h-.45,0,1.2))*np.where((ds>.35)&(ds<1.3),.6,1)+np.where(oz,400,0)+see*30+(dk<3)*25+(ds<=.3)*2+Z['eis']*60+((h>Z['HS'])&~Z['eis'])*4+Z['grau']*5).astype('f4')
meer=(np.exp(.30*fbm(2.2,2,4))*(1+1.6*np.clip(1-vom/1.8,0,1))+np.where(oz,0,400)+2*(np.abs(S[:,2])>.95)).astype('f4')
rand_=(oz&(~oz[nb]).any(1));meer=(meer+np.where(oz,0,2500)+np.where(rand_,3,0)).astype("f4")
bis=(np.where(oz,meer,np.where(ds<.4,3,land*4))).astype('f4');bis=np.where(Z['insel']&~oz,3000,bis).astype('f4');tun=np.exp(1.5*fbm(5,2,9)).astype('f4')
rec,A_r=Z['rec'],Z['A'];th=np.quantile(A_r[~oz],.995);RV=((A_r>th)|np.isin(np.arange(n),stem))&~oz;RV2=RV.copy();RV2[nb[RV].ravel()]=True;RV2&=~oz
_e=Z['E'];_v=(A_r>0)&(_e>.09)&~oz;TUNR=np.zeros(n,'f4');TUNR[_v]=25;TUNR[nb[_v].ravel()]=np.maximum(TUNR[nb[_v].ravel()],25)
ix=lambda i:int(tr.query(P[i-1])[1])
def weg(c,a,b):
    o=np.zeros(30000,np.int32);m=L.weg(n,K,c_(nb),c_(dd),c_(c),a,b,c_(o),30000);return o[:m][::-1]
def glatt(w,a,b,r,schritt):
    v=S[w].copy();v[0]=P[a-1];v[-1]=P[b-1]
    for _ in range(r):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];m=max(3,int(math.degrees(l[-1])/schritt)+1);q=np.linspace(0,l[-1],m);v=np.stack([np.interp(q,l,v[:,i]) for i in range(3)],1);return v/np.linalg.norm(v,axis=1)[:,None],math.degrees(l[-1])
wv={};lg={};fehl=[]
MU=[{39,6},{41,9},{52,50},{25,35},{58,60},{32,31},{7,13}];UFR={};KAN={};BOOT={};QU={};SER={};E_=Z['E'];recn=Z['rec'];FLs=(A_r>260)&~oz;can_=Z['can']
bar=np.zeros(n,'f4');bar[FLs]=np.where(E_[FLs]<.06,8,np.where(E_[FLs]<.3,50,170))
for w_ in lauf.values():bar[np.array([x for x in w_ if not oz[x]])]=170
for w_,e_ in json.load(open('muend.json')):bar[np.array(w_)]=170
b2=bar.copy()
for k_ in range(K):np.maximum.at(b2,nb[:,k_],np.where(FLs,bar,0))
for q in range(60):
    if art[q] in('Flusstal','Küste') or q+1 in(26,18):b2[tr.query_ball_point(P[q],math.radians(1.1))]*=.05
for nm_,q_ in (('Großer Strom',6),('Trockenfluss',9),('Eisfluss',50),('Quellfluss',35),('Klarer Fluss',60),('Moorfluss',31)):
    x_=np.array([x for x in lauf[nm_] if not oz[x]]);x_=x_[(deg(S[x_],P[q_-1])<4)&(np.min([deg(S[x_],P[k-1]) for k in(39,41,52,25,58,32)],0)>1.1)]
    if len(x_):b2[x_]=3000;y_=nb[x_].ravel();b2[y_[~oz[y_]]]=3000
b2[oz&(b2<100)]=0;b2[can_]=3000;_mz=np.unique(np.concatenate([np.array(w_) for w_,e_ in json.load(open('muend.json'))]));_mz=np.unique(np.r_[_mz,nb[_mz].ravel()]);_mz=_mz[np.min([deg(S[_mz],P[k-1]) for k in range(1,61)],0)>1.1];b2[_mz]=3000;dR=np.degrees(cKDTree(S[FLs]).query(S)[0]);tief_=np.clip(1-(h-.0)/.55,0,1)
ufer=np.where((dR>.25)&(dR<1.15),1-.42*tief_,1).astype('f4')
stl=np.max(np.abs(h[:,None]-h[nb])/dd,1);stl/=np.quantile(stl[~oz],.9)
nav=((FLs&(E_>.045)&~can_&(stl<1.0))|see|Z['kanal'])
for w_ in lauf.values():
    q_=np.array([x for x in w_ if not oz[x]]);nav[q_]=True
    q_=nb[q_].ravel();q_=q_[~oz[q_]];nav[q_[stl[q_]<1.4]]=True
mitte=((FLs&nav)|Z['kanal']);mitte[np.array([x for w_ in lauf.values() for x in w_ if not oz[x]])]=True
muend=oz&(np.degrees(cKDTree(S[~oz]).query(S)[0])<1.6)
segI=np.where(FLs&(recn!=np.arange(n))&~see)[0];SA,SB=S[segI],S[recn[segI]];SN=np.cross(SA,SB);segT=cKDTree(SA)
def querungen(v,a,b,fluss=False):
    o=[]
    for p,q in zip(v[:-1],v[1:]):
        for j in segT.query_ball_point((p+q)/2,math.radians(1.2)):
            m=np.cross(p,q)
            if (SN[j]@p)*(SN[j]@q)<0 and (m@SA[j])*(m@SB[j])<0:
                x=S[segI[j]]
                if min(deg(x,P[a-1]),deg(x,P[b-1]))>.9:o.append((round(float(E_[segI[j]]),2),round(math.degrees(math.asin(x[2]))),round(math.degrees(math.atan2(x[1],x[0])))))
    return o
def serpentinen(v):
    f=[]
    for p,q in zip(v[:-1],v[1:]):
        m=max(1,int(np.degrees(np.linalg.norm(q-p))/.12));f+=[p+(q-p)*u for u in np.arange(m)/m]
    f=np.array(f+[v[-1]]);f/=np.linalg.norm(f,axis=1)[:,None];hh=h[tr.query(f)[1]];hh=np.convolve(np.pad(hh,4,mode='edge'),np.ones(9)/9,'valid');g=np.abs(np.gradient(hh))/math.radians(.12)
    w=np.clip((g-6.5)/3.5,0,1);w=np.convolve(np.pad(w,5,mode='edge'),np.ones(11)/11,'valid')
    if w.max()<.15:return v,0.
    x=np.arange(len(f))*.12;t=np.gradient(f,axis=0);q=np.cross(f,t);q/=np.linalg.norm(q,axis=1)[:,None];en=np.clip(np.minimum(x,x[-1]-x)/.35,0,1);f=f+q*(np.radians(.30)*np.sin(2*np.pi*x/.62)*w*en)[:,None];f/=np.linalg.norm(f,axis=1)[:,None]
    keep=[0]
    for i in range(1,len(f)-1):
        if w[i]>.12 or i-keep[-1]>=6:keep.append(i)
    return f[keep+[len(f)-1]],float((w>.3).mean())
def tu(a,b,s):
    art2={art[a-1],art[b-1]}
    if s:c,ar=meer,'see'
    elif 'Kessel' in art2:q=a if art[a-1]=='Kessel' else b;c,ar=np.exp(1.1*fbm(3.2,2,9+7*KE.index(q-1))).astype('f4')+TUNR,'tunnel'
    elif 'Vulkaninsel' in art2:c,ar=bis,'boot'
    else:c,ar=land,'land'
    c=c.copy();e_=3.2 if ar=='tunnel' else 1.7 if ar!='see' else 1.5
    for q in range(60):
        if q+1 not in(a,b):c[tr.query_ball_point(P[q],math.radians(e_))]+=11 if ar=='land' else 30
    if ar in('land','boot') and not {a,b}&{8,5,26,51,57,58}:
        k_=KO.get((a,b));k_=KO[(b,a)] if k_ is None else k_;c=c+np.where(np.degrees(cKDTree(k_).query(S,distance_upper_bound=.5)[0])>8.0,25,0)*(np.minimum(deg(S,P[a-1]),deg(S,P[b-1]))>4.5).astype('f4')
    if {a,b}=={8,40}:c=np.where(Z['kanal'],.12,c*1.0).astype('f4')
    elif ar=='land':
        if {a,b} in({26,27},{26,53}):c=c-Z['eis']*58
        en=np.minimum(deg(S,P[a-1]),deg(S,P[b-1]));c=c*ufer+np.where(en>1.0,b2,0)
    c=np.ascontiguousarray(c,np.float32);w=weg(c,ix(a),ix(b))
    if ar=='land' and {a,b}!={8,40}:
        lw=float(np.degrees(np.linalg.norm(np.diff(S[w],axis=0),axis=1)).sum());na=min(dR[ix(a)],deg(S[nav],P[a-1]).min());nb_=deg(S[nav],P[b-1]).min()
        if na<1.8 and nb_<1.8 or {a,b} in MU:
            cb_=np.ascontiguousarray(np.where(mitte,.12,np.where(see,.3,np.where(nav,1.3,np.where(muend&({a,b} in MU),.5,np.where(oz,900,np.where(en<1.7,4,300)))))),np.float32);wb=weg(cb_,ix(a),ix(b));an=(~nav[wb]&~muend[wb]&(np.minimum(deg(S[wb],P[a-1]),deg(S[wb],P[b-1]))>1.7)).mean();lb=float(np.degrees(np.linalg.norm(np.diff(S[wb],axis=0),axis=1)).sum())
            if {a,b}=={7,13}:print('SEE7-13',round(float(an),3),lb,lw,round(float(na),2),round(float(nb_),2))
            if an<(.06 if {a,b}=={7,13} else .04) and lb<2.1*lw+3:w=wb;ar='fluss';hb=h[wb];BOOT[f'{a}-{b}']=[round(float(h[ix(a)]),3),round(float(hb.min()),3),round(float(h[ix(b)]),3),round(lb),round(lw)]
    v,l=glatt(w,a,b,{'tunnel':60,'see':150,'boot':25,'fluss':1}.get(ar,5),.3 if ar=='fluss' else .8 if ar!='see' else 1.3)
    if ar in('see','boot'):
        for r_ in ((150,70,35,16,8,3) if ar=='see' else (25,12,6,3)):
            v,l=glatt(w,a,b,r_,1.3 if ar=='see' else .8);f_=np.concatenate([p_+(q_-p_)*np.linspace(0,1,8,endpoint=False)[:,None] for p_,q_ in zip(v[:-1],v[1:])]);f_/=np.linalg.norm(f_,axis=1)[:,None]
            if not (((~oz&(Z['insel']|(ar=='see')))[tr.query(f_)[1]]&(np.minimum(deg(f_,P[a-1]),deg(f_,P[b-1]))>9.6))|((ar=='boot')&(~oz&(ds>.55))[tr.query(f_)[1]]&(np.minimum(deg(f_,P[a-1]),deg(f_,P[b-1]))>1.2))).any():break
        else:print('SEE bleibt',a,b)
    j=tr.query(v)[1];o=oz[j]
    if ar=='see' and (~o)[3:-3].sum()>0:fehl.append((a,b,'Land auf Seeweg',int((~o)[3:-3].sum())))
    if ar=='land' and o.sum()>1:fehl.append((a,b,'Wasser auf Landweg',int(o.sum()),len(o)))
    if {a,b}=={8,40}:
        dk_=np.degrees(cKDTree(S[Z['kanal']]).query(v)[0]);u_=np.where(dk_<.5)[0];KAN[f'{a}-{b}']=[int(u_.min()),int(u_.max())];print('Kanu',KAN,len(v),dk_.round(1).tolist())
    if ar=='land':
        UFR[f'{a}-{b}']=float((dR[tr.query(v)[1]]<1.3).mean())
        QU[f'{a}-{b}']=querungen(v,a,b)
        if {a,b}!={8,40}:
            v,z_=serpentinen(v)
            if z_>0:SER[f'{a}-{b}']=round(z_,2)
    wv[f'{a}-{b}']=[[round(float(x),4) for x in q] for q in v];lg[a,b]=(ar,l)
for a,b in TO['E']:tu(a,b,0)
for a,b in TO['S']:tu(a,b,1)
print('Auffaellig',fehl);print({k:(round(np.mean([l for a,l in lg.values() if a==k]),1),round(max(l for a,l in lg.values() if a==k),1)) for k in('land','boot','see','tunnel')});print('laengste Land',sorted(((round(l),k) for k,(a,l) in lg.items() if a=='land'),reverse=True)[:8])
# Zonen
src=open('/tmp/k/zonen.py').read();s=P[:,2];lat=np.degrees(np.arcsin(s));Tn=T-10*(s**2-1/3);half=J/2*(.35+1.3*np.abs(s))
exec(src[src.index('def koe'):src.index('import collections')]);Nn=reg60
def zone(i):
    k=koe(Tn[i],half[i],Nn[i]);return 'Vulkanwüste, vom Boden erwärmt' if abs(lat[i])>50 and k in('heiße Wüste','Dornsavanne') else k
Kz=[zone(i) for i in range(60)];GR=[('heiße Wüste','Dornsavanne','Vulkanwüste, vom Boden erwärmt'),('Savanne','lichter Trockenwald','Steppe','kalte Wüste'),('tropischer Regenwald','warmer Feuchtwald'),('Laubwald, Wiesen','Nebelwald, kühler Regenwald','kalter Mischwald'),('Taiga','Tundra','Eis')]
sub=np.degrees(np.arcsin(P[:,0]));alt=[w['q'] for w in D['w']]
for i,w in enumerate(D['w']):
    w['p']=[round(float(x),4) for x in P[i]];w['q']=[j for j,x in enumerate(GR) if Kz[i] in x][0];b=round(abs(lat[i]));w['z']=('am Äquator' if b<=3 else f"{b}° {'Nord' if lat[i]>0 else 'Süd'}")+', '+Kz[i]
    f=lambda x:f'{round(x)}°'.replace('-','−').replace('−0°','0°');w['c']=f"Winter {f(Tn[i]-half[i])}, Sommer {f(Tn[i]+half[i])}"+(' (mit Polarnacht und Mitternachtssonne)' if abs(lat[i])>65 else '')
    H_=round(sub[i]);w['h']=('fast senkrecht über dir' if H_>70 else f'{H_}° hoch am Himmel' if H_>13 else 'dicht über dem Horizont' if H_>2 else 'genau auf dem Horizont' if H_>-3 else 'knapp unter dem Horizont, nur sein Schein ist zu sehen' if H_>-13 else 'nie zu sehen')
print('Zone gewechselt',[(i+1,alt[i],w['q'],w['z']) for i,w in enumerate(D['w']) if w['q']!=alt[i]]);print('Polar',[i+1 for i in range(60) if abs(lat[i])>65],'aequator',[i+1 for i in range(60) if abs(lat[i])<=3],'Planet unsichtbar',[i+1 for i in range(60) if sub[i]<-13]);print(collections.Counter(Kz))
GE={'Wetterwand':[47,46,45,43,40,42],'Kahles Gebirge':[20,21,26,27,12,11],'Sonnengebirge':[2,29,36,18,13,7],'Das Kesselland':[1,15,17,28,34,8]}
for g in D['g']:
    if g[0] in GE:v=P[[x-1 for x in GE[g[0]]]].sum(0);g[1]=[round(float(x),4) for x in v/np.linalg.norm(v)]
for f in D['f']:w=lauf[f[0]];f[1]=[round(float(x),4) for x in S[w[int(len(w)*.6)]]]
D['v']=wv;print('Boot',BOOT);print('Querungen',{k:v for k,v in QU.items() if v});print('Serpentinen',SER);json.dump(BOOT,open('boot.json','w'));
MZ=[]
_ld=np.degrees(cKDTree(S[~oz]).query(S)[0]);_ok=np.where(oz&(_ld>.9))[0];_to=cKDTree(S[_ok])
_en=[w_[-1] if oz[w_[-1]] else w_[-1] for w_ in lauf.values()]+[int(x) for x in np.where((~oz)&oz[recn]&(E_>.35)&(A_r>0))[0]]
for x_ in set(_en):
    y_=int(_ok[_to.query(S[x_])[1]]);p_=weg(np.ascontiguousarray(np.where(oz,1,60),np.float32),int(x_),y_)
    if len(p_)>1:MZ.append([[int(q_) for q_ in p_],float(E_[x_] if E_[x_]>0 else E_[nb[x_]].max())])
json.dump(MZ,open('muend.json','w'));json.dump(UFR,open('ufer.json','w'));D['kanu']=KAN;D['s']=[list(e) for e in json.load(open('leise.json'))];D['t']=[['Große Reise',TO['gross']],['Landreise',TO['land']]]
for k_ in list(wv):
    a,b=map(int,k_.split('-'))
    if {a,b}&{17,28}:
        p_,q_=P[a-1],P[b-1];s_=np.cross(p_,q_);s_/=np.linalg.norm(s_);t_=np.linspace(0,1,36);v=np.outer(1-t_,p_)+np.outer(t_,q_);v/=np.linalg.norm(v,axis=1)[:,None];v+=np.outer(np.sin(np.pi*t_)*.07,s_);v/=np.linalg.norm(v,axis=1)[:,None];wv[k_]=[[round(float(x),3) for x in y] for y in v]
json.dump(D,open('neu.json','w'),ensure_ascii=False,separators=(',',':'))
Z['P']=P;np.savez('netz.npz',**Z);json.dump(lauf,open('lauf.json','w'))
