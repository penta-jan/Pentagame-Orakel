import numpy as np,json
K=np.load('klima.npz');Q,U,Tm,Rn=K['Q'],K['U'],K['Tm'],K['Rn'];z=np.load('sandmeer.npz');S=np.load('netz.npz')['S']
from scipy.spatial import cKDTree
m=z['m'];d,i=cKDTree(S).query(Q);im=m[i];print('Punkte im Steinmeer',im.sum(),'Betrag',np.linalg.norm(U,axis=2).mean(1).round(2))
no=np.array([0,0,1.])-Q*Q[:,2:3];no/=np.linalg.norm(no,axis=1)[:,None]+1e-9;os_=np.cross(no,Q)
la=np.degrees(np.arcsin(Q[:,2]))
for nm,s in(('Nord 12..36',(la>12)),('Mitte -12..12',(abs(la)<=12)),('Sued -36..-12',(la<-12))):
    k=im&s;print(nm,k.sum())
    for mo in range(12):
        u=(U[mo][k]*os_[k]).sum(1);v=(U[mo][k]*no[k]).sum(1);r=(np.degrees(np.arctan2(-u.mean(),-v.mean())))%360
        print('  Monat',mo+1,'Wind aus',round(r),'Staerke',round(float(np.hypot(u.mean(),v.mean())),2),'T',round(float(Tm[mo][k].mean())),'Regen',round(float(Rn[mo][k].mean()),1))
