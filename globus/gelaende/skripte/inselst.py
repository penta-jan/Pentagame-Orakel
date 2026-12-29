import json,re
def r(f,ps):
    s=open(f).read()
    for a,b in ps:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
s=open('handel.yaml').read()
s=re.sub(r'^  (3-60|9-60): .*\n','',s,flags=re.M)
s=s.replace("linie: große Linie der Großstadt (60), von Jan genannt.","linie: große Linie. Weiteste Strecke ohne Halt: jeder macht irgendwo Pause (Jan, 22:09), darum gibt es keine direkten Linien von Drudien nach Westien.")
s=re.sub(r'^(  14-59: .*)linie: nein(.*notiz: ").*"\}',r'\1linie: ja\2Die Verbindung zwischen Ost und West. Alles, was Drudien und Westien einander verkaufen, fährt hier entlang und macht an beiden Enden Halt."}',s,flags=re.M)
s=s.replace("Große Linie. Obst, Honig und Öl für die Großstadt, dazu alles aus Westien, was in Drudien an Land geht.","Große Linie. Obst, Honig und Öl für die Großstadt, Tuch und Metallwaren zurück.")
open('handel.yaml','w').write(s)
M={3:(4,50000),50:(4,55000),31:(4,50000),59:(4,40000),14:(4,35000),16:(3,18000),35:(3,15000),24:(3,8000),33:(3,5000),30:(2,4000),5:(2,500)}
t={59:'"Ziegel, Kakao, Trinkwasser und Vorräte für Schiffe; Umschlag zwischen Ost und West", "Getreide, Brennholz, Reis"',14:'"Heu, Vieh, Salzfleisch und Trinkwasser für Schiffe, Lagerhäuser; Umschlag zwischen Ost und West", "Getreide, Werkzeug, Tauwerk"',24:'"Umschlag zwischen Lagunenstadt und Westien, sonst noch im Aufbau", "fast alles"'}
L=open('markt.yaml').read().split('\n');k=[];zl=[]
for z in L:
    m=re.match(r'(\d+): \[(\d), (\d+), (.*)\]$',z)
    if m:
        n=int(m[1]);st,ew=M.get(n,(int(m[2]),int(m[3])));zl.append((n,st,ew,t.get(n,m[4])))
    elif z:k.append(z)
zl.sort(key=lambda x:(-x[1],-x[2]))
open('markt.yaml','w').write('\n'.join(k+[f'{n}: [{s_}, {e}, {x}]' for n,s_,e,x in zl])+'\n');print(len(zl))
r('orte.yaml',[('bis zum Heuschober auf der Schlangeninsel','bis zur Speicherstadt auf der Schlangeninsel'),('Zur Lehmgrube auf der Großen Ostinsel','Zur Ziegelstadt auf der Großen Ostinsel')])
D=json.load(open('daten_v27.json'))
for q in('3-60','9-60'):D['hv'].pop(q)
W={w['n']:w for w in D['w']}
W[59]['t']='Die Ziegelstadt';W[59]['x']='Hafenstadt aus rotem Lehm auf der großen Insel mitten im Ozean, wo die Schiffe zwischen Ost und West Halt machen; dahinter die Lehmgruben, unter Schlingpflanzen'
W[14]['t']='Die Speicherstadt';W[14]['x']='Hafenstadt voller Lagerhäuser im Süden der langen Insel, wo die Schiffe zwischen Ost und West Halt machen; dahinter Heuwiesen am Rand des Küstenwalds'
json.dump(D,open('daten_v27.json','w'),ensure_ascii=False)
