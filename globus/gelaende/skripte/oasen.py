# Fuenf Oasen mit eigenem Charakter. abstand(n,p,nz): Grad bis zum Rand, positiv innen
import numpy as np,json
PP={int(k):np.array(v) for k,v in json.load(open('/tmp/g/sandmeer_P.json')).items()}
UT=[np.array(l) for l in json.load(open('/tmp/g/sandwege.json'))['unter']]
from scipy.spatial import cKDTree
def lokal(n,p):
    v=PP[n];o=np.cross([0,0,1.],v);o/=np.linalg.norm(o);q=np.cross(v,o);return np.degrees(p@o),np.degrees(p@q)
def spalte():   # folgt dem unterirdischen Strom durch 15 hindurch
    a=UT[0];b=UT[1];i=np.radians(4.6);A=a[np.linalg.norm(a-PP[15],axis=1)<i];B=b[np.linalg.norm(b-PP[15],axis=1)<i*1.05];l=np.vstack([A,B[1:]])
    f=np.concatenate([x+(y-x)*np.linspace(0,1,14,endpoint=False)[:,None] for x,y in zip(l[:-1],l[1:])]);return f/np.linalg.norm(f,axis=1)[:,None]
SP=spalte();TS=cKDTree(SP)
HUEGEL=[(0,0,1.9),(1.7,1.4,1.35),(-2.9,1.6,1.0),(1.2,-2.7,1.2),(-2.3,-1.9,.6),(-.9,3.3,.75),(4.3,-.9,.7),(3.6,3.0,.45),(-4.4,-.3,.4)]
def abstand(n,p,nz):
    x,y=lokal(n,p);r=np.hypot(x,y);w=np.arctan2(y,x)
    if n==1:    # alter Krater, verbeult, mit einem Tor, wo eine Piste hindurchfuehrt
        R=3.3+.45*np.cos(2*w+.6)+.35*np.cos(3*w-1)+.7*nz(p,14,5,1);d=R-r;tor=np.zeros(len(p),bool)
        for z in TORE:c,s=np.cos(z),np.sin(z);tor|=(np.abs(-x*s+y*c)<.30+.10*nz(p,60,2,2))&(x*c+y*s>0)
        return d,dict(tor=tor)
    if n==15:   # Spalte
        u,i=TS.query(p);t=i/len(SP);b=(.22+1.25*np.sin(np.pi*np.clip(t,0,1))**.9)*(1+.8*nz(p,30,4,5));u=np.degrees(u);return b-u,dict(fluss=u,t=t)
    if n==17:   # erloschener Vulkan, der Ort liegt am Fuss im Suedwesten
        x2,y2=x-1.3,y-1.0;r2=np.hypot(x2,y2);w2=np.arctan2(y2,x2);R=3.5+.5*np.cos(3*w2+.4)+.35*np.cos(5*w2)+.8*nz(p,13,4,6);return R-r2,dict(r=r2,w=w2,R=R)
    if n==28:   # Tafelberg mit Buchten
        R=2.9+.75*np.cos(2*w-.9)+.4*np.cos(3*w+2);return R-r+1.5*nz(p,17,5,9),{}
    if n==34:   # Huegel, um die die Lava herumgeflossen ist
        d=np.full(len(p),-9.);h=np.zeros(len(p))
        for i,(a,b,R) in enumerate(HUEGEL):
            e=R*(1+.35*nz(p,24,3,20+i)+.55*nz(p,62,4,40+i))-np.hypot((x-a)*(1+.25*(i%2)),(y-b)*(1.2-.25*(i%2)));d=np.maximum(d,e)
        return d,{}

def tore():    # wo die drei Wege den Kraterwall queren
    E=json.load(open('/tmp/g/sandwege.json'));r=[]
    for k in('1-2','1-11','1-46'):
        v=np.array(E[k]['v']);x,y=lokal(1,v);i=int(np.argmax(np.hypot(x,y)>3.6));r.append(float(np.arctan2(y[i],x[i])))
    return r
TORE=tore()
