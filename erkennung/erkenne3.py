import cv2,numpy as np,math,sys,re,os
EL=['Holz','Wasser','Metall','Erde','Feuer']
tex=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','main.tex')).read()
T=[(int(n),(a,b,c),w,name) for n,a,b,c,w,name in re.findall(r'\\spruch\{(\d+)\}\{(\w+)\}\{(\w+)\}\{(\w+)\}\{(\w+)[^}]*\}\{([^}]*)\}',tex)]
Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'templates.npz'));TB={n:Z[f'b{n}'] for n,*_ in T};TR={n:Z[f'r{n}'] for n,*_ in T}
CX,CY,R=193.3,272.3,146.9;RJ=R*0.381966;NR=15;ROW=[(133,475),(193,475),(253,475)];RR=26
POS={}
for k,e in enumerate(EL):
    a=math.radians(90+72*k);POS[e]=(np.array([CX+R*math.cos(a),CY-R*math.sin(a)]),np.array([CX-RJ*math.cos(a),CY+RJ*math.sin(a)]))
def farbe(hsv):
    h,s,v=[hsv[...,i].astype(int) for i in range(3)]
    out=np.full(h.shape,'',dtype=object);sat=(s>65)&(v>40)
    out[sat&((h<9)|(h>165))]='Feuer';out[sat&(h>=12)&(h<35)]='Erde';out[sat&(h>=40)&(h<95)]='Holz';out[sat&(h>=95)&(h<135)]='Wasser'
    lo=(s<45)&(v>=70);out[lo&(v>205)]='weiß';out[lo&(v<=205)&(v>120)]='grau';return out
def vorbereiten(path):
    img=cv2.imread(path);sc=1000/max(img.shape[:2]);img=cv2.resize(img,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    hsv0=cv2.cvtColor(img,cv2.COLOR_BGR2HSV);cand=(hsv0[...,1]<40)&(hsv0[...,2]>np.percentile(hsv0[...,2],80))
    paper=np.median(img[cand],axis=0);return np.clip(img.astype(float)*235/np.maximum(paper,1),0,255).astype(np.uint8)
def blobs(F):
    out=[]
    for e in ['Feuer','Erde','Holz','Wasser']:
        m=cv2.morphologyEx((F==e).astype(np.uint8)*255,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        n,lab,st,cen=cv2.connectedComponentsWithStats(m)
        for i in range(1,n):
            x,y,w,h,a=st[i]
            if a<30 or max(w,h)>2.2*min(w,h) or a/(w*h)<0.55:continue
            out.append(dict(e=e,c=np.array(cen[i]),r=math.sqrt(a/math.pi)))
    return out
def similar(p1,p2,q1,q2):  # Karte p -> Foto q
    vp=p2-p1;vq=q2-q1;s=np.linalg.norm(vq)/np.linalg.norm(vp);th=math.atan2(vq[1],vq[0])-math.atan2(vp[1],vp[0])
    A=s*np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]);t=q1-A@p1
    return np.hstack([A,t[:,None]]),s
def disc(F,M,p,r):
    q=M[:,:2]@p+M[:,2];s=np.linalg.norm(M[:,0]);rr=max(2,int(r*s*0.7))
    ys,xs=np.mgrid[-rr:rr+1,-rr:rr+1];sel=np.hypot(xs,ys)<=rr
    yy=np.clip((ys[sel]+q[1]).astype(int),0,F.shape[0]-1);xx=np.clip((xs[sel]+q[0]).astype(int),0,F.shape[1]-1)
    lab=[l for l in F[yy,xx] if l]
    if not lab:return ('',0)
    k=max(set(lab),key=lab.count);return (k,lab.count(k)/len(lab))
def konsistenz(F,M):
    sc=0;kn={}
    for e,(pc,pj) in POS.items():
        c=disc(F,M,pc,NR);j=disc(F,M,pj,NR);kn[e]=(c,j)
        ok={e,'grau'}|({'weiß'} if e=='Metall' else set())
        for cl,q in (c,j):
            if cl in ok and cl!='weiß':sc+=q
            elif cl in ('Feuer','Erde','Holz','Wasser'):sc-=q
        if c[0]==j[0] and c[0] in ok:sc+=0.5
    return sc,kn
def lies(path):
    wb=vorbereiten(path);F=farbe(cv2.cvtColor(wb,cv2.COLOR_BGR2HSV));B=blobs(F)
    best=None
    for i,a in enumerate(B):
        for b in B[i+1:]:
            if a['e']!=b['e'] or abs(a['r']-b['r'])>0.35*max(a['r'],b['r']):continue
            for c_,j_ in ((a,b),(b,a)):
                M,s=similar(*POS[a['e']],c_['c'],j_['c'])
                if not 0.5<(c_['r']/s)/NR<1.6:continue
                sc,kn=konsistenz(F,M)
                if best is None or sc>best[0]:best=(sc,M,kn)
    if best is None:return None
    sc,M,kn=best
    menge={e for e,(c,j) in kn.items() if c[0]==e or j[0]==e}
    if any(cl=='weiß' for cl,q in kn['Metall']):menge.add('Metall')
    reihe=[disc(F,M,np.array(p,float),RR) for p in ROW]
    reihe=[('Metall' if c in('weiß','grau') else c) for c,q in reihe]
    # Karte ins Kartenraster zurückrechnen und Pfeile vergleichen
    Mi=cv2.invertAffineTransform(M);card=cv2.warpAffine(wb,Mi,(390,600),borderValue=(235,235,235))
    hsv=cv2.cvtColor(card,cv2.COLOR_BGR2HSV).astype(int)
    fb=((hsv[...,2]<110)&(hsv[...,1]<110)).astype(float)
    fr=(((hsv[...,0]<10)|(hsv[...,0]>165))&(hsv[...,1]>90)).astype(float)
    fb=cv2.GaussianBlur(fb,(0,0),2);fr=cv2.GaussianBlur(fr,(0,0),2)
    pfeil={}
    for n,t,w,name in T:
        if set(t)!=menge:continue
        tb,tr=TB[n],TR[n]
        pfeil[n]=(fb[tb>0].mean()+fr[tr>0].mean())/2
    return dict(menge=menge,reihe=reihe,pfeil=pfeil,card=card,fit=sc)
def entscheide(r):
    stimmen={}
    for n,t,w,name in T:
        st=[]
        if set(t)==r['menge']:st.append('Dreieck')
        if sum(r['reihe'][i]==t[i] for i in range(3))==3:st.append('Reihe')
        if r['pfeil'] and n==max(r['pfeil'],key=r['pfeil'].get):
            v=sorted(r['pfeil'].values(),reverse=True)
            if len(v)<2 or v[0]-v[1]>0.05:st.append('Pfeile')
        stimmen[n]=st
    n=max(stimmen,key=lambda k:len(stimmen[k]));return n,stimmen[n]
if __name__=='__main__':
    for p in sys.argv[1:]:
        r=lies(p);f=p.split('/')[-1][:8]
        if not r:print(f,'kein Schaubild gefunden');continue
        cv2.imwrite('/tmp/card-'+f+'.png',r['card'])
        n,st=entscheide(r);name=[x[3] for x in T if x[0]==n][0]
        pf=sorted(r['pfeil'].items(),key=lambda x:-x[1])[:3]
        print(f,'Dreieck',sorted(r['menge']),'Reihe',r['reihe'],'Pfeile',[(k,round(v,2)) for k,v in pf])
        print('   =>',n,name,'Belege:',st,'(sicher)' if len(st)>=2 else '(UNSICHER)')
