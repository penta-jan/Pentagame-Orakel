# Orthografische Ansichten aus einer Textur: python3 sicht.py bild.jpg out.png lat,lon,radius ...
import sys,cv2,json,numpy as np
T=cv2.imread(sys.argv[1]);H,W=T.shape[:2];D=json.load(open('/home/claude/globus/daten.json'));P=np.array([w['p'] for w in D['w']]);P/=np.linalg.norm(P,axis=1)[:,None];O=[]
for a in sys.argv[3:]:
    la,lo,r=[float(x) for x in a.split(',')];la,lo=np.radians([la,lo]);c=np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]);e=np.array([-np.sin(lo),np.cos(lo),0]);u=np.cross(c,e);N=800;s=np.sin(np.radians(r))
    x,y=np.meshgrid(np.linspace(-s,s,N),np.linspace(s,-s,N));z=np.sqrt(np.clip(1-x*x-y*y,0,1));q=x[...,None]*e+y[...,None]*u+z[...,None]*c
    B=cv2.remap(T,((np.arctan2(q[...,1],q[...,0])+np.pi)/(2*np.pi)*W).astype('f4')%W,((np.pi/2-np.arcsin(np.clip(q[...,2],-1,1)))/np.pi*H).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    for i,p in enumerate(P):
        X,Y=(p@e/s+1)/2*N,(1-p@u/s)/2*N
        if p@c>0 and 0<X<N and 0<Y<N:cv2.circle(B,(int(X),int(Y)),11,(255,255,255),-1);cv2.putText(B,str(i+1),(int(X)-9,int(Y)+4),0,.42,(0,0,0),1,cv2.LINE_AA)
    cv2.putText(B,a,(8,20),0,.6,(0,0,255),2);O.append(B)
while len(O)%2:O.append(O[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(O[i:i+2]) for i in range(0,len(O),2)]))
