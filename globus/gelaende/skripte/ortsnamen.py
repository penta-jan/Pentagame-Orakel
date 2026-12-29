# nach taufe.py: Ortsnamen statt Orakeltitel (Titel bleibt als Feld ti)
import json
f='/home/claude/globus/daten.json';d=json.load(open(f));N={int(z.split()[0]):z.strip().split(' ',1)[1] for z in open('/tmp/g/ortsnamen.txt')};assert len(set(N.values()))==60
X={46:'Kupferhütte in kahler Steppe am Tunnelmund',38:'Härterei an der eiskalten Furt im dunklen Wald'}
for w in d['w']:w.setdefault('ti',w['t']);w['t']=N[w['n']];w['x']=X.get(w['n'],w['x'])
json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
