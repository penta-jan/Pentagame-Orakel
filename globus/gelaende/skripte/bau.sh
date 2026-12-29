set -e
cd /tmp/g
python3 wege6.py | grep -E "Auff|Quer" | cut -c1-600
python3 tun.py; python3 quer2.py >/dev/null
python3 -c "
import json;o,q=json.load(open('quer2.json'));json.dump([o,{k:v for k,v in q.items() if k in('4-5',)}],open('quer2.json','w'))"
python3 zonenbild.py 4096 | tail -5; python3 veg.py 4096 > veg.txt; python3 barr.py 4096 | grep "^zu Land"
cp karte.jpg zonen.jpg barrieren.jpg vegetation.jpg /home/claude/globus/; cp neu.json /home/claude/globus/daten.json
python3 /tmp/wegtext.py >/dev/null; python3 jahr.py >/dev/null; python3 namen.py; python3 anpassen.py; python3 texte.py

# danach: trocken.py (keine Fluesse aus Wuesten), Bilder neu, teile.py, teile2.py, teile3.py, teile4.py, teile5.py, teile6.py
