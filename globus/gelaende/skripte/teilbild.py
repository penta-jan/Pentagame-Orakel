import sys,cv2,numpy as np
from scipy.spatial import cKDTree
Z=np.load('/tmp/g/netz.npz');S=Z['S'];X=np.load(sys.argv[1]);l=X[sys.argv[2]];T=cv2.resize(cv2.imread('/tmp/g/karte.jpg'),(2048,1024));H,W=1024,2048
lo=(np.arange(W)+.5)/W*2*np.pi-np.pi;la=np.pi/2-(np.arange(H)+.5)/H*np.pi;LO,LA=np.meshgrid(lo,la);Q=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1)
q=l[cKDTree(S).query(Q.reshape(-1,3))[1]].reshape(H,W);u=np.unique(q);r=np.random.default_rng(3).integers(40,255,(len(u),3));C=r[np.searchsorted(u,q)];M=(q>=0)[...,None];T=np.where(M,T*.45+C*.55,T).astype('uint8')
b=np.zeros((H,W),bool);b[1:]|=q[1:]!=q[:-1];b[:,1:]|=q[:,1:]!=q[:,:-1];T[b]=0
P=Z['P']
for i,p in enumerate(P):cv2.putText(T,str(i+1),(int((np.arctan2(p[1],p[0])+np.pi)/2/np.pi*W)-8,int((np.pi/2-np.arcsin(p[2]))/np.pi*H)+5),0,.5,(255,255,255),2)
cv2.imwrite(sys.argv[3],T)
