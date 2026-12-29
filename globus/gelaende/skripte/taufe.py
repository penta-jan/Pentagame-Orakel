# traegt Jans Namen ein (aus namen_v22/daten_v22), legt gleichnamige Nachbarn auf den Grenzbildern zusammen
import json,re
ziel='/home/claude/globus/';O=json.load(open('namen_v22.json'));D=json.load(open('daten_v22.json'))
alt=dict(z.strip().split(' ',1) for z in open('taufe.txt') if z.strip());N={k:v for k,v in alt.items() if k[0]!='C'};N['L22']='Große Wüste';N['F40']='Großer Strom'
for z in open('taufe2.txt'):
    w=z.split();k=[x for x in w if re.fullmatch('[A-Z]\\d+',x)]
    for x in k:N[x]=' '.join(w[len(k):])
def fall(n): # Genitiv
    m=re.fullmatch('(.+)er (Fluss|Strom)',n)
    if m:return 'des '+' '.join(x[:-2]+'en' if x.endswith('er') else x for x in n.split()[:-1])+(' Flusses' if m[2]=='Fluss' else ' Stroms')
    return ('des '+n+('es' if n.endswith('ss') else 's')) if ' ' not in n else 'des '+n.replace('er ','en ',1)+'es'
for i,x in enumerate(O['K']):
    l=N[re.match(r'Küste von (L\d+)',x[1])[1]];N['K'+str(i+1)]={'Nördliches Eisschild':'Nördliche Eisküste','Südliches Eisschild':'Südliche Eisküste'}.get(l,'Küste von '+l)
for i,x in enumerate(O['D']):N['D'+str(i+1)]='Mündung '+fall(N[re.search(r'F\d+',x[1])[0]])
json.dump(N,open('namen_alle.json','w'),ensure_ascii=False,indent=0);print({k:v for k,v in N.items() if k[0] in 'KD'})
for c in O:
    if c not in('alt',):
        for i,x in enumerate(O[c]):x[2]=N.get(c+str(i+1),'')
for x in O['K']:x[1]=re.sub(r'\b([LM]\d+)\b',lambda m:m[1]+(f' ({N[m[1]]})' if m[1] in N else ''),x[1])
O['alt']=alt
MEER={**{q:'N' for q in(5,22)},**{q:'O' for q in(31,33,49,50,55,56,59,60)},**{q:'W' for q in(3,6,9,14,16,24,30,35)}}
MT={'N':('ins Nordmeer','über das Nordmeer'),'O':('in den Östlichen Ozean','über den Östlichen Ozean'),'W':('in den Westlichen Ozean','über den Westlichen Ozean')}
BERG={40:'W',42:'W',43:'N',45:'N',46:'S',47:'S'};nb_={'N':'Nordberge','S':'Westerberge'}
def berg(s,q):
    b=nb_.get(BERG.get(q))
    if not b:return s
    return s.replace('in die Wetterwand','in die '+b).replace('an der Wetterwand','an den '+b+'n').replace('zur Wetterwand','zu den '+b+'n').replace('die Wetterwand','die '+b).replace('der Wetterwand','der '+b)
R=[('des Großen Stroms','des Nordflusses'),('Großen Strom','Nordfluss'),('Großer Strom','Nordfluss'),('Große Strom','Nordfluss'),('des Quellflusses','des Großen Stroms'),('den Quellfluss','den Großen Strom'),('dem Quellfluss','dem Großen Strom'),('der Quellfluss','der Große Strom'),('Quellfluss','Großer Strom'),('Kesselland','Kraterland'),('große Schlucht','Große Schlucht'),('großen Schlucht','Großen Schlucht')]
def tausch(o):
    if isinstance(o,str):
        for a,b in R:o=o.replace(a,b)
        return o
    if isinstance(o,list):return [tausch(x) for x in o]
    if isinstance(o,dict):return {k:tausch(v) for k,v in o.items()}
    return o
def krater(o):
    if isinstance(o,str):return o if o=='Der Kessel' else re.sub('Kessel(s?)',r'Krater\1',o)
    return [krater(x) for x in o] if isinstance(o,list) else {k:krater(v) for k,v in o.items()} if isinstance(o,dict) else o
for i,l in enumerate(D['e'],1):
    for x in l:
        x[1]=berg(x[1],x[0])
        if 'weit hinüber ins' in x[1]:
            a,b=MEER[i],MEER[x[0]];x[1]=re.sub(r'weit hinüber ins (Regenmeer|Flutmeer|Stille Meer)','weit '+(MT[b][1] if a==b else 'hinüber '+MT[b][0]),x[1])
D.pop('g',None);D.pop('f',None);D=tausch(D);D=krater(D);json.dump(D,open(ziel+'daten.json','w'),ensure_ascii=False,separators=(',',':'))
tx=open(ziel+'daten.json').read();print('Reste',{w:sorted(set(re.findall(r'[^"]*'+w+r'[^"]*',tx)))[:6] for w in('Regenmeer','Flutmeer','Stille','Quellfluss','Wetterwand','Großen Strom','Nordfluss','Westlichen')})
json.dump(O,open(ziel+'namen.json','w'),ensure_ascii=False,separators=(',',':'))
# Grenzbilder
src=open('teile3.py').read();exec(src.split("OUT={};num={}")[0]);import cv2,collections;from PIL import Image
exec("Wd,Ht=4096,2048"+src.split("Wd,Ht=4096,2048")[1].split("exec(open('bild.py')")[0]);exec("def bild(lab"+src.split("def bild(lab")[1].split("from PIL import Image")[0])
Y=np.load('teile5.npz')
def eins(lab,c):
    l=lab.copy();g={}
    for i,x in enumerate(O[c]):
        v=lab[t_.query(np.array(x[0])/np.linalg.norm(x[0]))[1]];n_=N.get(c+str(i+1))
        if v<0:print('daneben',c,i+1);continue
        if n_:
            if n_ in g:l[lab==v]=g[n_]
            else:g[n_]=v
    return l
t_=t if hasattr(t,'query') else cKDTree(S)
T_=[(220,60,60),(60,110,220),(240,170,40),(150,70,190),(40,160,90),(230,110,170)]
bild(eins(L,'L'),ziel+'g_L.png',(120,20,20),T_,46,aussen=False,breit=1);bild(eins(G,'G'),ziel+'g_G.png',(90,40,0),[(150,70,20),(220,120,40),(110,60,60),(200,90,90)],95);bild(eins(M,'M'),ziel+'g_M.png',(235,250,255),[(90,200,255),(30,90,200),(120,120,255),(40,190,170),(200,220,255)],60,aussen=False,breit=1)
bild(eins(Y['w'],'W'),ziel+'g_W.png',(10,50,15),[(20,110,40),(120,170,30),(0,90,100),(80,140,90),(60,70,20)],105,aussen=True);bild(eins(Y['t'],'T'),ziel+'g_T.png',(120,60,0),[(240,150,30),(200,70,40),(250,210,60),(150,90,120)],95,aussen=True)
