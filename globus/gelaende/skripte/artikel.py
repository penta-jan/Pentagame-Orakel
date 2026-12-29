import json,re
N='Großstadt|Deichstadt|Mühlenstadt|Lagunenstadt|Ziegelstadt|Speicherstadt|Werftstadt|Brückenstadt|Hafenstadt|Siedlerhafen|Auswandererhafen|Holzhafen|Steinhafen|Weidenhafen|Winterhafen|Kautschukmarkt|Wollmarkt|Klärteiche|Fischerdorf|Flößerdorf|Brückendorf|Hirtendorf'
D=json.load(open('daten_v27.json'))
for w in D['w']:w['t']=re.sub(rf'^(Der|Die|Das) (?=({N}))','',w['t'])
s=json.dumps(D,ensure_ascii=False).replace('nach Norden zum Steinhafen','nach Norden bis Steinhafen');open('daten_v27.json','w').write(s)
E='Siedlerhafen|Auswandererhafen|Steinhafen|Kautschukmarkt|Wollmarkt|Lagunenstadt|Speicherstadt|Ziegelstadt|Hirtendorf|Winterhafen'
def f(p):
    s=open(p).read();a=s
    s=re.sub(rf'\bname: (Der|Die|Das) (?=({N}))','name: ',s)
    s=re.sub(rf'\bbis (zum|zur) (?=({E}))','bis ',s)
    s=re.sub(rf'\bvom (?=({E}))','von ',s)
    s=re.sub(rf'\b(zum|zur) (?=({E}))','nach ',s);s=re.sub(rf'\b(Zum|Zur) (?=({E}))','Nach ',s)
    s=re.sub(rf'\b(über|Über|und) den (?=({E}))',r'\1 ',s);s=re.sub(rf'\b(liegt|ist) der (?=({E}))',r'\1 ',s)
    s=re.sub(rf'(    |8 )(Der|Die|Das) (?=({E}) ?(ist|,))',r'\1',s);s=s.replace('8 Der Kautschukmarkt','8 Kautschukmarkt')
    if s!=a:open(p,'w').write(s)
    for x,y in zip(a.split('\n'),s.split('\n')):
        if x!=y:print(p,'|',*[y[max(0,m.start()-28):m.end()+22] for m in re.finditer(N,y)],sep='\n     ')
for p in('orte.yaml','wege.yaml','wasser.yaml','globus.py'):f(p)
print([(w['n'],w['t']) for w in D['w']])
