import json,math,sys,numpy as np
from PIL import Image,ImageDraw
def karte(out,clon=5,clat=-14,ber=62,N=1500,src='/home/claude/globus/vegetation.jpg',dat='/home/claude/globus/daten.json',zus=None):
    D=json.load(open(dat));P={w['n']:np.array(w['p'],float)/np.linalg.norm(w['p']) for w in D['w']}
    im=np.asarray(Image.open(src).convert('RGB'));H,W=im.shape[:2];o,l=math.radians(clon),math.radians(clat)
    c=np.array([math.cos(l)*math.cos(o),math.cos(l)*math.sin(o),math.sin(l)]);e=np.array([-math.sin(o),math.cos(o),0]);n=np.cross(c,e);b=math.radians(ber)
    g=np.linspace(-1,1,N);X,Y=np.meshgrid(g,-g);r=np.hypot(X,Y);a=r*b;s=np.where(r>0,np.sin(a)/np.maximum(r,1e-9),b);q=np.cos(a)[...,None]*c+(s*X)[...,None]*e+(s*Y)[...,None]*n
    lo=np.degrees(np.arctan2(q[...,1],q[...,0]));la=np.degrees(np.arcsin(np.clip(q[...,2],-1,1)));I=Image.fromarray(im[((90-la)/180*H).astype(int).clip(0,H-1),((lo+180)/360*W).astype(int).clip(0,W-1)]);d=ImageDraw.Draw(I)
    def pr(p):
        p=np.array(p,float);p/=np.linalg.norm(p);z=math.acos(max(-1,min(1,p@c)));x,y=p@e,p@n;l=math.hypot(x,y) or 1;k=z/b/l;return(N/2+N/2*k*x,N/2-N/2*k*y,z)
    for k,v in D['v'].items():
        if not isinstance(v,list) or len(v)<2 or not isinstance(v[0],list):continue
        q=[pr(p) for p in v if len(p)==3]
        if min(z for *_,z in q)<b:d.line([(x,y) for x,y,z in q],fill=(210,30,30),width=3)
    for v in (zus or {}).values():d.line([pr(p)[:2] for p in v],fill=(255,0,255),width=3)
    for k,p in P.items():
        x,y,z=pr(p)
        if z<b:d.ellipse((x-13,y-13,x+13,y+13),fill='white',outline='black');d.text((x-6,y-6),str(k),fill='black')
    I.save(out)
if __name__=='__main__':karte('/tmp/st.png',*(float(x) for x in sys.argv[1:4]))
