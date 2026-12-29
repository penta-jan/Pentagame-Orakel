exec(open('teile.py').read().split("if __name__")[0])
import cv2
X=np.load('teile1.npz');L,M,G,kom,BU=[X[k].copy() for k in('L','M','G','kom','BU')];haupt=np.bincount(kom[kom>=0]).argmax();main=kom==haupt
u_,c_=np.unique(M[M>=0],return_counts=True);kl_=[x for x,k in zip(u_,c_) if k*KM<2e4]
for x in kl_:k_=np.where(M==x)[0];o_=np.where((M>=0)&(M!=x))[0];M[k_]=M[o_[cKDTree(S[o_]).query(S[k_].mean(0))[1]]]
ser=komp(see);kr=ser[np.where(see)[0][np.argmin(dg(S[see],V(-48,6)))]];L[ser==kr]=L[t.query(P[10])[1]];insel_=main&(dg(S,V(-49.5,6))<4);L[insel_]=L[t.query(P[10])[1]]
D=json.load(open('/home/claude/globus/daten.json'));AN={w['n']:w for w in D['w']};ip=t.query(P)[1]
mit=lambda k:(lambda x:x/np.linalg.norm(x))(S[k].mean(0));rd=lambda p:[round(float(x),4) for x in p]
def gros(k):
    a=k*KM;return f'{a/1e6:.1f} Mio. km²'.replace('.',',',1).replace(' Mio,',' Mio.') if a>=95e4 else f'{int(round(a/1e4)*10)}.000 km²' if a>=2e4 else f'{max(1,int(round(a/1e3)))}.000 km²'
def lage(p):
    a,b=ll(p);return ('am Äquator' if abs(a)<3 else f"{abs(a)}° {'Nord' if a>0 else 'Süd'}")
def reihe(z,start=V(80,-150)):
    # raeumlich zusammenhaengende Nummern
    z=list(z);o=[];c=start
    while z:
        i=int(np.argmin([math.acos(np.clip(x['p']@c,-1,1))+.25*(1-x['p'][2]) for x in z]));c=z[i]['p'];o.append(z.pop(i))
    return o
def mitte(k,q=None):
    # Punkt mit groesstem Abstand vom Rand, nicht auf einer Kulisse
    r=np.zeros(n,bool);r[k]=True;ra=np.where(r&(~r[nb]).any(1))[0];d=cKDTree(S[ra]).query(S[k])[0]*57.3;dk=np.min([dg(S[k],p) for p in P],0);return S[k[np.argmax(np.minimum(d,6)+.8*np.minimum(dk,2.5))]]
kn=lambda z:', '.join(map(str,z)) if len(z)<2 else ', '.join(map(str,z[:-1]))+' und '+str(z[-1])
VN=['Eis','Tundra','Nadelwald','Laubwald','kühler Regenwald','Tropenwald','Trockenwald','Savanne','Grassteppe','Steinwüste','Bergweide','Sumpf','Kulturland','Lavagestein','Sandwüste','Salz'];wild=np.load('veg.npz')['wild']
OUT={};num={}
def veg(k):
    c=np.bincount(wild[k[~see[k]]],minlength=16);return ' und '.join(VN[i] for i in np.argsort(-c)[:2] if c[i]>.18*c.sum())
def gruppe(code,titel,lab,text,keys=None):
    z=[]
    for x in (keys if keys is not None else np.unique(lab[lab>=0])):
        k=np.where(lab==x)[0];z.append(dict(x=x,k=k,p=mitte(k)))
    z=reihe(z);num[code]={y['x']:i+1 for i,y in enumerate(z)};OUT[code]=[[rd(y['p']),text(y),''] for y in z];return z
def ltext(y):
    ku=[q+1 for q in range(60) if L[ip[q]]==y['x']];return ('mit '+kn(ku)+'; ' if ku else 'ohne Kulisse; ')+veg(y['k'])+'; '+gros(len(y['k']))+', '+lage(mit(y['k']))
zl=gruppe('L','Länder',L,ltext)
for i,y in enumerate(zl):
    if y['x']==L[ip[0]]:OUT['L'][i][2]='Das Kesselland'
GT={'Wetterwand':(40,42,43,45,46,47),'Kahles Gebirge':(11,12,20,21,26,27),'Sonnengebirge':(2,7,13,18,29,36)}
def gtext(y):
    s=S[y['k']];d=np.array([dg(s,p).min() for p in P]);na=[q+1 for q in np.argsort(d)[:3] if d[q]<4.5];c=s-s.mean(0);u=np.linalg.svd(c,full_matrices=False)[2][0];le=np.ptp(c@u)*2600
    be=[(np.median(np.sort([dg(s,P[q-1]).min() for q in v])[:2]),k) for k,v in GT.items()];b=min(be);ub=[k for k,v in GT.items() if set(v)&set(na)];b=(0,ub[0]) if len(ub)==1 else b
    return (f'Teil von „{b[1]}“; ' if b[0]<9 and abs(ll(mit(y["k"]))[0])<72 else 'eigener Höhenzug; ')+('bei '+kn(sorted(na))+'; ' if na else '')+f'rund {int(round(le/50)*50)} km lang'
zg=gruppe('G','Gebirge',G,gtext)
bs=set(int(b)+n for b in BU)
def mtext(y):
    ku=[q+1 for q in range(60) if AN[q+1]['a'] in('Küste','Insel','Flusstal') and dg(S[y['k']],P[q]).min()<1.2];return ('Bucht oder Meerenge; ' if y['x'] in bs else 'Lagune; ' if len(y['k'])*KM<2e5 else 'offenes Meer; ')+('mit '+kn(ku)+'; ' if ku else '')+gros(len(y['k']))+', '+lage(mit(y['k']))
zm=gruppe('M','Meere',M,mtext)
for nm,p in D['g']:
    if 'eer' in nm:
        x=M[t.query(np.array(p))[1]]
        if x in num['M'] and not OUT['M'][num['M'][x]-1][2]:OUT['M'][num['M'][x]-1][2]=nm
# Inseln
u,c=np.unique(kom[kom>=0],return_counts=True);gi=[x for x,k in zip(u,c) if x!=haupt and k*KM>5e3]
zi=gruppe('I','Inseln',np.where(np.isin(kom,gi),kom,-1),lambda y:(lambda ku:('mit '+kn(ku)+'; ' if ku else 'unbewohnt; ')+gros(len(y['k']))+', '+lage(mit(y['k'])))([q+1 for q in range(60) if dg(S[y['k']],P[q]).min()<.4 and AN[q+1]['a']=='Insel']))
# Kuesten
ck=np.where(main&oz[nb].any(1))[0];mo=np.where(oz)[0];mn=M[mo[cKDTree(S[mo]).query(S[ck])[1]]];K=np.full(n,-1);K[ck]=L[ck]*1000003+mn%1000003;_,iv=np.unique(K[ck],return_inverse=True);K[ck]=iv
# zusammenhaengend, kurze Stuecke zum Nachbarn
kt=cKDTree(S[ck]);pa=np.array(list(kt.query_pairs(math.radians(.75))))
for _ in range(60):
    kk=K[ck];o=kk[pa[:,0]]==kk[pa[:,1]];cc=cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(pa[o,0],pa[o,1])),(len(ck),len(ck))),False)[1];K[ck]=cc;cn=np.bincount(cc);k=np.argmin(cn)
    if cn[k]>=38:break
    e=pa[(cc[pa[:,0]]==k)!=(cc[pa[:,1]]==k)]
    if not len(e):K[ck[cc==k]]=-1;ck=ck[cc!=k];kt=cKDTree(S[ck]);pa=np.array(list(kt.query_pairs(math.radians(.75))));continue
    z=np.where(cc[e[:,0]]==k,cc[e[:,1]],cc[e[:,0]]);K[ck[cc==k]]=np.bincount(z).argmax()
def ktext(y):
    k=y['k'];ku=[q+1 for q in range(60) if AN[q+1]['a'] in('Küste','Flusstal') and dg(S[k],P[q]).min()<1.3];l_=np.bincount([num['L'][x] for x in L[k] if x>=0]).argmax();mq=M[mo[cKDTree(S[mo]).query(S[k])[1]]];m_=np.bincount([num['M'][x] for x in mq if x in num['M']]).argmax();d=S[k];c=d-d.mean(0);u=np.linalg.svd(c,full_matrices=False)[2][0]
    return f'Küste von L{l_} am M{m_}; '+('mit '+kn(ku)+'; ' if ku else '')+f'rund {int(round(np.ptp(c@u)*2600/50)*50)} km'
z=[]
for x in np.unique(K[K>=0]):
    k=np.where(K==x)[0];z.append(dict(x=x,k=k,p=S[k[np.argmin(dg(S[k],mit(k)))]]))
zk=reihe(z);num['K']={y['x']:i+1 for i,y in enumerate(zk)};OUT['K']=[[rd(y['p']),ktext(y),''] for y in zk]
# Fluesse: Hauptstroeme und groessere Zufluesse
FL=(A>260)&land;frei=FL.copy();lau=json.load(open('lauf.json'));st=[]
for x_ in lau.values():
    for a_,b_ in zip(x_,x_[1:]):rec[a_]=b_
kinder=collections.defaultdict(list)
for i in np.where(FL)[0]:
    if rec[i]!=i:kinder[rec[i]].append(i)
gl_=lambda w:float(np.degrees(np.linalg.norm(np.diff(S[w],axis=0),axis=1)).sum())
def auf(i):
    w=[i]
    while True:
        c=[x for x in kinder[w[-1]] if x not in ws]
        if not c:return w
        x=max(c,key=lambda q:(q in ben,E[q]));w.append(x);ws.add(x)
ws=set();enden=[i for i in np.where(FL)[0] if not FL[rec[i]] or rec[i]==i];enden.sort(key=lambda i:-E[i]);ben=set(i for x in lau.values() for i in x);auftrag=list(enden)
for i in auftrag:
    if i in ws:continue
    ws.add(i);st.append(auf(i))
seit=[]
for i in sorted(np.where(FL)[0],key=lambda q:-E[q]):
    if i not in ws and rec[i] in ws:ws.add(i);seit.append(auf(i))
nahK=lambda w:min(dg(S[w],P[q-1]).min() for q in (3,4,5,18,22,26,36,40,49,56,57))<1.1;st=[w for w in st if gl_(w)>(9 if nahK(w) else 15)]+[w for w in seit if gl_(w)>(12 if nahK(w) else 21)];z=[]
for w in st:
    w=np.array(w);nm='';be=0
    for k,x in lau.items():
        a=np.isin(w,x).sum()
        if a>be and a>45:be,nm=a,k
    z.append(dict(w=w,p=S[w[int(len(w)*.42)]],nm=nm,c=can[w].sum()))
alle_=np.array([i for x in lau.values() for i in x]);z2=[]
for y in z:
    r_=~np.isin(y['w'],alle_);w=y['w'][r_]
    if len(w)>8 and gl_(w)>9:y['w']=w;y['nm']='';y['p']=S[w[int(len(w)*.42)]];y['c']=can[w].sum();z2.append(y)
for k,x in lau.items():
    w=np.array([i for i in x if not oz[i]][::-1]);z2.append(dict(w=w,p=S[w[int(len(w)*.42)]],nm=k,c=0))
z=z2
# grosse Schlucht als eigenes Stueck abtrennen
neu=[]
for y in z:
    w=y['w'];c=np.where(can[w])[0]
    if len(c)>40:
        a,b=c.min(),c.max()
        for q,k in((w[:a],0),(w[a:b+1],1),(w[b+1:],0)):
            if len(q)>4 and gl_(q)>5:neu.append(dict(w=q,p=S[q[len(q)//2]],nm=y['nm'] if not k and q[0]==w[0] else '',c=k,teil=1))
    else:y['c']=0;neu.append(y)
def ftext(y):
    w=y['w'];d=np.array([dg(S[w],p).min() for p in P]);ku=[q+1 for q in range(60) if d[q]<1.1];ku.sort(key=lambda q:-np.argmin(dg(S[w],P[q-1])));r=rec[w[0]]
    e='die Schlucht selbst; ' if y['c'] else 'mündet ins Meer; ' if oz[r] or oz[nb[w[0]]].any() else 'versiegt in der Salzpfanne; ' if dg(S[w[0]],V(17.8,48.7))<3 else 'mündet in einen See; ' if see[r] or see[nb[w[0]]].any() else 'verschwindet unter dem Eis; ' if eis[nb[w[0]]].any() else 'Zufluss; ' if FL[r] else ''
    return e+('an '+kn(ku)+'; ' if ku else '')+f'rund {int(round(gl_(w)*45.4/50)*50)} km'
zf=reihe(neu);OUT['F']=[[rd(y['p']),ftext(y),y['nm']] for y in zf]
# Muendungen
z=[]
for y in zf:
    w=y['w'];i=w[0]
    if y['c'] or not (oz[rec[i]] or oz[nb[i]].any()):continue
    if any(dg(S[i],q['p'])<2.5 for q in z):continue
    z.append(dict(p=S[i],f=[id(q) for q in zf].index(id(y))+1))
zd=reihe(z);OUT['D']=[[rd(y['p']),f"Mündung von F{y['f']}"+(lambda ku:'; bei '+kn(ku) if ku else '')([q+1 for q in range(60) if dg(P[q],y['p'])<3.6]),''] for y in zd]
# Seen
u,c=np.unique(ser[ser>=0],return_counts=True);z=[dict(x=x,k=np.where(ser==x)[0]) for x,k in zip(u,c) if k*KM>5e3]
for y in z:y['p']=mitte(y['k'])
zs=reihe(z);OUT['S']=[[rd(y['p']),('Kratersee; ' if y['x']==kr else '')+(lambda ku:'nahe '+kn(ku)+'; ' if ku else '')([q+1 for q in range(60) if dg(S[y['k']],P[q]).min()<4])+gros(len(y['k']))+', '+lage(y['p']),''] for y in zs]
vk=json.load(open('vulkane.json'));z=reihe([dict(p=np.array(p),a=a) for p,a in vk]);OUT['V']=[[rd(y['p']),('tätig' if y['a'] else 'erloschen')+(lambda q:f'; bei {q+1}' if dg(P[q],y['p'])<6 else '; im Kesselland')(int(np.argmin(dg(P,y['p']))))+', '+lage(y['p']),''] for y in z]
print({k:len(v) for k,v in OUT.items()})
for k,v in OUT.items():
    for i,x in enumerate(v[:60]):print(k+str(i+1),x[1],'|',x[2])
json.dump(OUT,open('/home/claude/globus/namen.json','w'),ensure_ascii=False,separators=(',',':'))
# Grenzbilder
Wd,Ht=4096,2048;lo=(np.arange(Wd)+.5)/Wd*2*np.pi-np.pi;la=np.pi/2-(np.arange(Ht)+.5)/Ht*np.pi;LO,LA=np.meshgrid(lo,la);Q=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).reshape(-1,3);jj=t.query(Q,workers=2)[1].reshape(Ht,Wd)
exec(open('bild.py').read().split("_am=np")[0].split("rng=np.random.default_rng(3)")[0][-0:] if False else '')
def bild(lab,datei,linie,toene,fuell,aussen=True,breit=1):
    q=lab[jj];u=np.unique(q);best=np.full((Ht,Wd),-1.,'f4');arg=np.full((Ht,Wd),-1,int)
    for x in u:
        b=cv2.GaussianBlur((q==x).astype('f4'),(0,0),4.5);m=b>best;best[m]=b[m];arg[m]=x
    if not aussen:arg=np.where(q<0,-1,np.where(arg<0,q,arg))
    r=np.zeros((Ht,Wd),bool);r[1:]|=arg[1:]!=arg[:-1];r[:,1:]|=arg[:,1:]!=arg[:,:-1]
    if not aussen:
        l2=(arg<0);s_=cv2.dilate(l2.astype('uint8'),np.ones((3,3)))>0;r&=~s_
    r=cv2.dilate(r.astype('uint8'),np.ones((3,3)),iterations=breit).astype('f4');r=cv2.GaussianBlur(r,(0,0),.8)
    # Nachbarfarben verschieden
    na=collections.defaultdict(set)
    for a,b in((arg[1:],arg[:-1]),(arg[:,1:],arg[:,:-1])):
        w=a!=b
        for x,y in set(zip(a[w].tolist(),b[w].tolist())):na[x].add(y);na[y].add(x)
    f={}
    for x in sorted(u,key=lambda x:-len(na[x])):
        if x<0:continue
        v=[i for i in range(len(toene)) if i not in {f.get(y) for y in na[x]}];f[x]=v[0] if v else 0
    C=np.zeros((Ht,Wd,4),'f4')
    for x in f:
        m=arg==x;C[m]=(*toene[f[x]],fuell)
    al=r*.95;C[...,:3]=C[...,:3]*(1-al[...,None])+np.array(linie)*al[...,None];C[...,3]=np.maximum(C[...,3],al*255);Image.fromarray(np.clip(C,0,255).astype('uint8'),'RGBA').quantize(96,method=2).save(datei)
from PIL import Image
T_=[(220,60,60),(60,110,220),(240,170,40),(150,70,190),(40,160,90),(230,110,170)]
bild(L,'/home/claude/globus/g_L.png',(120,20,20),T_,46,aussen=False,breit=1);bild(G,'/home/claude/globus/g_G.png',(90,40,0),[(150,70,20),(220,120,40),(110,60,60),(200,90,90)],95);bild(M,'/home/claude/globus/g_M.png',(235,250,255),[(90,200,255),(30,90,200),(120,120,255),(40,190,170),(200,220,255)],60,aussen=False,breit=1)
C=np.zeros((Ht,Wd,4),'uint8');X=((np.arctan2(S[:,1],S[:,0])+np.pi)/(2*np.pi)*Wd);Y=(np.pi/2-np.arcsin(np.clip(S[:,2],-1,1)))/np.pi*Ht
for i,y in enumerate(zk):
    for k in y['k']:
        ze=max(math.cos(math.asin(S[k][2])),.08);cv2.ellipse(C,(int(X[k]),int(Y[k])),(max(2,int(3.2/ze)),4),0,0,360,(*T_[i%6],235),-1)
Image.fromarray(C,'RGBA').quantize(32,method=2).save('/home/claude/globus/g_K.png')
np.savez('fl.npz',**{str(i):y['w'] for i,y in enumerate(zf)})
