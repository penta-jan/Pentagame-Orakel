# Malt das Steinmeer mit Oasen in alle Karten. Quelle: Bilder in bilder_v26/, Ziel: /home/claude/globus
import os,shutil,json,numpy as np;os.chdir('/tmp/g')
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter
G_='/home/claude/globus/';Q='bilder_v26/'
if not os.path.exists(Q):
    os.mkdir(Q)
    for f in os.listdir(G_):shutil.copy(G_+f,Q+f)
Z=np.load('netz.npz');S=Z['S'];z=np.load('sandmeer.npz');m=z['m'];PP={int(k):np.array(v) for k,v in json.load(open('sandmeer_P.json')).items()}
D=json.load(open(Q+'daten.json'));t=cKDTree(S);tm=cKDTree(S[m]);tn=cKDTree(S[~m])
rng=np.random.default_rng(4);N3=rng.normal(size=(64,64,64)).astype('f4')
def nz(p,f,ok=4,o=0):
    q=0;a=1;s=0
    for i in range(ok):q=q+a*map_coordinates(N3,[(p[:,k]*f*2**i+k*31.7+(i+o)*17.3)%64 for k in range(3)],order=1,mode='grid-wrap');s+=a;a*=.5
    return q/s
import oasen as OZ
OA=(1,15,17,28,34)
MK=json.load(open('merkmale.json')) if os.path.exists('merkmale.json') else None
def punkte(H,W):
    la=(.5-(np.arange(H)+.5)/H)*np.pi;lo=((np.arange(W)+.5)/W-.5)*2*np.pi;y0,y1=int(H*.22),int(H*.76);x0,x1=int(W*.29),int(W*.72);LA,LO=np.meshgrid(la[y0:y1],lo[x0:x1],indexing='ij')
    return (y0,y1,x0,x1),np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).reshape(-1,3)
cache={}
def lage(H,W):
    if (H,W) in cache:return cache[H,W]
    r,p=punkte(H,W);dn=tn.query(p)[0];dm=tm.query(p)[0];d=np.degrees(np.where(dn>dm,dn,-dm))+.10*nz(p,60,3)   # innen positiv
    d=gaussian_filter(d.reshape(r[1]-r[0],-1),1.2).ravel()
    f=nz(p,5,5);g=nz(p,22,4,3);R1=np.abs(nz(p+.03*np.stack([f,g,f],1),7,3,7));grat=np.exp(-(R1/.035)**2)*np.clip(nz(p,4,2,9)*2+.3,0,1);kr=nz(p,150,2,2)
    st=nz(np.stack([p[:,0]*3,p[:,1]*3+.4*f,p[:,2]*30],1),2,3,5)
    o=[(n,np.degrees(np.arccos(np.clip(p@PP[n],-1,1)))*(1+.12*nz(p,14,4,n))/2.1) for n in OA]
    cache[H,W]=(r,p,d,f,g,grat,kr,st,o);return cache[H,W]
GR={1:(150,160,84),15:(92,128,62),17:(168,150,78),28:(158,172,84),34:(132,146,78)}
def mal(name,ton,gruen=None,rand=True):
    im=np.asarray(Image.open(Q+name).convert('RGB')).astype('f4').copy();H,W=im.shape[:2];r,p,d,f,g,grat,kr,st,o=lage(H,W);A=im[r[0]:r[1],r[2]:r[3]].reshape(-1,3)
    alt=A.copy();c=np.array(ton,'f4')+(f*9+g*5+kr*3)[:,None]+(grat*24)[:,None]+np.clip(st,0,2)[:,None]*np.array([9,8,6.])
    c+=np.clip(1-d/.9,0,1)[:,None]*np.array([46,36,18.])*.7       # heller Staub am Ufer
    a=np.clip(d/.10+.5,0,1)[:,None]
    licht_=lambda f_,g_:np.clip((-f_*.7+g_*.7),-1,1)               # Licht von Nordwesten: f_ Gefaelle nach Osten, g_ nach Norden
    for n in OA:                                                   # jede Oase mit eigenem Charakter, siehe oasen.py
        k=np.where(p@PP[n]>np.cos(np.radians(7.5)))[0];q=p[k];s_,ex=OZ.abstand(n,q,nz);x,y=OZ.lokal(n,q);kl=gruen is not None;gg=np.array(GR[n] if not kl else gruen[n],'f4')
        fein=(nz(q,90,4,n)*15+nz(q,300,2,n)*8)[:,None];C=c[k];inn=np.clip(s_/.10,0,1)[:,None];nah_=np.clip(1+s_/.9,0,1)*(s_<0);C=C*(1-.16*nah_)[:,None];wald_=np.array([58,96,46.]);G=gg+fein
        if not kl:G=G+np.clip(nz(q,34,4,n+3)-.1,0,1)[:,None]*(wald_-G)*{1:.9,15:2.2,17:.5,28:.5,34:1.6}[n]
        if n==1:                                                    # Kraterwall: aussen flach, innen steil, im Westen ein Tor
            tor=ex['tor'];w_=np.arctan2(y,x);hoe=np.where(s_>0,np.exp(-(s_/.34)**2),np.exp(-(s_/.62)**2))*(1+.45*nz(q,46,4,1));hoe=np.where(tor,hoe*.08,hoe);li=np.cos(w_-2.35)*np.where(s_>0,-1.15,.75)
            bo=np.clip((s_-.42)/.12,0,1)[:,None];C=C*(1-bo)+G*bo;fe=np.clip(hoe*1.25,0,1)[:,None]*(1-bo);C=C*(1-fe)+(np.array([150,136,118.])+fein*.8)*fe;C+=(hoe*li*66)[:,None]
        elif n==15:
            C=C*(1-inn)+G*inn;kan=np.exp(-((s_+.02)/.10)**2);C+=(kan*np.where(x>0,34,-46))[:,None];wa=np.clip((.17+.10*nz(q,40,3,4)+.22*np.exp(-((ex['t']-.52)/.06)**2)-ex['fluss'])/.05,0,1)*np.clip(s_/.05,0,1);C=C*(1-wa[:,None])+np.array([52,126,178.])*wa[:,None]
        elif n==17:
            r_,w_,R_=ex['r'],ex['w'],ex['R'];hg=np.clip(1-r_/R_,0,1);rin=nz(np.stack([np.cos(w_)*5,np.sin(w_)*5,r_*.3],1),3,4,2);li=np.cos(w_-2.35)*np.clip(r_/.5,0,1);asche=np.clip((hg-.42+.12*rin)/.18,0,1)[:,None];G=G*(1-asche)+(np.array([126,116,110.])+fein*.6)*asche
            G+=(li*34*np.clip(hg*3,0,1)+rin*20*np.clip(hg*3,0,1)*(r_>.5))[:,None];kr_=np.clip((.55-r_*(1+.15*nz(q,40,3,3)))/.10,0,1)[:,None];G=G*(1-kr_)+(np.array([70,62,60.])-(li*40)[:,None])*kr_;C=C*(1-inn)+G*inn
        elif n==28:
            C=C*(1-inn)+(G+10)*inn;w_=np.arctan2(y,x);st=np.exp(-((s_+.10)/.16)**2);C+=(st*(18+66*np.cos(w_-2.35)))[:,None]*np.array([1,.92,.8]);sch=np.exp(-((s_+.42)/.25)**2)*np.clip(-np.cos(w_-2.35),0,1);C*=(1-.42*sch)[:,None]
        else:
            C=C*(1-inn)+G*inn;hu=np.clip(s_/.9,0,1);e_=nz(q+np.array([0,-.006,.006]),46,4,5)-nz(q,46,4,5);C+=(np.clip(e_*2.2,-1,1)*46*hu+hu*8)[:,None];C+=(np.exp(-((s_+.02)/.10)**2)*22)[:,None]
        c[k]=C
    if MK:                                                         # Vulkane und Risse
        rot=name=='barrieren.jpg'
        for i,(v,akt) in enumerate(zip(MK['v'],MK['a'])):
            v=np.array(v);k=np.where(p@v>np.cos(np.radians(4.2)))[0];q=p[k];rel=q-v;e=np.degrees(np.linalg.norm(rel,axis=1))*(1+.16*nz(q,20,4,i));os_=np.cross([0,0,1.],v);no=np.cross(v,os_);phi=np.arctan2(rel@no,rel@os_);R0=2.5+.5*(i%3)
            hg=np.clip(1-e/R0,0,1);licht=np.cos(phi-2.4)*np.clip(e/.35,0,1)*(hg>0)*np.clip(hg*3,0,1);rin=nz(np.stack([np.cos(phi)*4+i,np.sin(phi)*4,e*.35],1),3,3,i)
            c[k]+=(licht*30+hg*16+rin*13*np.clip(hg*2.5,0,1))[:,None];kr_=np.clip((.38-e)/.08,0,1)[:,None];c[k]=c[k]*(1-kr_)+np.array([214,92,40.] if akt else [44,40,42.])*kr_
            if akt:
                st_=np.exp(-((phi-(-.9+i))/(.10+.10*e/3))**2)*np.clip(1-e/2.3,0,1)*(e>.3);c[k]+=st_[:,None]*np.array([110,26,-6.])
        for l in MK['r']:
            l=np.array(l);k=np.where(cKDTree(l).query(p,distance_upper_bound=.05)[0]<.045)[0];f_=np.concatenate([x+(y-x)*np.linspace(0,1,12,endpoint=False)[:,None] for x,y in zip(l[:-1],l[1:])]);u,j=cKDTree(f_).query(p[k]);t_=j/len(f_);br=(.10+.24*np.sin(np.pi*np.clip(t_,0,1))**.7)*(1+.35*nz(p[k],55,3,8));e=np.degrees(u)
            in_=np.clip((br-e)/.05,0,1)[:,None];ra=np.exp(-((e-br-.07)/.07)**2)[:,None];c[k]=(c[k]+ra*30)*(1-in_)+(np.array([110,74,140.]) if rot else np.array([24,20,24.]))*in_
    A[:]=alt*(1-a)+c.clip(0,255)*a
    # dunkler Lavafleck mit Vulkan bei 47
    im[r[0]:r[1],r[2]:r[3]]=A.reshape(r[1]-r[0],r[3]-r[2],3);return im,(r,p,d,o)
im,_=mal('vegetation.jpg',(92,89,92));VP=json.load(open('sandmeer_v.json')) if os.path.exists('sandmeer_v.json') else None
def fleck(im):
    H,W=im.shape[:2];r,p,d,f,g,*_=lage(H,W);q=np.array(VP);e=np.degrees(np.arccos(np.clip(p@q,-1,1)))*(1+.22*nz(p,16,3,4));a=(np.clip((1.05-e)/.35,0,1)*(d<0))[:,None];A=im[r[0]:r[1],r[2]:r[3]].reshape(-1,3);A=A*(1-.8*a)+(np.array([72,68,70.])+g[:,None]*7)*.8*a;im[r[0]:r[1],r[2]:r[3]]=A.reshape(r[1]-r[0],r[3]-r[2],3);return im
sp=lambda im,n:Image.fromarray(im.clip(0,255).astype('u1')).save(G_+n,quality=90)
sp(fleck(im),'vegetation.jpg')
im,_=mal('karte.jpg',(104,101,104));sp(fleck(im),'karte.jpg')
ZF=[(240,154,62),(232,220,106),(120,198,94),(92,188,192),(198,214,242)];q_={w['n']:w['q'] for w in D['w']}
im,_=mal('zonen.jpg',(196,128,62),{n:tuple(int(v*.94) for v in ZF[q_[n]]) for n in OA});sp(im,'zonen.jpg')
im,(r,p,d,o)=mal('barrieren.jpg',(120,112,108),{n:(190,182,152) for n in OA});sp(im,'barrieren.jpg')
# Ueberlagerungen zum Benennen: im Steinmeer nur noch eine Landschaft
from PIL import ImageDraw
for f in 'LTWGK':
    i=Image.open(Q+f'g_{f}.png').convert('RGBA');a=np.asarray(i).copy();H,W=a.shape[:2];r,p,d,*_=lage(H,W);A=a[r[0]:r[1],r[2]:r[3]].reshape(-1,4);k=d>0
    A[k]=(219,170,60,56) if f=='L' else (0,0,0,0)
    if f=='L':A[np.abs(d)<.07]=(120,20,20,200)
    a[r[0]:r[1],r[2]:r[3]]=A.reshape(r[1]-r[0],r[3]-r[2],4);Image.fromarray(a,'RGBA').quantize(96,method=2).save(G_+f'g_{f}.png')
print('gemalt')
