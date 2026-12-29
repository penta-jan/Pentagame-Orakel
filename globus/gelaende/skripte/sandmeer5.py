# Wind: Fahrzeiten der Segelwagen je Richtung und Jahreszeit; Vulkane und Risse abseits der Wege; Hafen 7
import json,re,numpy as np;from scipy.spatial import cKDTree
src=open('/tmp/g/sandmeer4.py').read();E=json.load(open('/tmp/g/sandwege.json'));VIA=('28-29','34-36','17-18')
ns={};code=src[:src.index("y=open(R_+'wege.yaml')")].replace("for k,e in E.items():\n    if not isinstance(e,dict):continue","for k,e in E.items():\n    if not isinstance(e,dict) or k not in('28-29','34-36','17-18'):continue");exec(code,ns);neu=ns['neu'];R_='/home/claude/reise/'
y=open(R_+'wege.yaml').read()
for k in VIA:
    alt=re.search(rf'^  {k}: .*$',y,re.M).group(0);l=neu[k];h=''
    ab=re.search(r'abschnitte: \[\[.*?\]\]',l).group(0);kopf=re.sub(r', paesse: \[\[.*?\]\]','',l)[:-1]
    st=re.search(r', stromab: \{.*?\]\]\}',alt)
    n=dict([('28-29','Über das Steinmeer zum Steinhafen (7), dann durch die Große Wüste.'),('34-36','Über das Steinmeer zum Steinhafen (7), dann nach Norden.'),('17-18','Über den Steinhafen (7), dann am Oasenfluss entlang.')])[k]
    y=y.replace(alt,kopf+f', notiz: "{n}"}}');print(kopf)
D=json.load(open(R_+'daten_v27.json'));N=json.load(open(R_+'namen_v27.json'))
for k,e_ in E.items():
    if isinstance(e_,dict):D['v'][k]=e_['v'];D['sm'][k]=e_['sm']
D['ut']=E['unter']
K=np.load('/tmp/g/klima.npz');Q,U=K['Q'],K['U'];tq=cKDTree(Q)
SEE={k:re.search(rf'^  {k}: .art: (see|ueberfahrt)',y,re.M) for k in D['v']};SEE=[k for k in SEE if SEE[k]]
WK=([0,45,90,125,145,180],[.85,1,1.05,.75,.52,.45],[0,1.5,5,9,12],[.4,.55,1,1.25,1.3]);SK=([0,45,90,125,145,180],[.9,1,1,.68,.52,.46],[0,2,5.5,10,14],[.45,.65,1,1.25,1.15])
def fahrt(k,rueck):
    v=np.array(D['v'][k]);T=np.zeros(12);L=0;ka=SK if k in SEE else WK
    for i,j in ([[0,len(v)-1]] if k in SEE else D['sm'][k]):
        p=v[i:j+1][::-1] if rueck else v[i:j+1];f=np.concatenate([a+(b-a)*np.linspace(0,1,8,endpoint=False)[:,None] for a,b in zip(p[:-1],p[1:])]);f/=np.linalg.norm(f,axis=1)[:,None];ri=np.diff(f,axis=0);l=np.linalg.norm(ri,axis=1);ri/=l[:,None]+1e-12;L+=l.sum();d,ii=tq.query(f[:-1],k=12)
        for m in range(12):
            u=U[m][ii].mean(1);w=np.linalg.norm(u,axis=1);c=np.clip((u*ri).sum(1)/(w+1e-9),-1,1);a=np.degrees(np.arccos(c))   # 0 = Rueckenwind, 180 = Gegenwind
            g=np.interp(a,ka[0],ka[1]);s=np.interp(w,ka[2],ka[3])
            T[m]+=(l/(g*s)).sum()
    return L/T   # Tempo gegenueber 150 km am Tag, je Monat
OA_=(1,15,17,28,34)
for k in list(D['sm']):
    a,b=map(int,k.split('-'))
    if a not in OA_ and b not in OA_:continue
    v_=np.array(D['v'][k]);v_=v_ if a in OA_ else v_[::-1];sm_=D['sm'][k];i0=sm_[0][0] if a in OA_ else len(v_)-1-sm_[-1][1];LO=max(40,int(round(np.linalg.norm(np.diff(v_[:i0+1],axis=0),axis=1).sum()*2600,-1)))
    def f(m):
        seg=eval(re.sub(r'([a-z_]+)',r"'\1'",m.group(1)))
        if b in OA_:seg=seg[::-1]
        if seg[0][1]=='steppe':seg[1][0]+=seg[0][0]-LO;seg[0]=[LO,'steppe','schotter']
        else:seg[0][0]-=LO;seg=[[LO,'steppe','schotter']]+seg
        if b in OA_:seg=seg[::-1]
        return 'abschnitte: ['+', '.join('['+', '.join(map(str,q))+']' for q in seg)+']'
    y=re.sub(rf'^(  {k}: .*?)abschnitte: (\[\[.*?\]\])',lambda m:m.group(1)+f(re.match(r'()',"") if 0 else type('M',(),{'group':lambda self,i:m.group(2)})()),y,count=1,flags=re.M)
wind={}
for k in list(D['sm'])+SEE:
    if k in D['sm'] and not D['sm'][k]:continue
    r=[]
    for q in(0,1):
        t=fahrt(k,q);r.append([round(float(1/np.mean(1/t[[9,10,11,0]])),2),round(float(1/np.mean(1/t[[3,4,5,6]])),2),round(float(1/np.mean(1/np.r_[t[[1,2]],t[[7,8]]])),2)])
    wind[k]=r;print(k,r)
    y,n=re.subn(rf'^(  {k}: .*?)(, wind: \[\[.*?\]\])?(, stromab|, hand|, notiz|\}}$)',lambda m:m.group(1)+f', wind: {r}'+m.group(3),y,count=1,flags=re.M);assert n==1,k
json.dump(wind,open('/tmp/g/wind.json','w'));open(R_+'wege.yaml','w').write(y)
# Pfeile fuer den Globus
rng=np.arange(420)+.5;zz=1-2*rng/420;ph=rng*np.pi*(3-5**.5);pp=np.c_[np.sqrt(1-zz*zz)*np.cos(ph),np.sqrt(1-zz*zz)*np.sin(ph),zz];_,ii=tq.query(pp,k=20)
D['wd']=[[[round(float(a),3) for a in p],[round(float(a),2) for a in U[[10,11]][:,i].mean((0,1))],[round(float(a),2) for a in U[[4,5]][:,i].mean((0,1))]] for p,i in zip(pp,ii)]
# Vulkane (V11-V15 kehren zurueck) und Risse, weit weg von allen Wegen
z=np.load('/tmp/g/sandmeer.npz');m=z['m']&(z['oase']==0);S=np.load('/tmp/g/netz.npz')['S'];PP={int(a):np.array(b) for a,b in json.load(open('/tmp/g/sandmeer_P.json')).items()}
W=[]
for k,s in D['sm'].items():
    v=np.array(D['v'][k])
    for i,j in s:W.append(np.concatenate([a+(b-a)*np.linspace(0,1,10)[:,None] for a,b in zip(v[i:j],v[i+1:j+1])]))
W=np.vstack(W+[np.array(l) for l in D['ut']]);W/=np.linalg.norm(W,axis=1)[:,None];tw=cKDTree(W);tr_=cKDTree(S[~z['m']]);to=cKDTree(np.array([PP[n] for n in(1,15,17,28,34)]))
c=S[m][::5];g=np.degrees(np.minimum.reduce([tw.query(c)[0]*1.0,tr_.query(c)[0]*.8,np.maximum(to.query(c)[0]-np.radians(4.3),0)*1.0]));vu=[]
for _ in range(5):
    i=int(np.argmax(g));vu.append(c[i]);print('Vulkan frei',round(float(g[i]),1),np.degrees([np.arctan2(c[i][1],c[i][0]),np.arcsin(c[i][2])]).round());g=np.minimum(g,np.degrees(np.linalg.norm(c-c[i],axis=1))*.45)
act=[1,0,1,0,1]
D['vk']=[q for q in D['vk'] if not z['m'][cKDTree(S).query(np.array(q[0])/np.linalg.norm(q[0]))[1]]]+[[v.round(4).tolist(),a] for v,a in zip(vu,act)]
for i,(v,a) in enumerate(zip(vu,act)):N['V'][10+i]=[v.round(4).tolist(),('tätig' if a else 'erloschen')+f'; im Steinmeer, {abs(round(float(np.degrees(np.arcsin(v[2])))))}° '+('Nord' if v[2]>0 else 'Süd'),'']
risse=[];rg=np.random.default_rng(5);kand=[]
fr=lambda p:np.degrees(np.minimum.reduce([tw.query(p)[0],tr_.query(p)[0],np.maximum(to.query(p)[0]-np.radians(4.3),0),cKDTree(np.array(vu)).query(p)[0]*.6]))
for _ in range(6000):
    p=c[rg.integers(len(c))];t1=np.cross(p,rg.normal(size=3));t1/=np.linalg.norm(t1);L=rg.uniform(.10,.30);q=np.linspace(-L/2,L/2,26);bg=rg.uniform(-1,1);n_=np.cross(p,t1);zk=np.cumsum(rg.normal(size=26))*.0016;zk-=np.linspace(zk[0],zk[-1],26);l=p+np.outer(q,t1)+np.outer(bg*q*q*1.6+zk,n_);l/=np.linalg.norm(l,axis=1)[:,None];f=fr(l).min()
    if f>1.15:kand.append((L*min(f,2.2),l))
kand.sort(key=lambda t:-t[0])
for s,l in kand:
    if all(np.degrees(cKDTree(r).query(l)[0].min())>4.5 for r in risse):risse.append(l)
    if len(risse)==5:break
N['C']=N['C'][:5]
for l in risse:
    km=np.linalg.norm(np.diff(l,axis=0),axis=1).sum()*2600;N['C'].append([l[13].round(4).tolist(),f'Riss im Steinmeer, abseits aller Wege; rund {round(km,-1):.0f} km','',l.round(3).tolist(),''])
    print('Riss',round(km))
json.dump(dict(v=[v.tolist() for v in vu],a=act,r=[l.tolist() for l in risse]),open('/tmp/g/merkmale.json','w'))
for w in D['w']:
    if w['n']==7:w['t']='Der Steinhafen';w['x']='Großer Hafen für Segelwagen am See, wo das Steinmeer beginnt; Steinmetze, Lagerhäuser, Wagenbauer';w['o']='Ort am See, größter Hafen am Steinmeer'
OX={1:('Gehöft unter Schirmbäumen am Grund eines alten Kraters, ringsum die Felswand','Oase im Steinmeer: ein Krater, dessen Wall die Lava draußen gehalten hat; drei Tore für die Segelwagen','alter Krater, ringsum ein Wall; innen Savanne','Kraterboden, ringsum Felswand'),
15:('Köhlerlichtung im Buschwald am Grund einer tiefen Spalte, am Ufer des Stroms','Oase im Steinmeer: eine Spalte, in der der unterirdische Strom ans Licht kommt','lange grüne Schlucht mitten im schwarzen Lavastein; unten Buschwald und der Große Strom','tiefe Spalte zwischen steilen Wänden'),
17:('Gärten in der Asche am Fuß eines erloschenen Vulkans','Oase im Steinmeer: ein erloschener Vulkan, an dessen Hängen sich die Wolken abregnen','erloschener Vulkan mitten im schwarzen Lavastein; an den Hängen Savanne, oben Asche','Vulkankegel mit Aschehängen'),
28:('Sternwarte auf einem Tafelberg, ringsum blühende Savanne und weit und breit kein anderes Licht','Oase im Steinmeer: ein Tafelberg, den die Lava nicht überflutet hat','Tafelberg hoch über dem schwarzen Lavastein; oben blühende Savanne','Tafelberg mit steilem Rand'),
34:('Reisigsammlerhütten im Gestrüpp, verstreut über ein paar Hügel','Oase im Steinmeer: eine Gruppe von Hügeln, um die die Lava herumgeflossen ist','grüne Hügel wie Inseln im schwarzen Lavastein; darauf Gestrüpp','Hügelgruppe, dazwischen Lavastein')}
EIS={5:('Nordwinter',5),6:('Nordwinter',3),22:('Nordwinter',5),31:('Nordwinter',2),35:('Nordsommer',4)}
for w in D['w']:
    if w['n'] in OX:w['x'],w['o'],w['u'],w['r']=OX[w['n']]
    if w['n'] in EIS and 'geschlossen' not in w['o']:w['o']+=f"; im {EIS[w['n']][0]} rund {EIS[w['n']][1]} Monate wegen Eis geschlossen"
json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False)
