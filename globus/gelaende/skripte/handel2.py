import json,numpy as np,yaml
from scipy.spatial import cKDTree
R_='/home/claude/reise/'
D=json.load(open(R_+'daten_v27.json'));H=json.load(open('handel.json'));SEE=list(H);D['v'].update(H)
s5=open('sandmeer5.py').read();Kl=np.load('klima.npz');U=Kl['U'];tq=cKDTree(Kl['Q']);a=s5.index("WK=(");c=s5.index("OA_=(1,15");ns=dict(np=np,D=D,U=U,tq=tq,SEE=SEE);exec(s5[a:c],ns);fahrt=ns['fahrt']
hm=lambda x:round(float(1/np.mean(1/x)),2)
W=lambda k:[[hm(t[[9,10,11,0]]),hm(t[[3,4,5,6]]),hm(np.r_[t[[1,2]],t[[7,8]]])] for t in(fahrt(k,0),fahrt(k,1))]
# Probe: bestehende Seewege nachrechnen
alt=yaml.safe_load(open(R_+'wege.yaml'))['wege'];SEE+=['9-50','59-60','30-59']
for k in('9-50','59-60','30-59'):print('Probe',k,W(k),alt[k]['wind'])
T={'3-16':'Küstenfahrt. Obst, Vieh und Getreide gegen edles Holz.','5-22':'Küstenfahrt am Eis entlang, nur im Sommerhalbjahr. Felle nach Süden, Mehl und Öl nach Norden.','49-56':'Küstenfahrt. Honig, Öl und Töpferware gegen Kakao und Holz.','35-50':'Verbindet die beiden großen Flüsse des Südens. Fisch und Schiffsholz gegen Hafer und Tuch.',
'16-30':'Getreide zur Ringinsel, Butter, Käse und Wolle zurück.','22-33':'Nur im Sommerhalbjahr. Was der Kalte Fluss herunterbringt, gegen Salz und Töpferware.','56-59':'Getreide zur Insel, Lehmziegel und Kakao zurück.','24-31':'Fast alles, was die neue Siedlung braucht, kommt auf diesem Weg.',
'14-24':'Um die Schlangeninsel herum. Über die Berge geht niemand, also fährt man.','33-59':'Von Insel zu Insel. Salz und Töpferware gegen Kakao und Ziegel.','55-59':'Von Insel zu Insel. Pilze, wenn jemand vorbeikommt.','14-30':'Von Insel zu Insel. Heu gegen Butter und Käse.','14-59':'Quer über den Ozean, von der Schlangeninsel zur Großen Ostinsel. Von hier geht es in alle Richtungen weiter.',
'49-60':'Große Linie. Obst, Honig und Öl für die Großstadt, dazu alles aus Westien, was in Drudien an Land geht.','50-60':'Große Linie. Hafer und Bauholz nach Norden, Getreide, Tuch und Auswanderer nach Süden.','3-60':'Große Linie von Küste zu Küste. Tuch und Pferde gegen Obst und Vieh.','9-60':'Große Linie von Küste zu Küste, die längste von allen. Getreide und Tuch gegen Reis und Flussboote.','31-60':'Große Linie. Getreide und Tuch gegen Fisch, Stein und Holz aus dem Norden.'}
L=lambda v:np.linalg.norm(np.diff(np.array(v),axis=0),axis=1).sum()*2600
z=['# Handelsrouten über das Meer (Jan, 28.12.2026, 22:00 und 22:04). Nur für Schiffe und Waren, keine Lesewege: Sie gehören nicht zu den 132 Wegen in wege.yaml,','# haben kein Orakelpaar und kommen in keiner Rundreise vor. Format wie wege.yaml. linie: große Linie der Großstadt (60), von Jan genannt.','handel:']
for k in H:
    km=int(round(L(H[k]),-1));art='see' if km>3000 else 'ueberfahrt';z.append(f'  {k}: {{art: {art}, km: {km}, abschnitte: [[{km}, {art}, schiff]], wind: {W(k)}, linie: {"ja" if k.endswith("-60") else "nein"}, notiz: "{T[k]}"}}')
open(R_+'handel.yaml','w').write('\n'.join(z)+'\n')
D2=json.load(open(R_+'daten_v27.json'));D2['hv']=H;json.dump(D2,open(R_+'daten_v27.json','w'),ensure_ascii=False)
