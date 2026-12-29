import json
f='/home/claude/globus/daten.json';D=json.load(open(f));V=json.load(open('/tmp/g/dat_v15b.json'));U=json.load(open('/tmp/g/umgebung.json'));gr=['heiß und trocken','warm, mit Trockenzeit','warm und feucht','kühl','kalt'];W=D['w']
for w,o in zip(W,V['w']):
    w['x']=o['x'];w['z']=w['z'].split(',')[0]+', '+gr[w['q']];u=U[str(w['n'])];nat=[a for a,b in u['w'] if b>.15][:2];nat=[{'Regenwald, kühl':'kühler Regenwald','Marsch und Mangrove':'Marsch','Wüste':'Steinwüste','Lavafeld':'Lavagestein'}.get(a,a) for a in nat];k=u['k']
    w['u']=('fast nur Kulturland; ursprünglich ' if k>.8 else 'viel Kulturland, dazu ' if k>.45 else 'etwas Kulturland, sonst ' if k>.12 else '')+' und '.join(nat)+('; ein See in der Nähe' if u['see']<2.5 else '')

for n in(1,15,17,28,34):W[n-1]['u']='grüner Einbruch in einer Ebene aus grauem Lavagestein; unten '+{1:'Savanne',15:'Buschwald',17:'Savanne',28:'Savanne',34:'Gestrüpp'}[n]
D['vk']=json.load(open('/tmp/g/vulkane.json'))
W[7]['a']='Flussebene';W[7]['u']='Sümpfe und Savanne, dahinter das graue Lavagestein';W[10]['u']='Bergweide und Grassteppe am großen Kratersee'
for n,x in {14:'Heuschober am Rand des Küstenwalds, im Süden der langen Insel',24:'Neue Siedlung auf frischer Lava, im Norden der langen Insel, jenseits der Berge',30:'Weidehof am inneren Ufer der nebligen Ringinsel',33:'Töpferei in den Salzwiesen, auf der größten Insel der Kette',55:'Einsame Bucht an der Meerenge, Nebelwald voller Pilze',59:'Lehmgrube am Hafen der großen Insel, unter Schlingpflanzen',19:'Badehaus an heißen Quellen, wo der Strom aus der Schlucht tritt',7:'Steinmetzdorf am See, wo die Straße über die Hochebene beginnt',5:'Winterhafen am Eisrand, Holzhäuser unter langsam wachsenden Fichten',11:'Hirtenlager am Kratersee; am anderen Ufer liegt er unter Eis',26:'Kräuterhaus am Waldrand, unter den Gletschern des Kraterrands, mit kleinem Flugfeld',2:'Weingarten am Rand der großen Wüste, gleich neben dem Tunnelmund',42:'Holzfällerlager im lichten Kiefernwald unter kahlen Gipfeln',57:'Furt im Silberbusch, wo der Strom aus der Schlucht tritt'}.items():W[n-1]['x']=x
for n in(14,24,30,33,55,59):W[n-1]['a']='Insel'
for n in(7,12,40):W[n-1]['o']=W[n-1]['o'].replace('Fuß des Passes','Beginn des Bergpfads' if n==40 else 'Beginn der Straße über die Hochebene')
W[6]['o']='Ort am See, Beginn der Straße über die Hochebene'
json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
