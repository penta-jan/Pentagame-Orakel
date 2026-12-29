import os,json,re,shutil,numpy as np;os.chdir('/tmp/g')
F=np.load('fjord.npy',allow_pickle=True).item();A_=F['A'];z0=np.load('v37_sicher/sandmeer.npz');M0=z0['m']
np.savez('sandmeer.npz',m=A_,oase=z0['oase'])
G_='/home/claude/globus/';B='v37_sicher/'
src=open('sandmeer3.py').read().split("im,_=mal('vegetation.jpg'")[0].replace("Q='bilder_v26/'","Q='v37_sicher/'");exec(src)
from PIL import Image
t0=cKDTree(S[A_&~M0]);P13=F['P13'];D0=json.load(open(B+'daten_v27.json'));alt13=np.array(D0['w'][12]['p'],float);alt13/=np.linalg.norm(alt13)
ll=lambda p:(np.degrees(np.arctan2(p[1],p[0])),np.degrees(np.arcsin(p[2])))
def scheibe(A,H,W,ziel,quelle,r0,r1,neu_nicht,seed):
    # Bildstueck um quelle an ziel setzen, weicher unregelmaessiger Rand
    zl,zb=ll(ziel);ql,qb=ll(quelle);r=r1*1.4;y=np.arange(int((90-zb-r)/180*H),int((90-zb+r)/180*H));f=1/np.cos(np.radians(zb));x=np.arange(int((zl-r*f+180)/360*W),int((zl+r*f+180)/360*W));X,Y=np.meshgrid(x,y)
    lo,la=np.radians((X+.5)/W*360-180),np.radians(90-(Y+.5)/H*180);p=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1).reshape(-1,3)
    e=np.degrees(np.arccos(np.clip(p@ziel,-1,1)))*(1+.22*nz(p,14,4,seed));a=np.clip((r1-e)/(r1-r0),0,1)
    if neu_nicht:a=a*(t.query(p)[1]>=0)*(~A_[t.query(p)[1]])
    sx=np.clip(X+int(round((ql-zl)/360*W)),0,W-1).ravel();sy=np.clip(Y-int(round((qb-zb)/180*H)),0,H-1).ravel();X,Y=X.ravel(),Y.ravel()
    A[Y,X]=A[Y,X]*(1-a[:,None])+alt_[sy,sx]*a[:,None]
v30=np.array([np.cos(np.radians(33.3))*np.cos(np.radians(30.3)),np.cos(np.radians(33.3))*np.sin(np.radians(30.3)),np.sin(np.radians(33.3))])
for f,ton in(('vegetation.jpg',(92,89,92)),('karte.jpg',(104,101,104)),('zonen.jpg',(196,128,62)),('barrieren.jpg',(120,112,108))):
    I=Image.open(B+f);q=I.quantization;sub={(1,1):0,(2,1):1,(2,2):2}[I.layer[0][1:3]];alt_=np.asarray(I.convert('RGB')).astype('f4');H,W=alt_.shape[:2];A=alt_.copy()
    if f in('vegetation.jpg','karte.jpg','zonen.jpg'):
        scheibe(A,H,W,P13,alt13,2.0,3.0,True,2);scheibe(A,H,W,alt13,v30,2.7,3.6,False,5)
    if f=='zonen.jpg':Q_=dict((n,(196,128,62)) for n in OA);im,(r,p,d,*_)=mal(f,ton,Q_)
    else:im,(r,p,d,*_)=mal(f,ton)
    e=np.degrees(t0.query(p)[0]);do=np.degrees(cKDTree(S[M0]).query(p)[0]);g=np.clip((1.3-e)/.5,0,1)*np.clip(d/.10+.9,0,1);g=g.reshape(r[1]-r[0],-1)[...,None]
    T=A[r[0]:r[1],r[2]:r[3]];N_=im[r[0]:r[1],r[2]:r[3]];A[r[0]:r[1],r[2]:r[3]]=T*(1-g)+N_*g
    Image.fromarray(A.clip(0,255).astype('u1')).save(G_+f,qtables=q,subsampling=sub);print(f)
for f in 'LTWGK':
    i=Image.open(B+f'g_{f}.png').convert('RGBA');a=np.asarray(i).copy();H,W=a.shape[:2];r,p,d,*_=lage(H,W);A=a[r[0]:r[1],r[2]:r[3]].reshape(-1,4);e=np.degrees(t0.query(p)[0]);k=(d>0)&(e<1.3)
    A[k]=(219,170,60,56) if f=='L' else (0,0,0,0)
    if f=='L':A[(np.abs(d)<.07)&(e<1.3)]=(120,20,20,200)
    a[r[0]:r[1],r[2]:r[3]]=A.reshape(r[1]-r[0],r[3]-r[2],4);Image.fromarray(a,'RGBA').quantize(96,method=2).save(G_+f'g_{f}.png')
