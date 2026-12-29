import json,re,numpy as np
from scipy.spatial import cKDTree
B='/tmp/g/v31_sicher/';R_='/home/claude/reise/'
X=np.load('/tmp/g/auf.npy',allow_pickle=True).item();neu,sm,NEU=X['neu'],X['sm'],X['NEU']
D=json.load(open(B+'daten_v27.json'));N=json.load(open(B+'namen_v27.json'));K={w['n']:w for w in D['w']}
fl=lambda v:(lambda q:q/np.linalg.norm(q,axis=1)[:,None])(np.array(v,float));r4=lambda v:[[round(float(x),4) for x in p] for p in v];L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600;rd=lambda x:int(round(x,-1))
for k,v in neu.items():D['v'][k]=r4(v);D['sm'][k]=sm[k]
Zn=np.load('/tmp/g/netz.npz');S=Zn['S'];h=Zn['h'];vg=np.load('/tmp/g/veg.npz')['v'];t=cKDTree(S)
# 18 ein wenig nach Nordwesten
xyz=lambda a,b:np.array([np.cos(np.radians(a))*np.cos(np.radians(b)),np.cos(np.radians(a))*np.sin(np.radians(b)),np.sin(np.radians(a))])
a18=fl([K[18]['p']])[0];kd=np.where((S@a18>np.cos(np.radians(6))))[0]
for d in(1.2,1.6,2,2.4,2.8,3.2):
    p=xyz(np.degrees(np.arcsin(a18[2]))+d*.75,np.degrees(np.arctan2(a18[1],a18[0]))-d*.85);i=t.query(p)[1];print('18 +',d,'veg',vg[i],'h',h[i]*2000)
p18=S[t.query(xyz(36.0,57.2))[1]]
for k in('13-18','17-18','18-23','18-36'):
    v=fl(D['v'][k]);e=k.endswith('-18');v=v if e else v[::-1];L0=len(v);d=np.linalg.norm(v-a18,axis=1);i=int(np.where(d>.10)[0].max());p0=v[i];n_=7;q=np.linspace(0,1,n_+1)[1:];ri=v[i]-v[i-2];ri/=np.linalg.norm(ri);w=np.linalg.norm(p18-p0);c=p0+ri*w*.4;kur=np.outer((1-q)**2,p0)+np.outer(2*q*(1-q),c)+np.outer(q*q,p18);v=np.vstack([v[:i+1],fl(kur)]);print(k,round(L(D['v'][k])),'->',round(L(v)))
    v=v if e else v[::-1]
    if not e and k in D['sm']:print('ACHTUNG sm')
    D['v'][k]=r4(v)
NEU=dict(NEU);NEU[18]=p18
pl=lambda p:round(90-np.degrees(np.arccos(p[0])))
for n,p in NEU.items():
    K[n]['p']=r4([p])[0];la=np.degrees(np.arcsin(p[2]));b=abs(round(la));K[n]['z']=('am Äquator' if b<=1 else f"{b}° {'Nord' if la>0 else 'Süd'}")+', '+K[n]['z'].split(', ',1)[1];H=pl(p);K[n]['h']='fast senkrecht über dir' if H>70 else f'{H}° hoch am Himmel';print(n,K[n]['z'],K[n]['h'])
# Vulkane und Risse neu verteilen
s5=open('/tmp/g/sandmeer5.py').read();a=s5.index("z=np.load('/tmp/g/sandmeer.npz')");b=s5.index("for w in D['w']:\n    if w['n']==7");exec(s5[a:b]);L=lambda v:np.linalg.norm(np.diff(np.array(v,float),axis=0),axis=1).sum()*2600;K={w['n']:w for w in D['w']}
# Wind
Kl=np.load('/tmp/g/klima.npz');Q,U=Kl['Q'],Kl['U'];tq=cKDTree(Q);a=s5.index("WK=(");c=s5.index("OA_=(1,15");n2=dict(np=np,D=D,U=U,tq=tq,SEE=[]);exec(s5[a:c],n2);fahrt=n2['fahrt']
def wind(k):
    r=[]
    for q in(0,1):
        t_=fahrt(k,q);r.append([round(float(1/np.mean(1/t_[[9,10,11,0]])),2),round(float(1/np.mean(1/t_[[3,4,5,6]])),2),round(float(1/np.mean(1/np.r_[t_[[1,2]],t_[[7,8]]])),2)])
    return r
y=open(B+'wege.yaml').read();aus=[]
for k in neu:
    z=re.search(rf'^  {k}: .*$',y,re.M).group(0);ab=eval(re.sub(r'([a-z_]+)',r"'\1'",re.search(r'abschnitte: (\[\[.*?\]\])',z).group(1)));i,j=sm[k][0];q=[x for x,s in enumerate(ab) if s[1]=='steinmeer'][0];v=neu[k];A,b_=map(int,k.split('-'));alt=[s[0] for s in ab]
    ab[q][0]=rd(L(v[i:j+1]))
    if A in(1,15,17,28,34) and q>0:ab[q-1][0]=max(40,rd(L(v[:i+1])))
    if b_ in(1,15,17,28,34) and q<len(ab)-1:ab[-1][0]=max(40,rd(L(v[j:])))
    dk=sum(s[0] for s in ab[:q+1])-sum(alt[:q+1]);z2=re.sub(r'abschnitte: \[\[.*?\]\]','abschnitte: ['+', '.join('['+', '.join(map(str,s))+']' for s in ab)+']',z);z2=re.sub(r'km: \d+',f'km: {sum(s[0] for s in ab)}',z2,count=1)
    m_=re.search(r'paesse: (\[\[.*?\]\])',z)
    if m_:
        g=sum(alt[:q+1]);z2=z2.replace(m_.group(0),'paesse: '+str([[p[0]+(dk if p[0]>=g else 0),p[1]] for p in eval(m_.group(1))]))
    z2=re.sub(r'wind: \[\[.*?\]\]',f'wind: {wind(k)}',z2)
    y=y.replace(z,z2);aus.append((z,z2))
open(R_+'wege.yaml','w').write(y);json.dump(aus,open('/tmp/g/auf_diff.json','w'));json.dump(D,open(R_+'daten_v27.json','w'),ensure_ascii=False);json.dump(N,open(R_+'namen_v27.json','w'),ensure_ascii=False)
