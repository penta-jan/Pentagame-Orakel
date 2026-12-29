import sys,os,re,json;os.chdir('/tmp/g');sys.argv=['x']
exec(open('land1.py').read().split("if __name__")[0].replace("B='v34_sicher/'","B='v37_sicher/'"))
R_='/home/claude/reise/';F=np.load('fjord.npy',allow_pickle=True).item();neu=F['neu'];P13=F['P13'];O={i+1:fl([w['p']])[0] for i,w in enumerate(D['w'])};O[13]=P13;r4=lambda v:[[round(float(x),4) for x in p] for p in v]
# 1-11: altes Stueck vom Gehoeft bis vor die Bucht behalten (Suedtor), dann gerade hinein
v=V['1-11'];v=v if np.linalg.norm(v[0]-O[1])<.05 else v[::-1]
i=int(np.argmin(abs(np.degrees(np.arcsin(v[:,2]))+13)));w=weg(v[i],O[11],'stein');neu['1-11']=np.vstack([v[:i],w])
for _ in range(6):q=neu['1-11'];a=max(1,i-4);b_=i+6;q[a:b_]=fl(q[a-1:b_-1]+2*q[a:b_]+q[a+1:b_+1])
# 7-13: Abstand zur Oase 17
G.clear();to=cKDTree(S[z['oase']==17]);nah=to.query(S)[0]<np.radians(1.1);alt_m=m;m=m&~nah;neu['7-13']=weg(O[7],O[13],'stein');m=alt_m;G.clear()
A=M;print('frei',{k:round(float((~m[t.query(dicht(neu[k],6))[1]]).mean()),2) for k in('1-11','8-12','17-20','13-15','7-13')})
q=dicht(neu['34-43'][F['i8']:],8);print('34-43 auf Stein nach 8:',int(M[t.query(q)[1]].sum()),'von',len(q))
for k,v in neu.items():
    a,b_=map(int,k.split('-'));v=np.array(v)
    if np.linalg.norm(v[0]-O[a])>np.linalg.norm(v[-1]-O[a]):v=v[::-1]
    D['v'][k]=r4(v);neu[k]=v
def smi(k):
    v=neu[k];u=t.query(v)[1];on=~(z['oase'][u]>0);i0=0
    while z['oase'][u[i0]]>0:i0+=1
    i1=len(v)-1
    while z['oase'][u[i1]]>0:i1-=1
    return [[max(0,i0-1) if i0 else 0,min(len(v)-1,i1+1)]]
for k in('1-11','8-12','17-20','13-15','7-13'):D['sm'][k]=smi(k)
v=neu['34-43'];D['sm']['34-43']=[[D['sm']['34-43'][0][0],int(np.argmin(np.linalg.norm(v-O[8],axis=1)))]]
print({k:D['sm'][k]+[len(neu[k])] for k in neu if k in D['sm']})
# Gelaende der Landwege
VN={0:'eis',1:'tundra',2:'wald',3:'wald',4:'wald',5:'urwald',6:'wald',7:'steppe',8:'steppe',9:'wueste',10:'gebirge',11:'sumpf',12:'kultur',13:'lava',14:'wueste',15:'wueste'}
def ab(v):
    f=dicht(v,8);u=t.query(f)[1];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]*2600;g=[VN[int(x)] for x in vg[u]];o=[]
    for x,y in zip(l,g):
        if not o or o[-1][0]!=y:o.append([y,x,x])
        o[-1][2]=x
    while len(o)>1 and min(q[2]-q[1] for q in o)<110:
        j=min(range(len(o)),key=lambda j:o[j][2]-o[j][1]);n_=max([q for q in(j-1,j+1) if 0<=q<len(o)],key=lambda q:o[q][2]-o[q][1]);o[n_][1]=min(o[n_][1],o[j][1]);o[n_][2]=max(o[n_][2],o[j][2]);o.pop(j)
        j=0
        while j<len(o)-1:
            if o[j][0]==o[j+1][0]:o[j][2]=o[j+1][2];o.pop(j+1)
            else:j+=1
    hh=h[u]*2000;hs=np.interp(np.arange(0,l[-1],25),l,hh);d=np.diff(hs);return [[a_,round(y-x)] for a_,x,y in o],round(l[-1]),round(d[d>0].sum(),-2),round(-d[d<0].sum(),-2),round(hh.max()),round(l[int(hh.argmax())])
for k in('13-18','13-23'):print(k,ab(neu[k]))
i8=D['sm']['34-43'][0][1];print('34-43 Land',ab(neu['34-43'][i8:]),'Stein',round(L(neu['34-43'][:i8+1])))
print({k:round(L(neu[k])) for k in neu})
s5=open('sandmeer5.py').read();Kl=np.load('klima.npz');a=s5.index("WK=(");c=s5.index("OA_=(1,15");ns=dict(np=np,D=D,U=Kl['U'],tq=cKDTree(Kl['Q']),SEE=[]);exec(s5[a:c],ns);hm=lambda x:round(float(1/np.mean(1/x)),2)
W_=lambda k:[[hm(q[[9,10,11,0]]),hm(q[[3,4,5,6]]),hm(np.r_[q[[1,2]],q[[7,8]]])] for q in(ns['fahrt'](k,0),ns['fahrt'](k,1))]
for k in('1-11','8-12','17-20','13-15','7-13','34-43'):print(k,W_(k))
w=np.degrees(np.arccos(P13[0]));print('13 Planet hoch',90-w,'Breite',np.degrees(np.arcsin(P13[2])))
try:
    T1=np.load('teile1.npz');Lb=T1['L'];print('L-Teil 13 neu',Lb[t.query(P13)[1]],'alt',Lb[t.query(fl([json.load(open(B+"daten_v27.json"))["w"][12]["p"]])[0])[1]],{i+1:int(Lb[t.query(fl([e[0]])[0])[1]]) for i,e in enumerate(N['L']) if e[0]})
except Exception as x:print(x)
json.dump(D,open('fjord_D.json','w'),ensure_ascii=False)
D2=dict(D);D2['w'][12]['p']=r4([P13])[0];json.dump(D2,open('/tmp/vor.json','w'),ensure_ascii=False)
import zeichne;zeichne.karte('/tmp/st.png',6,-5,52,dat='/tmp/vor.json')
