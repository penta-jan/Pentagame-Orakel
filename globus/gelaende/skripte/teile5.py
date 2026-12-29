src=open('teile3.py').read()
exec(src.split("OUT={};num={}")[0]);OUT={};num={}
exec("def gruppe"+src.split("def gruppe")[1].split("def ltext")[0]);exec("from PIL import Image\nWd,Ht=4096,2048"+src.split("Wd,Ht=4096,2048")[1].split("exec(open('bild.py')")[0]);exec("def bild(lab"+src.split("def bild(lab")[1].split("from PIL import Image")[0])
f_='/home/claude/globus/namen.json';O=json.load(open(f_));vv=np.load('veg.npz')['v']
# Klassen glaetten: Mehrheit der Umgebung, Felder zaehlen zu ihrer urspruenglichen Vegetation
def ruhig(kl,m,r):
    F=[];ks=np.unique(kl[m])
    for c in ks:F.append(glatt(((kl==c)&m).astype(float),r))
    a=ks[np.argmax(F,0)];return np.where(m,a,-1)
def rest(kl,mi):
    # zusammenhaengende Flaechen; kleine gehen im Nachbarn auf oder fallen weg
    l=np.full(n,-1);z=0
    for c in np.unique(kl[kl>=0]):
        k=komp(kl==c)
        for x in np.unique(k[k>=0]):l[k==x]=z;z+=1
    return l
def teilen(l,gr,q):
    # sehr grosse Flaechen an ihren Engstellen und Kaemmen teilen
    aus=l.copy();z=l.max()+1
    for x in np.unique(l[l>=0]):
        m=l==x
        if m.sum()*KM<gr:continue
        d=np.degrees(cKDTree(S[~m]).query(S)[0])*m;d=glatt(d,8)*m;w=schwelle(d,m,lambda p,s:s>q*p or p<1.3)
        for y in np.unique(w[w>=0]):aus[w==y]=z;z+=1
    return aus
def kleinweg(l,mi,weg):
    l=klein(l,int(mi/KM));u,c=np.unique(l[l>=0],return_counts=True)
    for x,k in zip(u,c):
        if k*KM<weg:l[l==x]=-1
    return l
Wm={2:0,3:1,4:2,5:3,6:4};wk=np.full(n,-1)
for a,b in Wm.items():wk[(wild==a)&land&~see]=b
wm=glatt((wk>=0).astype(float),6)>.5;wm&=land&~see&(kom>=0);wk=ruhig(wk,wm,14)
wl=kleinweg(teilen(rest(wk,0),9e5,.80),2.1e5,6e4)
WN=['Nadelwald','Laubwald','kühler Regenwald','Tropenwald','Trockenwald']
ferne=lambda y,g:[q+1 for q in range(60) if dg(S[y['k']],P[q]).min()<g]
kl_=lambda y:np.bincount(np.maximum(vv[y['k']],0),minlength=16)[12]/len(y['k'])
def wtext(y):
    c=np.bincount(wk[y['k']][wk[y['k']]>=0],minlength=5);o_=np.argsort(-c);t_=WN[o_[0]]+(' und '+WN[o_[1]] if c[o_[1]]>.28*c.sum() else '');ku=ferne(y,.6);u=kl_(y);la=collections.Counter(num_L[x] for x in L[y['k']] if x in num_L).most_common(2)
    return t_+('; mit '+kn(ku) if ku else '')+('; zum großen Teil gerodet' if u>.45 else '')+f"; {gros(len(y['k']))}, {lage(mit(y['k']))}"
# Nummern der Laender aus namen.json zurueckgewinnen
num_L={}
for i,x in enumerate(O['L']):num_L[L[t.query(np.array(x[0]))[1]]]=i+1
gruppe('W','Wälder',wl,wtext)
Tm={14:0,15:0,9:1,13:2,8:3,7:3};tk=np.full(n,-1)
for a,b in Tm.items():tk[(wild==a)&land&~see]=b
tk[Z['oase']]=0;tk[(dg(S,V(3,2))<30)&(np.min([dg(S,P[q-1]) for q in(1,15,17,28,34)],0)<2.2)]=2
tm=(glatt((tk>=0).astype(float),6)>.5)&land&(kom==haupt);tk=ruhig(tk,tm,12);tl=kleinweg(teilen(rest(tk,0),1.4e6,.80),4e5,9e4)
for x in np.unique(tl[tl>=0]): # Lava in einem Stueck
    pass
la_=tl==tl[ip[14]];TN=['Sandwüste','Steinwüste','Lavawüste','Steppe']
def ttext(y):
    c=np.bincount(tk[y['k']][tk[y['k']]>=0],minlength=5);ku=ferne(y,.6);return ('Steinwüste und Steppe' if c.argmax()==3 and c[1]>.22*c.sum() else TN[int(c.argmax())])+('; mit '+kn(ku) if ku else '')+f"; {gros(len(y['k']))}, {lage(mit(y['k']))}"
gruppe('T','Wüsten',tl,ttext)
O['W']=OUT['W'];O['T']=OUT['T'];O['S']=O['S'][:20]
sk=komp(glatt(((wild==11)&land).astype(float),5)>.5);u,c=np.unique(sk[sk>=0],return_counts=True)
for x,k in sorted(zip(u,c),key=lambda y:-y[1]):
    if k*KM>6e4:y=dict(k=np.where(sk==x)[0]);ku=ferne(y,2.5);O['S'].append([rd(mitte(y['k'])),'Sumpf; '+('bei '+kn(ku)+'; ' if ku else '')+gros(k)+', '+lage(mit(y['k'])),''])
for c in('W','T'):
    for i,x in enumerate(O[c]):print(c+str(i+1),x[1])
print(O['S'][20:]);json.dump(O,open(f_,'w'),ensure_ascii=False,separators=(',',':'))
bild(wl,'/home/claude/globus/g_W.png',(10,50,15),[(20,110,40),(120,170,30),(0,90,100),(80,140,90),(60,70,20)],105,aussen=True);bild(tl,'/home/claude/globus/g_T.png',(120,60,0),[(240,150,30),(200,70,40),(250,210,60),(150,90,120)],95,aussen=True)
np.savez('teile5.npz',w=wl,t=tl)
