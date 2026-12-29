# Wege ueber das Sandmeer; unterirdische Fluesse. Schreibt sandwege.json
import os;os.chdir('/tmp/g')
src=open('wege6.py').read();exec(src[:src.index('def tu(a,b,s):')])
Zs=np.load('sandmeer.npz');m,oase=Zs['m'],Zs['oase'];PP=json.load(open('sandmeer_P.json'))
for k_,v_ in PP.items():P[int(k_)-1]=np.array(v_)
Dn=json.load(open('/home/claude/reise/daten_km.json'));NN=json.load(open('/home/claude/reise/namen_km.json'))
sand=m&(oase==0);b2=b2.copy();b2[m]=0
n3=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
KM=2600
erg={}
def lange(v):return float(np.linalg.norm(np.diff(v,axis=0),axis=1).sum())*KM
def neu(a,b):
    c=land.copy();c[sand]=.30*np.exp(.25*0);c[oase>0]=.8
    for q in range(60):
        if q+1 not in(a,b):c[tr.query_ball_point(P[q],math.radians(6.0 if q+1 in(1,15,17,28,34) else 1.7))]+=11
    en=np.minimum(deg(S,P[a-1]),deg(S,P[b-1]));c=c*np.where(sand,1,ufer)+np.where(en>1.0,b2,0)
    if 46 in(a,b) and (1 in(a,b) or 47 in(a,b)):
        o=n3(P[0]-P[45]*(P[0]@P[45]));z=n3(P[45]*np.cos(110/KM)+o*np.sin(110/KM));L_=n3(P[45]+(z-P[45])*np.linspace(0,1,30)[:,None]);c[cKDTree(S).query(L_,k=3)[1].ravel()]=.04
    c=np.ascontiguousarray(c,np.float32);w=weg(c,ix(a),ix(b));v,l=glatt(w,a,b,6,.6)
    s=sand[tr.query(v)[1]]
    # auf dem Sand gerade Linien wie auf See: Abschnitt im Sand stark glaetten
    r=[];i=0
    while i<len(v):
        if s[i]:
            j=i
            while j+1<len(v) and s[j+1]:j+=1
            if j-i>3:r.append([i,j])
            i=j+1
        else:i+=1
    if r:
        g=[r[0]]
        for x_ in r[1:]:
            if x_[0]-g[-1][1]<4:g[-1][1]=x_[1]
            else:g.append(x_)
        r=g
        for i,j in r:
            for _ in range(400):
                u=v.copy();u[i+1:j]=(v[i:j-1]+v[i+2:j+1])/2;ok_=sand[tr.query(n3(u[i+1:j]))[1]]|~sand[tr.query(n3(v[i+1:j]))[1]];f=np.where(np.array([min(gr(n3(p),P[q-1]) for q in(1,15,17,28,34) if q not in(a,b)) for p in u[i+1:j]])>3.6,1,0).astype(bool) if False else np.ones(j-i-1,bool)
                v[i+1:j]=np.where((ok_&f)[:,None],u[i+1:j],v[i+1:j])
        v=n3(v)
    # Serpentinen nur an Land
    j_=tr.query(v)[1];return v,r,j_
E1=[(1,2),(1,11),(1,46),(13,15),(15,21),(15,42),(17,18),(17,20),(17,45),(26,28),(28,29),(28,47),(27,34),(34,36),(34,43),(7,8),(8,12),(46,47),(47,48),(42,47)]
VIA={(28,29):7,(34,36):7,(17,18):7}
def ueber(a,b):
    if (a,b) not in VIA:return neu(a,b)
    q=VIA[a,b];v1,r1,_=neu(a,q);v2,r2,_=neu(q,b);v=np.vstack([v1,v2[1:]]);n1=len(v1)-1;return v,r1+[[i+n1,j+n1] for i,j in r2],tr.query(v)[1]
for a,b in E1:
    v,r,j=ueber(a,b);wa=oz[j].sum();erg[f'{a}-{b}']=dict(v=[[round(float(x),4) for x in p] for p in v],sm=r,km=lange(v))
    print(a,b,'km',round(lange(v)),'Sand',[round(lange(v[i:k+1])) for i,k in r],'Wasser',int(wa),'ueber grosse Fluesse',int((np.diff((FLs&~m)[j].astype(int))==1).sum()))
# unterirdische Laeufe
from scipy.interpolate import CubicSpline
def weich(p,k=70):
    p=n3(np.array(p,float));s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return n3(CubicSpline(s,p)(np.linspace(0,s[-1],k)))
g_=lambda i:n3(np.array(NN['F'][i-1][3]))
f13,f41,f40,f35=g_(13),g_(41),g_(40),g_(35);p15,p17=P[14],P[16]
mitt=lambda a,b,q,s=0:n3(a*(1-q)+b*q+s*np.cross(a,b))
_g=weich([f41[19],mitt(f41[19],p15,.5,.05),p15,mitt(p15,f40[83],.45,.10),f40[83]],140);_k=int(np.argmin(np.linalg.norm(_g-p15,axis=1)));_g[_k]=p15;A1,A2=_g[:_k+1],_g[_k:]
A3=weich([f13[18],mitt(f13[18],p15,.4,-.08),p15],50)
see7=np.array(PP['7']);sj=np.where(see)[0];sj=sj[deg(S[sj],see7)<4];s7=S[sj].mean(0);s7/=np.linalg.norm(s7);print('See bei 7',len(sj),deg(s7,see7))
B1=weich([s7,mitt(s7,f35[47],.35,.05),mitt(s7,f35[47],.7,.04),f35[47]],70)   # vom See bei 7 geradewegs zum Klaren Fluss, nicht mehr durch 17
erg['unter']=[[[round(float(x),4) for x in p] for p in q] for q in(A1,A2,A3,B1)]
# Reisen stromab: 42 -> Fluss -> Versickerung -> 15 ; 18 -> See bei 7 -> 17
fl=np.vstack([f41]);w15=None
kand=[]
for i in(41,15,16):
    f=g_(i);d=deg(f,P[41]);k=int(np.argmin(d));kand.append((float(d[k])*45.4,i,k,len(f)));print('42 zu F',i,round(kand[-1][0]),'Punkt',k,'/',len(f),NN['F'][i-1][1][:50])
f=np.array(Dn['v']['13-18']);print('13-18 naechster Punkt an 7-13',[ (round(float(deg(np.array(p)/np.linalg.norm(p),P[6])*45.4)),) for p in f[::max(1,len(f)//8)]])
v2=np.array(Dn['v']['7-13']);D2=np.linalg.norm(f[:,None]-v2[None],axis=2);i,j=np.unravel_index(D2[len(D2)//6:].argmin(),D2[len(D2)//6:].shape);i+=len(D2)//6
erg['A1km'],erg['B1km']=lange(A1),lange(B1);print('A1',lange(A1),'B1',lange(B1),'F41 bis Versickerung ab Ende',lange(f41[19:]))
g2=np.where(D2.min(1)<.004)[0];print('gemeinsam',g2[[0,-1]] if len(g2) else None,'18 bis dort',lange(f[(g2[-1] if len(g2) else i):]),'von dort bis 7',lange(v2[:D2[(g2[-1] if len(g2) else i)].argmin()+1]))
json.dump(erg,open('sandwege.json','w'))
