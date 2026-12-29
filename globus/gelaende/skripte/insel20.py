import numpy as np,cv2,math,json
from PIL import Image
from scipy import ndimage as nd
S='/tmp/g/v35_sicher/';w,h=4096,2048
px=lambda lo,la:(int((lo+180)/360*w),int((90-la)/180*h))
x0,y0=px(1,-46);x1,y1=px(11,-54)
# Insel aus der Zonenkarte: alles, was nicht Seeblau ist, Loecher (der alte Fluss) gefuellt
z=np.asarray(Image.open(S+'zonen.jpg').convert('RGB')).astype(int)[y0:y1,x0:x1]
blau=(z[...,2]>z[...,0]+45)
land=nd.binary_closing(~blau,iterations=6)|~blau
l,n=nd.label(land);g=nd.sum(land,l,range(1,n+1));k=int(np.argmax(g))+1;ins=nd.binary_fill_holes(l==k)
yy,xx=np.nonzero(ins);la=90-(yy+y0+.5)/h*180;lo=(xx+x0+.5)/w*360-180
km=(np.cos(np.radians(la))).sum()*(2*math.pi/w)*(math.pi/h)*2600**2
v=np.array([np.cos(np.radians(la))*np.cos(np.radians(lo)),np.cos(np.radians(la))*np.sin(np.radians(lo)),np.sin(np.radians(la))]).mean(1);v/=np.linalg.norm(v)
print('Teile',n,g,'Flaeche km2',km,'Mitte',v.round(4),math.degrees(math.asin(v[2])))
fl=nd.binary_dilation(ins&((z[...,2]-z[...,0])>-48),iterations=2)&ins
dunkel=ins&((z.sum(-1)-nd.median_filter(z.sum(-1),9))<-60);fl|=nd.binary_dilation(dunkel,iterations=2)&ins
for f in('karte','zonen','barrieren','vegetation'):
    im=Image.open(S+f+'.jpg');q=im.quantization;a=np.asarray(im.convert('RGB')).copy();c=a[y0:y1,x0:x1].copy();i=c.astype(int)
    d=i[...,2]-i[...,0]
    if f=='vegetation':
        m=nd.binary_dilation(ins&(d>48),iterations=2)&ins
    else:
        m=fl
    val=nd.binary_erosion(ins,iterations=2)&~m
    ga=lambda q,sg:nd.gaussian_filter(q.astype(float),sg)
    c2=c.copy()
    fern=np.zeros(m.shape+(3,));gew=np.zeros(m.shape)
    for sg in(1.5,3,8):
        g0=ga(val,sg);neu_=np.stack([ga(c[...,j]*val,sg) for j in range(3)],-1)/np.maximum(g0,1e-9)[...,None]
        n_=(gew==0)&(g0>.05 if sg<8 else g0>0);fern[n_]=neu_[n_];gew[n_]=1
    if f=='vegetation':
        X,Y=px(-14.5,-52.2);H,B=m.shape;t=a[Y-H//2:Y-H//2+H,X-B//2:X-B//2+B].astype(float);nadel=(t[...,2]-t[...,0]<48)&(t.sum(-1)<330)
        tt=np.where(nadel[...,None],t,np.median(t[nadel],0));kl=np.asarray(Image.open('/tmp/karte_neu.jpg').convert('L')).astype(float)[y0:y1,x0:x1];li=(kl/np.median(kl[ins]))**1.3;rng=np.random.default_rng(3);ra=nd.gaussian_filter(rng.normal(size=m.shape),.8);ra/=ra.std();fern=np.median(t[nadel],0)*(li*(1+.11*ra))[...,None];print('Nadelwald',nadel.mean())
    c2[m]=np.clip(fern,0,255)[m].astype(np.uint8);print(f,m.sum(),ins.sum())
    a[y0:y1,x0:x1][m]=c2[m]
    Image.fromarray(a).save(f'/home/claude/globus/{f}.jpg',qtables=q,subsampling=im.layer and {(1,1):0,(2,1):1,(2,2):2}[im.layer[0][1:3]])
    if f=='karte':Image.fromarray(a).save('/tmp/karte_neu.jpg',quality=97)
W=[]
for f in('vegetation','zonen','karte','barrieren'):
    W.append(Image.open(f'/home/claude/globus/{f}.jpg').crop((x0,y0,x1,y1)).resize((800,640)))
o=Image.new('RGB',(1600,1280))
for k,qq in enumerate(W):o.paste(qq,(k%2*800,k//2*640))
o.save('/tmp/ins.png')
