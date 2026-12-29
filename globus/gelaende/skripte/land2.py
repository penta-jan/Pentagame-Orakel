import sys;sys.argv=['x']
exec(open('/tmp/g/land1.py').read().split("if __name__")[0])
from PIL import Image
im=np.array(Image.open('/home/claude/globus/vegetation.jpg').convert('RGB')).astype(float);H_,W_=im.shape[:2]
lo=np.arctan2(S[:,1],S[:,0]);la=np.arcsin(S[:,2]);px=im[np.clip(((np.pi/2-la)/np.pi*H_).astype(int),0,H_-1),((lo+np.pi)/(2*np.pi)*W_).astype(int)%W_]
ks=fl([[0.6445,-0.0277,-0.7641]])[0];nah=(S@ks)>np.cos(np.radians(14))
print('Farbe Seemitte',px[t.query(ks)[1]])
HS=Z['HS'];se=nah&(HS-h>.004);blau=nah&(px[:,2]-px[:,0]>60)&(px[:,2]>120);print('HS-See',se.sum(),'blau',blau.sum())
eissee=nah&(h<HS)&~blau&(px.min(1)>195)&(px[:,2]-px[:,0]>4)&se;print('Eis auf See',eissee.sum(),'Grad',np.degrees([la[eissee].min(),la[eissee].max(),lo[eissee].min(),lo[eissee].max()]).round())
O={i+1:fl([w['p']])[0] for i,w in enumerate(D['w'])};can=Z['can'];CF=[fl(e[3]) for e in json.load(open('/home/claude/globus/namen.json'))['C']];dc=cKDTree(np.vstack([dicht(x) for x in CF])).query(S)[0]
FF=json.load(open('/home/claude/globus/namen.json'))['F'];tf=cKDTree(np.vstack([dicht(fl(e[3])) for e in FF if len(e[3])>2 and 'Trocken' in e[2]])).query(S)[0]
def mach(nm,a,b_,bw,sf,ei,fluss=30,sonst=None):
    c=KO[np.clip(vg,0,15)].copy();c[vg==0]=ei;c[vg==10]=bw;c[M]=8;c[oz]=400;c[df<.004]+=fluss;c[tf<.0065]+=fluss
    if nm=='26-27':c[blau]=150;c[eissee]=1.;c[dc<.008]=150
    st_=np.where(eissee[I]&eissee[J],0,st);G['q']=csr_matrix((dd*(c[I]+c[J])/2*(1+sf*st_),(I,J)),shape=(n,n));return weg(O[a],O[b_],'q')
def mess(k,v):
    q=dicht(v,8);u=t.query(q)[1];l=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)]*2600*.5/1.6;tot={}
    for a_,b_ in zip(np.where(eissee[u],77,np.where(blau[u],88,vg[u])),l):tot[int(a_)]=round(tot.get(int(a_),0)+float(b_))
    print(k,'mi',round(l.sum()),'hmax',round(h[u].max()*2000),'Schlucht min mi',round(dc[u].min()*812),'veg',tot)
A={}
A['47-48']=mach('47-48',47,48,1.6,9,3,80);mess('47-48',A['47-48'])
for ei in(6,10):A['26-27']=mach('26-27',26,27,2,14,ei);mess(f'26-27 Eis {ei}',A['26-27']);A[f'q{ei}']=A['26-27']
A['26-27']=A['q6'];np.save('land2.npy',A,allow_pickle=True)
w=V['46-48'];s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]/np.linalg.norm(np.diff(w,axis=0),axis=1).sum()
w=w if np.linalg.norm(w[-1]-O[48])<np.linalg.norm(w[0]-O[48]) else w[::-1]
i=np.argmin(abs(s_-.72));c=KO[np.clip(vg,0,15)].copy();c[vg==0]=6;c[vg==10]=1.6;c[M]=8;c[oz]=400;c[tf<.008]+=80
G['q']=csr_matrix((dd*(c[I]+c[J])/2*(1+9*st),(I,J)),shape=(n,n));v=weg(O[47],w[i],'q');v=np.vstack([v,w[i+1:]])
for _ in range(3):
    q=v.copy();q[1:-1]=fl(v[:-2]+2*v[1:-1]+v[2:]);v[-len(w[i:])-6:-len(w[i:])+4]=q[-len(w[i:])-6:-len(w[i:])+4]
A['47-48']=v;mess('47-48 neu',v);np.save('land2.npy',A,allow_pickle=True)
