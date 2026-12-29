import numpy as np,sys;sys.path.insert(0,'/tmp/g')
from scipy.ndimage import map_coordinates
import oasen as OZ
rng=np.random.default_rng(4);N3=rng.normal(size=(64,64,64)).astype('f4')
def nz(p,f,ok=4,o=0):
    q=0;a=1;s=0
    for i in range(ok):q=q+a*map_coordinates(N3,[(p[:,k]*f*2**i+k*31.7+(i+o)*17.3)%64 for k in range(3)],order=1,mode='grid-wrap');s+=a;a*=.5
    return q/s
S=np.load('/tmp/g/netz.npz')['S'];z=np.load('/tmp/g/sandmeer_alt.npz');o=np.zeros(len(S),int)
for n in(1,15,17,28,34):
    k=np.where(S@OZ.PP[n]>np.cos(np.radians(8)))[0];d,_=OZ.abstand(n,S[k],nz);o[k[d>0]]=n;print(n,OZ.abstand(n,OZ.PP[n][None],nz)[0])
np.savez('/tmp/g/sandmeer.npz',m=z['m'],oase=o)
