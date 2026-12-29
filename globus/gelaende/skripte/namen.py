import json,sys
BT=json.load(open('/tmp/g/boot.json'));UF=json.load(open('/tmp/g/ufer.json'))
f='/home/claude/globus/daten.json';D=json.load(open(f));art={w['n']:w['a'] for w in D['w']}
FL={'Großer Strom':(38,37,39,6),'Trockenfluss':(48,44,41,9),'Eisfluss':(54,53,52,50),'Quellfluss':(19,10,25,35),'Klarer Fluss':(57,51,58,60),'Moorfluss':(23,4,32,31)}
DAT={'Großer Strom':'dem Großen Strom','Klarer Fluss':'dem Klaren Fluss'}
N={};E={(a+1,e[0]):e for a,l in enumerate(D['e']) for e in l}
tour=[{frozenset(p) for p in zip(t[1],t[1][1:]+t[1][:1])} for t in D['t']]
for k in D['v']:
    a,b=map(int,k.split('-'));e=E[a,b];kd=e[2];ar={art[a],art[b]};fl=[n for n,t in FL.items() if a in t and b in t]
    if {a,b}=={8,40}:n,l,i='Kanufahrt und Bergpfad',2,'Mit dem Kanu durch die Sümpfe, erst flussab, dann flussauf. Am Ende geht es zu Fuß über den Bergpfad.'
    elif kd==3:n,l,i='Flugverbindung',3,'Nur von Flughafen zu Flughafen.'
    elif kd==2:
        u=D['uw'].get(k)
        if u and max(j-i for i,j in u)>8:n,l,i='Unterirdischer Fluss',0,'Vom Kessel aus mit dem Boot durchs Dunkel, bis sich der Tunnel in der Wand der großen Schlucht öffnet. Dann hinüber und auf der anderen Seite zu Fuß weiter durch den Berg.'
        elif u:n,l,i='Tunnel, teils geflutet',0,'Ein kurzes Stück steht unter Wasser. Dort braucht man eine Taucherausrüstung.'
        else:n,l,i='Trockener Tunnel',0,'Der einzige Tunnel ohne Wasser.'
    elif kd==1:n,l,i='Seereise',1,'Weit über das offene Meer, in ein anderes der drei Meere. Unterwegs sinkt der Planet unter den Horizont.'
    elif 'Vulkaninsel' in ar:n,l,i='Überfahrt zur Insel',1,'Mit dem Boot.'
    elif k in BT:n,l,i=('Flussfahrt auf '+DAT.get(fl[0],'dem '+fl[0]) if fl else 'Flussfahrt'),1,'Mit dem Boot. So lässt sich am meisten mitnehmen.'
    elif 'Pass' in ar:n,l,i='Straße über die Hochebene',2,'Man braucht Reittiere, Proviant und Zelte.'
    elif {a,b} in({26,27},{26,53}):n,l,i='Schlittenweg über das Eis',2,'Mit dem Schlitten über den Gletscher. Tief darunter fließt der Ausfluss des Kratersees.'
    elif ar=={'Küste'}:n,l,i='Küstenstraße',2,''
    elif ar=={'Gebirge'}:n,l,i='Gebirgsweg',2,'Mit Eseln.'
    elif UF.get(k,0)>.5:n,l,i='Straße am Flussufer',2,''
    elif 'Gebirge' in ar:n,l,i='Straße ins Gebirge',2,'Im Gebirge mit Eseln.'
    else:n,l,i='Straße',2,''
    fs=frozenset((a,b));r=[t[0] for t,s in zip(D['t'],tour) if fs in s]
    if 'Fähre' in e[1]:i=(i+' Unterwegs eine Fähre.').strip()
    if '(über eine Brücke)' in e[1]:i=(i+' Unterwegs eine Brücke.').strip()
    if l==2 and UF.get(k,0)>.35 and n!='Straße am Flussufer' and 'Kanu' not in n:i=(i+' Ein gutes Stück führt sie am Flussufer entlang.' if 'traße' in n else i+' Ein gutes Stück führt er am Flussufer entlang.').strip()
    N[k]=[n,l,i,r]
D['n']=N;json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
import collections;print(collections.Counter(v[0] for v in N.values()))
