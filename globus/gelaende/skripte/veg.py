exec(open('bild.py').read().split("K=np.where(x<.5")[0])
import sys
D=json.load(open('neu.json'));nb=Z['nb'];zz_=0;zelle=4*math.pi*2600**2/n;dg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)));t=cKDTree(S)
KL=np.load('klima.npz');lt=np.degrees(np.arcsin(S[:,2]))
# Temperatur je Punkt: Kulissenmittel, hoeher = kaelter, Jahresgang aus dem Modell
d_,i_=cKDTree(P).query(S,k=5);w_=1/(d_+.02);w_/=w_.sum(1,keepdims=True);hl=(np.maximum(h[t.query(P)[1]],0)[i_]*w_).sum(1)
Tj=Z['TS']-14*np.maximum(h,0);am=(KL['Tm'].max(0)-KL['Tm'].min(0))/2;amp=.75*am[cKDTree(KL['Q']).query(S)[1]]
dK=np.min(np.stack([dg(S,p) for p in P]),0)
rr=np.exp(np.log(rg)+.35*0);wm=Tj+amp;kl=Tj-amp
r1=np.random.default_rng(8);G2=r1.normal(size=(64,64,64)).astype('f4')
def nz(f0,ok,o0=0):
    q=np.zeros(n,'f4');a=1;s_=0
    for o in range(ok):q+=a*map_coordinates(G2,[(S[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)],order=1,mode='grid-wrap');s_+=a;a*=.5
    return q/s_
rr=rr*np.exp(.5*nz(11,4));Tj=Tj+2.0*nz(9,3,5);see=((fi-h)>.006)&~oz
NAM=['Eis und Fels','Tundra','Nadelwald','Laubwald','Regenwald, kühl','Tropenwald','Trockenwald und Busch','Savanne','Grassteppe','Wüste','Bergweide','Marsch und Mangrove','Kulturland','Lavafeld','Sandwüste','Salzpfanne']
aw=rr/(20*np.maximum(Tj,0)+160)   # Trockenheit
v=np.full(n,3)
v[:]=np.select([wm<4,(wm<11.5),(Tj<6),aw<.62,(aw<.92),(Tj<20)&(aw<1.05),(Tj>=20)&(aw>2.1),(Tj>=20)&(aw>1.35),(Tj>=20),(rr>2300)],[0,1,2,9,8,8,5,6,7,4],3)
v[(v==9)&(nz(17,3,2)>.55)]=8
steil=np.zeros(n)
for k in range(nb.shape[1]):steil=np.maximum(steil,np.abs(h-h[nb[:,k]]))
sq=steil/np.quantile(steil[~oz],.9)
schw=np.maximum(Z['HS'],0);v[(v==0)&(np.abs(lt)<60)]=1;v[(h>Z['HS']-.02)|Z['eis']]=0;bw=np.minimum(schw*.66,q8*.72)
v[(h>bw)&(v!=0)&(aw>.55)&(Tj>1.5)]=10;v[(v!=0)&(wm<7)]=1
kue=np.degrees(cKDTree(S[oz]).query(S)[0]);gross=(A>np.quantile(A[~oz],.985))&~oz;fl=np.degrees(cKDTree(S[gross]).query(S)[0])
v[(kue<1.3)&(h<.035)&(fl<1.1)&(rr>900)&(v!=0)]=11
art=[w['a'] for w in D['w']]
for q in range(60):
    if art[q]=='Gebirge' and Z['T'][q]>=20:
        u=(dg(S,P[q])*(1+.5*nz(12,3,q))<2.3)&~oz;aq=Z['reg60'][q]/(20*Z['T'][q]+160);v[u]=9 if aq<.62 else 8
_ds=np.degrees(cKDTree(S[~Z['sumpf']]).query(S)[0]);v[Z['sumpf']&(_ds>1.6+7*nz(8,4,6))&(v!=0)]=11;v[Z['grau']]=13;v[Z['sand']&(v!=0)]=14;v[Z['oase']&(v!=0)]=7;v[Z['salz']]=15
# Mittelpunkt oder Einsamkeit
N={i:set() for i in range(1,61)}
for a,b in json.load(open('/tmp/touren.json'))['E']:N[a].add(b);N[b].add(a)
art=[w['a'] for w in D['w']];nah=np.array([(np.sort(dg(P,p))[1:]<14).sum() for p in P])
frucht=np.exp(-((Tj-16)/10)**2)*np.clip(aw/1.1,0,1)*np.exp(-np.clip(sq-.25,0,3)*1.5)*np.where((h>.0),1,0)*(.55+.45*np.exp(-np.minimum(fl,kue)/2))
lok=np.array([np.sort(frucht[(dg(S,p)<4)&~oz])[-900:].mean() for p in P])
LG={'Küste':1.25,'Flusstal':1.05,'Vulkaninsel':.55,'Gebirge':.45,'Kessel':.6,'Pass':.4}
z=np.array([LG[a] for a in art])*(.45+.11*nah)*(.35+lok*1.5);z[21]*=.8;zr=z/z.max();rang=np.argsort(np.argsort(-zr))
rad=.8+6.6*zr**1.0
dd=np.stack([dg(S,p) for p in P]);feld=(dd/rad[:,None]).min(0);kult=(~oz)&~see&(v!=0)&(v<13)&(feld+ .55*nz(10,4,9)-.9*(frucht-.45)<1.0)&(frucht>.16)
wildv=v.copy();v[kult]=12
cl=[(236,240,244),(158,160,140),(62,98,88),(92,142,70),(44,104,72),(28,110,52),(150,150,72),(196,186,92),(214,202,132),(232,204,150),(150,166,112),(98,146,122),(222,206,96),(138,134,130),(240,204,128),(238,234,224)]
np.savez('veg.npz',v=v,wild=wildv,see=see,kult=kult)
print('Anteile %',{NAM[k]:round(100*((v==k)&~oz&~see).sum()/(~oz).sum(),1) for k in range(16)})
sn_=json.load(open('seen.json'));out={}
for q in range(60):
    m=(dd[q]<max(2.6,rad[q]*.9))&~oz&~see;c=np.bincount(v[m],minlength=16)/max(m.sum(),1);cw=np.bincount(wildv[m],minlength=16)/max(m.sum(),1);s_=dd[q][see].min()
    out[q+1]=dict(k=round(float(c[12]),2),w=[(NAM[k],round(float(cw[k]),2)) for k in np.argsort(-cw)[:3] if cw[k]>.12],see=round(float(s_),1),zr=round(float(zr[q]),2));print(q+1,D['w'][q]['t'],'|',D['w'][q].get('z'),'| zentral',round(zr[q],2),'Kultur',out[q+1]['k'],out[q+1]['w'],'See' if s_<2.5 else '','|',D['w'][q]['fl'])
json.dump(out,open('umgebung.json','w'),ensure_ascii=False)
if len(sys.argv)>1 and Wd>1500:
    jj=j.reshape(Ht,Wd,4)
    ww=w.reshape(Ht,Wd,4);C=np.zeros((Ht,Wd,3),'f4');cv=np.array(cl,'f4')[v]
    ko=np.where(kult)[0]
    for k in range(4):C+=cv[jj[...,k]]*ww[...,k:k+1]
    ra=np.clip(CAN*(1-CAN)*4,0,1)[...,None];C=C*(1-.8*CAN[...,None])+np.array([150,132,108.])*.8*CAN[...,None];C=C*(1-.55*ra)+np.array([84,70,58.])*.55*ra
    ku=f(kult.astype('f4'))
    # Felder: kleine Zellen mit wechselnder Farbe
    m2=260000;k_=np.arange(m2)+.5;zz=1-2*k_/m2;pp=k_*math.pi*(3-5**.5);F=np.c_[np.sqrt(1-zz*zz)*np.cos(pp),np.sqrt(1-zz*zz)*np.sin(pp),zz]+rng.normal(size=(m2,3))*.0022
    fe=cKDTree(F).query(Q.reshape(-1,3),workers=2)[1].reshape(Ht,Wd);fa=np.array([(226,206,96),(180,190,88),(206,178,84),(150,178,86),(232,220,140),(190,160,88)],'f4')[rng.integers(0,6,m2)][fe]
    wi=np.clip((ku-.45)*8,0,1)[...,None];C=C*(1-wi)+fa*wi
    du=f((v==14).astype('f4'));gr_=f((v==13).astype('f4'));C*=1+(.075*np.sin(Q[...,2]*560+Q[...,1]*200+26*fbm(9,4))*np.clip(.5+1.6*fbm(13,3),0,1)*np.clip(du,0,1)+.24*fbm(75,4)*np.clip(gr_,0,1))[...,None];wald=f(np.isin(v,[2,3,4,5]).astype('f4'));C*=1+(.22*fbm(170,2)*np.clip(wald,0,1))[...,None]
    C*=(1+(sh-1)*.85)[...,None];C+=(6*fbm(60,3))[...,None]
    H3=H[...,None];sea=np.clip(-H3/.55,0,1);se=np.array([112,184,204.])+(np.array([24,72,122.])-np.array([112,184,204.]))*sea**.7;C=np.where(H3>0,C,se)
    lk=np.clip((lake-.4)*4,0,1)[...,None]*(H3>0);KA=np.clip((2.2-f((Z['TS']-14*np.maximum(fi,0)).astype('f4'))+7*fbm(18,4))*1.5+.5,0,1)[...,None];C=C*(1-lk)+(np.array([64,140,184.])*(1-KA)+np.array([222,234,240.])*KA)*lk
    ei=np.clip((B-.955+.03*fbm(12,4))/.008,0,1)[...,None]*(H3<=0);C=C*(1-ei*.85)+np.array([232,240,245.])*ei*.85
    exec("def pix"+open('bild.py').read().split("def pix")[1].split("if __name__")[0]) ;lauf=json.load(open('lauf.json'))
    C=fluesse(np.ascontiguousarray(np.clip(C,0,255).astype('uint8')));cv2.imwrite('vegetation.jpg',C[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,83])
    a,b=pix(P);V=cv2.resize(C,(2000,1000),interpolation=cv2.INTER_AREA)
    for i in range(60):x_,y_=int(a[i]/Wd*2000),int(b[i]/Ht*1000);cv2.circle(V,(x_,y_),9,(255,255,255),-1);cv2.putText(V,str(i+1),(x_-8,y_+4),0,.38,(0,0,0),1,cv2.LINE_AA)
    cv2.imwrite('v.png',V[...,::-1])
