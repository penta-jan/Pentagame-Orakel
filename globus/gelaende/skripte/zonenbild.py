exec(open('bild.py').read().split("if __name__=='__main__':")[0])
D=json.load(open('neu.json'));qz=np.array([w['q'] for w in D['w']]);far=np.array([[232,140,48],[226,212,92],[92,178,72],[64,164,168],[176,196,232.]])
K0=K.copy();K1=fluesse(K.copy());cv2.imwrite('karte.jpg',K1[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,84])
lg=np.degrees(np.arccos(np.clip(S@P.T,-1,1)));F5=np.stack([cv2.GaussianBlur(f(np.log(np.exp(-(lg[:,qz==j]/8.)**2).sum(1)+1e-250)),(0,0),4)+1.0*fbm(5+.3*j,5) for j in range(5)])
o=np.argmax(F5,0);r_=np.zeros((Ht,Wd),bool);r_[:-1]|=o[:-1]!=o[1:];r_[:,:-1]|=o[:,:-1]!=o[:,1:];ld=H>0
rnd=cv2.GaussianBlur(cv2.dilate((r_&ld).astype('uint8'),np.ones((3,3)))*1.,(0,0),1.1)[...,None]
fl=cv2.GaussianBlur(far[o].astype('f4'),(0,0),1.5)*sh[...,None]**1.15;a=.74*ld[...,None]*(1-.75*sn)
C5=K0.astype('f4')*(1-a)+fl*a;C5=C5*(1-.7*rnd)+np.array([60,48,36.])*.7*rnd;C5=np.where(ld[...,None],C5,K0);C5=C5*(1-lk)+np.array([70,140,178])*lk
C5=fluesse(np.ascontiguousarray(np.clip(C5,0,255).astype('uint8')));cv2.imwrite('zonen.jpg',C5[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,84])
y=((np.pi/2-np.arcsin(P[:,2]))/np.pi*Ht).astype(int);xx=((np.arctan2(P[:,1],P[:,0])+np.pi)/(2*np.pi)*Wd).astype(int)%Wd;print('Farbe passt nicht',[i+1 for i in range(60) if o[y[i],xx[i]]!=qz[i]])
# Kreuzungen des Passwegs
import itertools
v={tuple(map(int,k.split('-'))):np.array(x) for k,x in D['v'].items()};art={w['n']:w['a'] for w in D['w']};E=[tuple(e) for e in json.load(open('/tmp/touren.json'))['E']]
def kr(a,b):
    c=0
    for i in range(len(a)-1):
        n1=np.cross(a[i],a[i+1]);s=b@n1;m=np.where(s[:-1]*s[1:]<0)[0]
        for j in m:
            n2=np.cross(b[j],b[j+1])
            if (a[i]@n2)*(a[i+1]@n2)<0 and a[i]@b[j]>.9:c+=1
    return c
LW=[e for e in E if not {'Kessel','Vulkaninsel'}&{art[e[0]],art[e[1]]}]
print('Pass kreuzt',[(e,f,kr(v[e],v[f])) for e in LW if 8 in e for f in LW if not set(e)&set(f) and kr(v[e],v[f])],'Landwege untereinander',sum(kr(v[e],v[f])>0 for e,f in itertools.combinations(LW,2) if not set(e)&set(f)))

le={tuple(sorted(e)) for e in D['s']};al=[e for e in E if 'Kessel' not in(art[e[0]],art[e[1]])];si=[e for e in al if tuple(sorted(e)) not in le]
print('sichtbar gekreuzt',[(e,f) for e,f in itertools.combinations(si,2) if not set(e)&set(f) and kr(v[e],v[f])])
tk=lambda w:[tuple(e) for e in zip(w,w[1:]+w[:1])];g_=lambda e:v[e] if e in v else v[e[::-1]]
for nm,w in D['t']:
    q=[e for e in tk(w) if 'Kessel' not in(art[e[0]],art[e[1]])];print(nm,'kreuzt sich',[(e,f) for e,f in itertools.combinations(q,2) if not set(e)&set(f) and kr(g_(e),g_(f))])
