import json,math,numpy as np,cv2,sys
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
Z=np.load('netz.npz');S,h,oz,A,rec,P,fi,rg=[Z[k] for k in('S','h','oz','A','rec','P','fi','rg')];n=len(S)
Wd=int(sys.argv[1]) if len(sys.argv)>1 else 2048;Ht=Wd//2
lo=(np.arange(Wd)+.5)/Wd*2*np.pi-np.pi;la=np.pi/2-(np.arange(Ht)+.5)/Ht*np.pi;LO,LA=np.meshgrid(lo,la);Q=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).astype('f4')
t=cKDTree(S);d,j=t.query(Q.reshape(-1,3),k=4,workers=2);w=1/(d+3e-4)**2;w/=w.sum(1,keepdims=True)
f=lambda a:(a[j]*w).sum(1).reshape(Ht,Wd).astype('f4')
# Meer negativ halten, damit die Kueste scharf bleibt
hh=np.where(oz,np.minimum(h,-.004),np.maximum(h,.004));H=f(hh);M=f(np.log(rg));B=np.abs(Q[...,2]);lake=f(((fi-h)>.012)&~oz)
np.savez('raster.npz',H=H,j0=j[:,0].reshape(Ht,Wd))
from scipy.ndimage import map_coordinates
rng=np.random.default_rng(3);G=rng.normal(size=(64,64,64)).astype('f4')
_G3=np.random.default_rng(21).normal(size=(64,64,64)).astype('f4')
def _nn(V,f0,o0):
    q=np.zeros(len(V),'f4')
    for o,a in((0,1.),(1,.55),(2,.3)):q+=a*map_coordinates(_G3,[(V[:,i]*f0*2**o+i*31.7+(o+o0)*17.3)%64 for i in range(3)],order=1,mode='grid-wrap')
    return q
_nb=Z['nb'];_st=np.zeros(n)
for _k in range(_nb.shape[1]):_st=np.maximum(_st,np.abs(h-h[_nb[:,_k]]))
_fl=np.exp(-_st/np.quantile(_st[~oz],.55));_dk=np.degrees(cKDTree(P).query(S)[0]);_ds=np.degrees(cKDTree(S[oz]).query(S)[0])
_am=np.radians(1.15)*(.25+.75*_fl)*np.clip((_dk-.6)/2.5,0,1)*np.clip(_ds/3,0,1)
_ea=np.cross([0,0,1.],S);_ea/=np.maximum(np.linalg.norm(_ea,axis=1),1e-6)[:,None];_no=np.cross(S,_ea)
SW=S+_ea*(_am*_nn(S,13,1))[:,None]+_no*(_am*_nn(S,13,8))[:,None];SW/=np.linalg.norm(SW,axis=1)[:,None]
def fbm(f0,ok):
    z=np.zeros((Ht,Wd),'f4');a=1;su=0
    for o in range(ok):
        z+=a*map_coordinates(G,[(Q[...,i]*f0*2**o+i*31.7+o*17.3)%64 for i in range(3)],order=1,mode='grid-wrap').reshape(Ht,Wd);su+=a;a*=.5
    return z/su
T=Z['T'];q8=float(np.quantile(h[Z['U']>.3],.83));q5=float(np.quantile(h[Z['U']>.3],.35));print('q',q5,q8);s=P[:,2];Tn=T-10*(s**2-1/3)
g=Z['TS']-14*np.maximum(h,0)*.35;TF=f(g);HSF=f(np.clip(Z['HS'],-1,3).astype('f4'))
_c=np.where(Z['can'])[0];_a,_b=SW[_c],SW[rec[_c]];_p=np.concatenate([_a+(_b-_a)*u for u in np.linspace(0,1,7)]);_p/=np.linalg.norm(_p,axis=1)[:,None]
_d=np.degrees(cKDTree(_p).query(Q.reshape(-1,3),distance_upper_bound=.03,workers=2)[0]).reshape(Ht,Wd);_d=np.where(np.isfinite(_d),_d,9);CAN=np.exp(-(_d/.62)**6).astype('f4');H=np.where(H>.02,np.maximum(H-.16*CAN,.015),H)
Hs=cv2.GaussianBlur(H,(0,0),Wd/4096*.9);gy,gx=np.gradient(Hs);cl=np.maximum(np.cos(la),.06)[:,None];k=Wd/4096
sh=1+np.tanh((-gx/cl-gy)*26*k)*.42;sh=np.where(H>0,sh,1)
x=np.clip((M-math.log(450))/(math.log(3100)-math.log(450))+.10*fbm(9,4),0,1)[...,None];kalt=np.clip((12-TF+1.5*fbm(8,4))/8,0,1)[...,None]
mix=lambda a,b,t:a+(b-a)*t
c=lambda *v:np.array(v,'f4')
dry=mix(c(226,190,128),c(190,180,152),kalt);mid=mix(c(178,180,96),c(146,150,112),kalt);wet=mix(c(62,126,66),c(74,106,86),kalt)
K=np.where(x<.5,mix(dry,mid,x*2),mix(mid,wet,x*2-1));H3=H[...,None]
K=mix(K,mix(c(140,112,86),c(126,122,116),kalt),np.clip((H3-q5*.75)/(.6*q8),0,1)*.8)
_fa=lambda K:mix(mix(mix(K,c(150,146,140)*(1+.12*fbm(60,3)[...,None]),f(Z['grau'].astype('f4'))[...,None]*.92),c(238,206,136),f(Z['sand'].astype('f4'))[...,None]*.9),c(236,232,220),f(Z['salz'].astype('f4'))[...,None]);K=_fa(K);sn=np.clip((H3-HSF[...,None]+.05*fbm(16,4)[...,None])/.07,0,1);K=mix(K,c(246,247,248),sn*.95)
K*=sh[...,None]
sea=np.clip(-H3/.55,0,1);se=mix(c(112,184,204),c(24,72,122),sea**.7);K=np.where(H3>0,K,se)
lk=np.clip((lake-.4)*4,0,1)[...,None]*(H3>0);KA=np.clip((2.2-f((Z['TS']-14*np.maximum(fi,0)).astype('f4'))+7*fbm(18,4))*1.5+.5,0,1)[...,None];K=mix(K,mix(c(70,140,178),c(222,234,240),KA),lk)
eis=np.clip((B-.955+.03*fbm(12,4))/.008,0,1)[...,None]*(H3<=0);K=mix(K,c(232,240,245),eis*.85)
K=np.ascontiguousarray(np.clip(K,0,255).astype('uint8'))
lauf=json.load(open('lauf.json'))
def pix(v):return (np.arctan2(v[:,1],v[:,0])+np.pi)/(2*np.pi)*Wd,(np.pi/2-np.arcsin(np.clip(v[:,2],-1,1)))/np.pi*Ht
def fluesse(K):
    X,Y=pix(SW);o=np.where((~oz)&(A>260)&(np.abs(S[:,2])<.997)&(fi-h<.006))[0];o=o[np.argsort(A[o])]
    for i in o:
        r=rec[i];x1,y1,x2,y2=X[i],Y[i],X[r],Y[r]
        if abs(x1-x2)>Wd/2:continue
        cv2.line(K,(int(x1*8),int(y1*8)),(int(x2*8),int(y2*8)),(52,112,160),max(1,int(round(k*(.6+A[i]**.5/42)*(.42 if Z['can'][i] else 1)))),cv2.LINE_AA,3)
    import os
    if os.path.exists('muend.json'):
        for w,e_ in json.load(open('muend.json')):
            w=np.array(w);v=SW[w].copy()
            for _ in range(2):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
            a,b=pix(v);br=k*(1.4+(max(e_,.1)*8264)**.5/42)
            for i in range(len(w)-1):
                f_=1-i/len(w)*.75
                if abs(a[i]-a[i+1])<Wd/2:cv2.line(K,(int(a[i]*8),int(b[i]*8)),(int(a[i+1]*8),int(b[i+1]*8)),(int(40+30*(1-f_)),int(100+60*(1-f_)),int(158+30*(1-f_))),max(1,int(round(br*f_))),cv2.LINE_AA,3)
    for w in lauf.values():
        w=np.array(w);v=SW[w].copy()
        for _ in range(3):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
        a,b=pix(v)
        for i in range(len(w)-1):
            if abs(a[i]-a[i+1])<Wd/2 and not oz[w[i]]:cv2.line(K,(int(a[i]*8),int(b[i]*8)),(int(a[i+1]*8),int(b[i+1]*8)),(40,100,158),max(1,int(round(k*(1.6+A[w[i]]**.5/38)))),cv2.LINE_AA,3)
    return K
if __name__=='__main__':
    K=fluesse(K);cv2.imwrite('karte.jpg',K[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,86])
    V=K.copy();a,b=pix(P)
    for i in range(60):cv2.circle(V,(int(a[i]),int(b[i])),int(11*Wd/2048),(255,255,255),-1);cv2.putText(V,str(i+1),(int(a[i])-9,int(b[i])+5),0,.45*Wd/2048,(0,0,0),1,cv2.LINE_AA)
    cv2.imwrite('vor.png',cv2.resize(V,(2048,1024),interpolation=cv2.INTER_AREA)[...,::-1])
