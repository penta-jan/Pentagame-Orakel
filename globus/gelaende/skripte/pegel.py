import json,math,numpy as np
from scipy.spatial import cKDTree
Z=np.load('netz.npz');K=np.load('klima.npz');S,h,oz,A,rec,fi,rg=[Z[k] for k in('S','h','oz','A','rec','fi','rg')];n=len(S);lauf=json.load(open('lauf.json'));D=json.load(open('/home/claude/globus/daten.json'));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']];R=2600.;zelle=4*math.pi*R*R/n
Q,Tm,Rn=K['Q'],K['Tm'],K['Rn'];tq=cKDTree(Q);d,ii=tq.query(S,k=5);w=1/(d+.01);w/=w.sum(1,keepdims=True);T=(Tm[:,ii]*w).sum(-1)-13*np.maximum(h,0)
form=(Rn[:,ii]*w).sum(-1)+4;form/=form.sum(0);RS=form*rg
sn=np.zeros(n);ab=np.zeros((12,n))
for _ in range(4):
    for q in range(12):
        fr=np.clip((1-T[q])/4,0,1);sn+=RS[q]*fr;me=np.minimum(sn,np.maximum(T[q],0)*70);sn-=me;zu=RS[q]*(1-fr)+me;pet=np.clip(6*(T[q]+3),0,None);ab[q]=np.maximum(zu-pet*(1-np.exp(-zu/np.maximum(pet,1))),.12*zu)
# Grundwasser glaettet
ab=.55*ab+.45*(.5*ab.mean(0)+.25*np.roll(ab,1,0)+.25*np.roll(ab,2,0))
ab*=np.where(T<-6,.35,1)
F=np.where(oz,0,ab*zelle*1e3)/(30.4*86400);kn=np.where(~oz)[0];o=kn[np.argsort(-fi[kn])]
for i in o:
    if rec[i]!=i:F[:,rec[i]]+=F[:,i]
E=np.zeros(n);E[kn]=zelle;Lg=np.zeros(n);dr=np.linalg.norm(S-S[rec],axis=1)*R
for i in o:
    r=rec[i]
    if r!=i:E[r]+=E[i];Lg[r]=max(Lg[r],Lg[i]+dr[i])
FL={'Großer Strom':(38,37,39),'Trockenfluss':(48,44,41),'Eisfluss':(54,53,52),'Quellfluss':(19,10,25),'Klarer Fluss':(57,51,58),'Moorfluss':(23,4,32)};t=cKDTree(S)
out={}
def pg(i):
    j=np.array(t.query_ball_point(S[i],.02));j=j[~oz[j]];return j[np.argmax(E[j])]
for f,k in FL.items():
    wv=lauf[f];ls=float(np.linalg.norm(np.diff(S[wv],axis=0),axis=1).sum()*R)
    print('##',f,'gezeichneter Lauf',round(ls),'km')
    for q in k:
        i=pg(t.query(P[q-1])[1]);x=F[:,i];eis=[m+1 for m in range(12) if T[m,i]<-3];out[q]=(x.tolist(),eis);print('  ',q,D['w'][q-1]['o'],'Zulauf',round(Lg[i]),'km Einzug',round(E[i]/1e6,2),'Mittel',round(x.mean()),'min/max',round(x.min()),round(x.max()),[int(round(y/x.max()*10)) for y in x],'Eis',eis)
    m=[a for a in wv if not oz[a]][-1];i=pg(m);print('   Muendung Einzug',round(E[i]/1e6,2),'laengster Lauf',round(Lg[i]),'Abfluss',round(F[:,i].mean()))
i=pg(t.query(P[25])[1]);print('26',round(E[i]/1e6,2),round(Lg[i]),round(F[:,i].mean()),[int(round(y/F[:,i].max()*10)) for y in F[:,i]]);out[26]=(F[:,i].tolist(),[m+1 for m in range(12) if T[m,i]<-3])
# woher das Wasser des Quellflusses kommt
m=pg([a for a in lauf['Quellfluss'] if not oz[a]][-1]);z=[m]
while True:
    j=np.where((rec==z[-1])&(np.arange(n)!=z[-1]))[0]
    if not len(j):break
    z.append(j[np.argmax(Lg[j]+1e-9)] if Lg[j].max()>0 else j[0])
z=z[::-1];V=S[z];print('Quellflusskette naechste Kulissen:',[ (int(np.argmin(np.arccos(np.clip(P@v,-1,1))))+1,round(math.degrees(math.asin(v[2])))) for v in V[::max(1,len(V)//14)]])
# Gezeiten
M=1.898e27;a=7.26e8
for g in(9.81,1.6):
    mm=g*(R*1e3)**2/6.674e-11;H0=M/mm*(R*1e3/a)**3*R*1e3;e=.005;x,y=P[:,0],P[:,1];amp=2*H0*e*np.sqrt((3*(1.5*x*x-.5))**2+(6*x*y)**2);print('g',g,'Dichte',round(3*g/(4*math.pi*6.674e-11*R*1e3)),'H0',round(H0),'Hub',{q+1:round(float(amp[q]),1) for q in range(60) if art[q] in('Küste','Vulkaninsel')})
see=Tm[:,((1-K['land'])>.95)];se=np.where((1-K['land'])>.95)[0];lt=np.degrees(np.arcsin(Q[se,2]))
print('Meer unter -1.5 Grad, noerdlichste/suedlichste Eisgrenze je Monat',[(round(lt[(see[m]<-1.5)&(lt>0)].min()) if ((see[m]<-1.5)&(lt>0)).any() else None,round(lt[(see[m]<-1.5)&(lt<0)].max()) if ((see[m]<-1.5)&(lt<0)).any() else None) for m in range(12)])
print('Haefen kaeltester Monat',{q+1:(int(K['TP'][:,q].argmin())+1,round(K['TP'][:,q].min())) for q in range(60) if art[q]=='Küste'})
print('Amplitude Gebirge/Kessel',{q+1:(round(K['TP'][:,q].min()),round(K['TP'][:,q].max())) for q in range(60) if art[q] in('Gebirge','Kessel','Pass')})
json.dump({str(k):v for k,v in out.items()},open('pegel.json','w'))
