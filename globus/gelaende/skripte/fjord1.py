import sys,os;os.chdir('/tmp/g');sys.argv=['x']
src=open('land1.py').read().split("if __name__")[0].replace("B='v34_sicher/'","B='v37_sicher/'").replace("np.load('sandmeer.npz')","np.load('v37_sicher/sandmeer.npz')");exec(src)
O={i+1:fl([w['p']])[0] for i,w in enumerate(D['w'])};g2=np.degrees
rng=np.random.default_rng(3);R3=rng.normal(size=(14,3));R3/=np.linalg.norm(R3,axis=1)[:,None]
def nz(q,f,s=0):
    o=0
    for i in range(8):o=o+np.sin(q@R3[(i+s)%14]*f*(1+.27*i)+i*1.9+s)
    return o/3.
M0=M.copy();neu_=np.zeros(n,bool);tm=cKDTree(S[M0])
ander=np.vstack([dicht(V[k],8) for k in('20-21','11-20','11-12','19-20','12-27','12-54')]);ta=cKDTree(ander)
FJ={}
for k,z_,spitze in(('1-11',11,.55),('8-12',12,.6),('17-20',20,.55)):
    v=V[k];v=v if np.linalg.norm(v[-1]-O[z_])<np.linalg.norm(v[0]-O[z_]) else v[::-1];q=dicht(v,12)
    for _ in range(200):q[1:-1]=fl(q[:-2]+2*q[1:-1]+q[2:])
    d=tm.query(q)[0];i=np.nonzero(d<.004)[0].max();c=q[max(0,i-60):];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];s=l/l[-1];FJ[k]=c
    dd_,j=cKDTree(c).query(S);w=(spitze+(2.7-spitze)*(1-s[j])**1.25)*(1+.30*nz(S,38,z_)+.16*nz(S,95,z_+3))
    a=(g2(dd_)<w)&(np.linalg.norm(S-O[z_],axis=1)>np.radians(.42))&~oz&~M0;print(k,'Laenge mi',round(l[-1]*812),'Zellen',a.sum());neu_|=a
neu_&=g2(ta.query(S)[0])>.38
# glatter Rand, nur zusammenhaengend mit dem Steinmeer
A_=M0|neu_
for _ in range(3):
    c_=np.where(nb>=0,A_[nb],False).sum(1)/np.maximum((nb>=0).sum(1),1);A_=np.where(neu_|(c_>.55),c_>.45,A_)|M0
for z_ in(11,12,20):A_&=~((np.linalg.norm(S-O[z_],axis=1)<np.radians(.36))&~M0)
A_&=~((g2(ta.query(S)[0])<.33)&~M0)
from scipy.sparse.csgraph import connected_components
i,j=np.repeat(np.arange(n),nb.shape[1]),nb.ravel();ok=(j>=0);i,j=i[ok],j[ok];ok=A_[i]&A_[j];lab=connected_components(csr_matrix((np.ones(ok.sum()),(i[ok],j[ok])),shape=(n,n)),directed=False)[1];gr=np.bincount(lab[A_]).argmax();A_&=(lab==gr)|M0
for z_ in(11,12,20):print(z_,'zum Stein mi',round(cKDTree(S[A_]).query(O[z_])[0]*812,1))
# 13 ans Ufer der nordoestlichen Bucht
ra=np.nonzero(~A_&~oz)[0];x=S[ra];lo=g2(np.arctan2(x[:,1],x[:,0]));la=g2(np.arcsin(x[:,2]));ds=tm.query(x)[0]
kk=(ds>.005)&(ds<.0075)&(lo>10)&(lo<30)&(la>27)&(la<38);cand=ra[kk];dF=cKDTree(np.vstack([dicht(fl(f[3])) for f in N['F'] if len(f[3])>2])).query(S[cand])[0]
P13=S[cand[np.argmin(np.linalg.norm(S[cand]-O[13],axis=1)+np.where(dF<.008,1,0))]];print('13 neu',g2(np.arctan2(P13[1],P13[0])).round(1),g2(np.arcsin(P13[2])).round(1),'verschoben mi',round(np.linalg.norm(P13-O[13])*812),'veg',vg[t.query(P13)[1]],'h',h[t.query(P13)[1]]*2000)
O[13]=P13
m=A_&(z['oase']==0);M=A_;G.clear();neu={}
for a,b_ in((1,11),(8,12),(17,20),(13,15),(7,13)):neu[f'{a}-{b_}']=weg(O[a],O[b_],'stein')
# Landwege: 13-18, 13-23, und 34-43 am Rand der Steinbucht
ts=cKDTree(S[A_]);dst=ts.query(S)[0]
def land(a,b_,mal=1,fl_=60):
    c=KO[np.clip(vg,0,15)].copy();c[A_]=80;c[oz]=400;c[df<.005]+=fl_;AF=cKDTree(np.vstack([dicht(fl(f[3])) for f in N['F'] if len(f[3])>2])).query(S)[0];c[AF<.0045]+=6;c=c*mal
    G['q']=csr_matrix((dd*(c[I]+c[J])/2*(1+9*st),(I,J)),shape=(n,n));return weg(a,b_,'q')
neu['13-18']=land(O[13],O[18]);neu['13-23']=land(O[13],O[23])
v=V['34-43'];d8=np.linalg.norm(v-O[8],axis=1);i8=int(np.argmin(d8));sn=np.nonzero(tm.query(v)[0]<.012)[0];ie=[q for q in sn if q>i8 and v[q][2]>O[8][2]];ie=max(ie);print('34-43: 8 bei',i8,'Bucht endet bei',ie,len(v),np.degrees(np.arcsin(v[ie][2])))
rand=np.where((dst>.003)&(dst<.013),.45,1.0);z3=min(ie+6,len(v)-1);w1=land(O[8],v[z3],rand);neu['34-43']=np.vstack([v[:i8],w1,v[z3+1:]])
print({k:round(L(q)) for k,q in neu.items()},{k:round(L(V[k])) for k in neu})
np.save('fjord.npy',dict(A=A_,neu=neu,P13=P13,i8=i8,FJ=FJ),allow_pickle=True)
json.dump({k:q.tolist() for k,q in neu.items()},open('fjord_wege.json','w'))
# Vorschau
from PIL import Image
im=Image.open('/home/claude/globus/vegetation.jpg').convert('RGB');a=np.asarray(im).copy();H,W_=a.shape[:2];LO,LA=np.meshgrid(((np.arange(W_)+.5)/W_-.5)*2*np.pi,(.5-(np.arange(H)+.5)/H)*np.pi);sub=(LA>np.radians(-50))&(LA<np.radians(-15))&(abs(LO)<np.radians(60));p=np.stack([np.cos(LA[sub])*np.cos(LO[sub]),np.cos(LA[sub])*np.sin(LO[sub]),np.sin(LA[sub])],-1);u=t.query(p)[1];q=a[sub];q[A_[u]&~M0[u]]=(100,60,130);a[sub]=q;Image.fromarray(a).save('/tmp/vor.png')
D['w'][12]['p']=P13.tolist();[D['v'].pop(k) for k in neu];json.dump(D,open('/tmp/vor.json','w'))
import zeichne;zeichne.karte('/tmp/st.png',3,-10,58,src='/tmp/vor.png',dat='/tmp/vor.json',zus=neu)
