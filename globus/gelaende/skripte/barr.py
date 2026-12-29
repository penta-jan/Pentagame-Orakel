exec(open('bild.py').read().split("K=np.where(x<.5")[0].replace("sh=1+","sh=1+"))
import scipy.sparse as sp,scipy.sparse.csgraph as cg
D=json.load(open('neu.json'));nb=Z['nb'];K_=nb.shape[1];art=[w['a'] for w in D['w']];deg=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1)))
z=np.abs(S[:,2]);schw=np.maximum(Z['HS'],0)
fels=(~oz)&((h>schw)|Z['eis'])
KE=[i for i in range(60) if art[i]=='Kessel'];dk=np.min([deg(S,P[i]) for i in KE],0)
gl=Z['grau']&(deg(S,np.array([1.,0,0]))<34)&(dk>1.9)
v8=np.concatenate([np.array(D['v'][k]) for k in D['v'] if '8' in k.split('-')]);gl&=np.degrees(cKDTree(v8).query(S)[0])>1.6
rand=(~oz)&(dk>1.9)&(dk<2.8);packeis=oz&(z>.955)
can=Z['can'];sl_=(~oz)&(np.degrees(cKDTree(S[can]).query(S)[0])<.45)
sperre=fels|gl|rand|packeis|sl_
for q in range(60):
    if art[q]!='Kessel':sperre&=~((deg(S,P[q])<1.)&~oz)
a=np.repeat(np.arange(n),K_);b=nb.ravel()
def teile(m):
    o=m[a]&m[b];return cg.connected_components(sp.coo_matrix((np.ones(o.sum()),(a[o],b[o])),(n,n)),False)[1]
ix=t.query(P)[1]
def zeig(nm,m):
    l=teile(m);d={}
    for q in range(60):d.setdefault(l[ix[q]] if m[ix[q]] else -q-1,[]).append(q+1)
    print(nm,[v for v in d.values()])
zeig('zu Land',(~oz)&~sperre);zeig('mit Schiff',~sperre);zeig('nur Fels als Sperre, zu Land',(~oz)&~fels);print('Anteil Landflaeche Fels',round((fels.sum()/(~oz).sum())*100,1),'Glut',round(gl.sum()/(~oz).sum()*100,1))
# Welche direkten Wege queren Sperren
for k_v,v in D['v'].items():
    x_,y_=map(int,k_v.split('-'));i=t.query(np.array(v))[1]
    if 'Kessel' in(art[x_-1],art[y_-1]):continue
    c=fels[i][1:-1].mean()
    if c>.12:print('  ueber den Grat',k_v,round(c*100),'%',end='')
print()
# Laender: Engstellen durch breitere Sperren
br=np.degrees(cKDTree(S[sperre]).query(S)[0]) if sperre.any() else None
for br_ in(1.2,):zeig(f'Durchgang mindestens {2*br_} Grad breit',(~oz)&(br>br_))
np.savez('sperre.npz',fels=fels,gl=gl|rand,eis=packeis)
K=cv2.imread('karte.jpg')[...,::-1].astype('f4');K=cv2.resize(K,(Wd,Ht))
gr=K.mean(-1,keepdims=True);K=K*.45+gr*.55*.98+8
F1,F2,F3=[f(q.astype('f4')) for q in(fels,gl|rand,packeis)];F4=CAN*(H>0)
ii,jj=np.mgrid[0:Ht,0:Wd];co=np.maximum(np.cos(la),.2)[:,None];sch=((ii+jj*co)%(14*k)<6*k)[...,None]
for F_,c1,c2 in((F1,(120,40,48),(168,72,74)),(F2,(206,92,32),(238,140,60)),(F4,(92,58,120),(128,88,158)),(F3,(230,238,246),(196,214,232))):
    m=np.clip((F_-.42)*6,0,1)[...,None]*.86;K=K*(1-m)+np.where(sch,np.array(c1,'f4'),np.array(c2,'f4'))*m
cv2.imwrite('barrieren.jpg',np.clip(K,0,255).astype('uint8')[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,84]);cv2.imwrite('b.png',cv2.resize(np.clip(K,0,255).astype('uint8'),(1600,800),interpolation=cv2.INTER_AREA)[...,::-1])
