import numpy as np,json
from scipy.spatial import cKDTree
F=np.load('fjord.npy',allow_pickle=True).item();S=np.load('netz.npz')['S'];D=json.load(open('v37_sicher/daten_v27.json'));A=F['A']
for k,z in(('1-11',11),('8-12',12),('17-20',20)):
    p=np.array(D['w'][z-1]['p'],float);p/=np.linalg.norm(p);c=F['FJ'][k];c=np.concatenate([a+(b-a)*np.linspace(0,1,8)[:,None] for a,b in zip(c[:-1],c[1:])]+[p[None]])
    d=cKDTree(c).query(S)[0];dz=np.linalg.norm(S-p,axis=1);A|=(d<np.radians(.42))&(dz>np.radians(.24))&(dz<np.radians(3));print(z,'zum Stein mi',round(cKDTree(S[A]).query(p)[0]*812,1))
F['A']=A;np.save('fjord.npy',F,allow_pickle=True)
