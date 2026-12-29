import numpy as np,json,math,sys
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import os
S_='/tmp/g/v36_sicher/'
if not os.path.exists(S_):
    os.makedirs(S_);os.system(f'cp /home/claude/globus/* {S_}; cp /home/claude/reise/*27.json /home/claude/reise/*.yaml {S_}')
Z=np.load('/tmp/g/netz.npz');S,h,oz=Z['S'],Z['h'],Z['oz'];ML=1300/1.6
D=json.load(open('/home/claude/globus/daten.json'));P={w['n']:np.array(w['p'])/np.linalg.norm(w['p']) for w in D['w']}
W,H=4096,2048
lo=np.radians((np.arange(W)+.5)/W*360-180);la=np.radians(90-(np.arange(H)+.5)/H*180);LO,LA=np.meshgrid(lo,la)
X=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).reshape(-1,3)
veg=np.asarray(Image.open(S_+'vegetation.jpg').convert('RGB')).astype(int).reshape(-1,3)
blau=(veg[:,2]-veg[:,0]>45)
kn=blau&(np.abs(np.degrees(LA)).ravel()<80)
k=np.nonzero(kn)[0];d0,c=cKDTree(S).query(X[k]);m=oz[c];k=k[m];c=c[m]
tl=cKDTree(S[~oz]);dl,_=tl.query(X[k]);dl=np.maximum(0,dl*ML-2.2);m=dl<40;k,c,dl=k[m],c[m],dl[m];p=X[k]
hub=2.28*np.sqrt((3*(1.5*p[:,0]**2-.5))**2+(6*p[:,0]*p[:,1])**2)
rng=np.random.default_rng(11);B=rng.normal(size=(24,3));B/=np.linalg.norm(B,axis=1)[:,None]
def nz(q,f,s=0,n=10):
    o=0
    for i in range(n):o=o+np.sin(q@B[(i+s)%24]*f*(1+.23*i)+i*2.1+s)
    return o/n**.5
a59=np.degrees(np.arccos(np.clip(p@P[59],-1,1)))*ML*math.pi/180;a14=np.degrees(np.arccos(np.clip(p@P[14],-1,1)))*ML*math.pi/180
t=h[c]*2000
weit=np.where(t>-60,hub*1.9,np.where(t>-140,hub*.7,0))
ln=np.nonzero(~oz)[0];hl=nd.uniform_filter1d(h,1)[ln[tl.query(p,k=12)[1]]].mean(1)*2000
weit*=np.clip((150-hl)/90,0,1)*np.clip(.75+.45*nz(p,16,7),0,1.25)
# Westseite der Ziegeninsel: Lehm aus den Fluessen, von Hand gesetzt
e=np.array([-P[59][1],P[59][0],0]);e/=np.linalg.norm(e);no=np.cross(P[59],e);dx=(p@e)*ML;dy=(p@no)*ML
west=np.clip((20-dx)/14,0,1)
weit=np.maximum(weit,np.where(a59<75,30*np.exp(-(np.hypot(dx+8,dy+4)/42)**4)*west,0))
weit=np.maximum(weit,np.where(a14<45,11*np.exp(-(a14/30)**4),0))
s=dl/np.maximum(weit*(1+.33*nz(p,70)+.2*nz(p,190,5)),.01)
al=np.clip((1-s)/.22,0,1)*(weit>1.8)
pr=np.abs(nz(p,120,3)+.5*nz(p,260,9));pri=np.clip((.13+.10*np.clip(s,0,1)-pr)/.10,0,1)*np.clip(dl/3,0,1)
# Priele und die tiefe Rinne vor Ziegelstadt
bx=-6-np.linspace(0,60,80);by=2+5*np.sin(np.linspace(0,60,80)/13)
rin=np.min(np.hypot(dx[a59<90][:,None]-bx,dy[a59<90][:,None]-by),1);R=np.zeros(len(k));R[a59<90]=np.clip((1.9-rin)/1.0,0,1)
pri=np.maximum(pri,R);fluss=nd.binary_dilation(((veg[:,2]-veg[:,0]>100)&(veg[:,2]>146)).reshape(H,W),iterations=1).ravel()[k];fe=al*(1-.8*pri)*~fluss
# Halligen
hal=[(-14,-9),(-20,-4.5),(-17,-17),(-25,-12),(-13,12),(-21,9.5),(-27,15),(-16,20),(-7,-20),(-9,-28),(-23,-22)]
HA=np.zeros(len(k));n59=a59<60
for i,(u,v) in enumerate(hal):
    r=1.5+.5*((i*7)%3)/2;f=np.hypot((dx[n59]-u)/1.25,dy[n59]-v)/r*(1+.18*nz(p[n59],300,i));HA[n59]=np.maximum(HA[n59],np.clip((1.25-f)/.5,0,1))
rot=np.clip((95-a59)/40,0,1)[:,None];kor=nz(p,420,2)[:,None]*6
schl=(np.array([146,136,112.])*(1-rot)+np.array([176,108,82.])*rot)+kor
gr=np.array([122,170,84.])+kor
print('Watt km2',round(float((fe*np.cos(np.arcsin(p[:,2]))).sum()*(2*math.pi/W)*(math.pi/H)*1300**2)),'bei 59',round(float((fe*n59).sum())))
np.savez('/tmp/g/watt.npz',k=k,fe=fe,ha=HA,dl=dl,al=al)
for f in('vegetation','karte','zonen','barrieren'):
    im=Image.open(S_+f+'.jpg');q=im.quantization;A=np.asarray(im.convert('RGB')).copy().reshape(-1,3);c0=A[k].astype(float)
    st=.85 if f!='barrieren' else .6;gg=gr if f=='vegetation' else np.median(gr)*0+np.array({'karte':[214,190,130.],'zonen':[236,222,104.],'barrieren':[190,182,152.]}[f])
    c1=c0*(1-st*fe[:,None])+schl*st*fe[:,None];c1=c1*(1-HA[:,None])+gg*HA[:,None];A[k]=c1.clip(0,255).astype(np.uint8)
    Image.fromarray(A.reshape(H,W,3)).save(f'/home/claude/globus/{f}.jpg',qtables=q,subsampling={(1,1):0,(2,1):1,(2,2):2}[im.layer[0][1:3]])
v=Image.open('/home/claude/globus/vegetation.jpg');o=Image.new('RGB',(1500,1000));
for i,n in enumerate((59,14,9,31,56,35)):
    x=(math.degrees(math.atan2(P[n][1],P[n][0]))+180)/360*W;y=(90-math.degrees(math.asin(P[n][2])))/180*H
    o.paste(v.crop((int(x-62),int(y-62),int(x+63),int(y+63))).resize((500,500)),(i%3*500,i//3*500))
o.save('/tmp/watt.png')
for n,w in P.items():
    b=np.degrees(np.arccos(np.clip(p@w,-1,1)))*ML*math.pi/180<30
    if fe[b].sum()>3:print(n,D['w'][n-1]['t'],round(float(fe[b].sum()*1.55)),'qm',round(float(dl[b][fe[b]>.5].max()) if (fe[b]>.5).any() else 0,1),'Meilen breit')
