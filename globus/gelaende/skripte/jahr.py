import json,numpy as np
g=json.load(open('pegel.json'));g['19']=g['10'];K=np.load('klima.npz');TP=K['TP'];f='/home/claude/globus/daten.json';D=json.load(open(f));P=np.array([w['p'] for w in D['w']]);art=[w['a'] for w in D['w']]
JZ=['Nordfrühling','Nordsommer','Nordherbst','Nordwinter']
def zeit(ms):
    c=[sum((m-1)//3==j for m in ms) for j in range(4)];return ' und '.join(JZ[j] for j in range(4) if c[j]>=2) or JZ[int(np.argmax(c))]
H0=228;e=.005;x,y=P[:,0],P[:,1];hub=2*H0*e*np.sqrt((3*(1.5*x*x-.5))**2+(6*x*y)**2)
for i,w in enumerate(D['w']):
    n=i+1;w.pop('j',None)
    if str(n) in g:
        q,eis=g[str(n)];q=np.array(q);r=q/q.max();s=[]
        if n in(10,19,25):s.append('zwei Hochwasser im Jahr, eines aus dem Süden und eines aus dem fernen Norden')
        elif r.min()>.45:s.append('das ganze Jahr recht gleichmäßig')
        else:s.append('Hochwasser im '+JZ[int(q.argmax())//3]+(', sonst wenig Wasser' if (r<.12).sum()>=5 else ''))
        if len(eis)>=2:s.append(f'zugefroren rund {len(eis)} Monate, vor allem im '+JZ[(int(TP[:,i].argmin()))//3])
        w['j']=['Der Fluss',', '.join(s)]
    elif art[i] in('Küste','Vulkaninsel'):
        eis=[m+1 for m in range(12) if TP[m,i]<-2];s=f'Ebbe und Flut {hub[i]:.0f} m, je zwei Erdentage lang'
        if len(eis)>=2:s+=f'; im Winter rund {len(eis)} Monate Eis vor dem Hafen'
        w['j']=['Das Meer',s]
json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
for w in D['w']:
    if 'j' in w:print(w['n'],w['j'])
s=open('/home/claude/globus/index.html').read();a="add('p',e.h,'Der Planet');"
if "e.j" not in s:
    assert s.count(a)==1;s=s.replace(a,"if(e.j)add('p',e.j[1],e.j[0]);"+a);open('/home/claude/globus/index.html','w').write(s)
