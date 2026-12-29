# Rohfassung von wege.yaml aus Karte und Gelaendemodell (nur einmal noetig, danach wird wege.yaml von Hand gepflegt)
import json,numpy as np
from scipy.spatial import cKDTree
Z=np.load('/tmp/g/netz.npz');S,h,eis,sumpf,nb,dd,oz=[Z[k] for k in('S','h','eis','sumpf','nb','dd','oz')];t=cKDTree(S);vg=np.load('/tmp/g/veg.npz')['v']
D=json.load(open('/home/claude/globus/daten.json'));U=json.load(open('/tmp/g/umgebung.json'));W=np.array([w['p'] for w in D['w']]);W/=np.linalg.norm(W,axis=1)[:,None]
zr=np.array([U[str(i+1)]['zr'] for i in range(60)])
VG=['eis','tundra','wald','wald','wald','urwald','wald','steppe','steppe','wueste','bergweide','sumpf','kultur','lava','wueste','wueste']
E={}
for i,l in enumerate(D['e']):
    for x in l:E[i+1,x[0]]=x
out=[];stat={}
for (a,b),x in sorted(E.items()):
    if a>b:continue
    k=f'{a}-{b}';lab,_,hin=D['n'][k][:3];km=x[3];v=np.array(D['v'][k]);tx=x[1];r=''
    art='flug' if x[2]==3 else 'see' if x[2]==1 else 'tunnel' if x[2]==2 else 'ueberfahrt' if 'setzt mit dem Boot' in tx else 'fluss' if 'Fluss' in lab and 'fahrt' in lab else 'kanu' if 'Kanu' in lab else 'schlitten' if 'Schlitten' in lab else 'land'
    f=np.concatenate([p+(q-p)*np.linspace(0,1,12,endpoint=False)[:,None] for p,q in zip(v[:-1],v[1:])]);f/=np.linalg.norm(f,axis=1)[:,None];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))];l*=km/l[-1]
    ps=[]
    if art in('land','kanu','schlitten'):
        j=t.query(f)[1];q=np.arange(0,km,10.);H=np.interp(q,l,h[j])*2000;V=[VG[vg[j[np.argmin(abs(l-m))]]] for m in q];g=[]
        stg=np.abs(np.gradient(np.convolve(np.pad(H,3,mode='edge'),np.ones(7)/7,'valid'),10.))
        for m,y,hh,s in zip(q,V,H,stg):
            P_=f[np.argmin(abs(l-m))];dk=np.linalg.norm(W-P_,axis=1)*2600;nah=dk.min();st=(np.where(dk<450,zr,0)).max()
            ge='gebirge' if y not in('eis','kultur') and (y=='bergweide' or hh>1700 or s>7) else y
            if y=='bergweide':ge='gebirge'
            if y=='kultur':w='strasse' if st>=.45 else 'landstrasse'
            elif nah<120 or 'Straße' in lab and nah<350:w='schotter'
            elif nah<450 or 'Straße' in lab and ge!='wueste':w='pfad'
            else:w='pfad' if ge in('wald','steppe') and nah<650 else 'weglos'
            if ge=='eis' or art=='schlitten' and ge in('tundra','gebirge') :w='schlitten';ge='eis'
            g.append((ge,w))
        seg=[]
        for y in g:
            if seg and seg[-1][1:]==list(y):seg[-1][0]+=10
            else:seg.append([10,*y])
        while len(seg)>1 and min(s[0] for s in seg)<max(60,km*.05):   # kleine Stuecke dem laengeren Nachbarn zuschlagen
            i=min(range(len(seg)),key=lambda i:seg[i][0]);n=max([n for n in(i-1,i+1) if 0<=n<len(seg)],key=lambda n:seg[n][0]);seg[n][0]+=seg[i][0];del seg[i]
            m=[]
            for s in seg:
                if m and m[-1][1:]==s[1:]:m[-1][0]+=s[0]
                else:m.append(s)
            seg=m
        ps=[];i=0   # Paesse: Gipfel mit mindestens 500 m Abstieg auf beiden Seiten
        for i in range(1,len(H)-1):
            if H[i]>=1200 and H[i]==H[max(0,i-3):i+4].max():
                li=H[:i][::-1];re=H[i+1:];ml=mr=H[i]
                for z in li:
                    if z>H[i]:break
                    ml=min(ml,z)
                for z in re:
                    if z>=H[i]:break
                    mr=min(mr,z)
                if H[i]-ml>=500 and H[i]-mr>=500:ps.append([int(round(i*10,-1)),int(round(H[i],-2))])
        auf=int(round(np.clip(np.diff(np.convolve(np.pad(H,2,mode='edge'),np.ones(5)/5,'valid')),0,None).sum(),-2));ab=int(round(auf-(H[-1]-H[0]),-2));kan=D['kanu'].get(k)
        if kan:
            n_=len(v)-1;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];e=int(round(km*L[kan[1]]/L[-1],-1));seg=[[e,'sumpf','kanu'],[km-e,'gebirge','pfad']]
        r=f', auf: {auf}, ab: {ab}'+(f', paesse: {ps}' if ps else '')
    elif art=='tunnel':
        u=D['uw'].get(k,[]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))];w=[int(round(km*(L[min(q,len(L)-1)]-L[p])/L[-1],-1)) for p,q in u]
        seg=[[w[0],'unterfluss','boot'],[km-w[0],'tunnel','fuss']] if lab=='Unterirdischer Fluss' else [[km-sum(w),'tunnel','fuss']]+([[sum(w),'tunnel','tauchen']] if w else [])
    elif art=='fluss':
        z='beides' if 'erst flussab' in tx else 'hinab' if 'hinab' in tx or 'flussab' in tx else 'hinauf';seg=[[km,'fluss',z]]
    else:seg=[[km,art,'flugzeug' if art=='flug' else 'schiff']]
    out.append(f'  {k}: {{art: {art}, km: {km}, abschnitte: [{", ".join("["+", ".join(map(str,s))+"]" for s in seg)}]{r}}}')
    stat[art]=stat.get(art,0)+1
open('/home/claude/reise/roh.yaml','w').write('\n'.join(out)+'\n');print(stat,sum(map(len,out)))
