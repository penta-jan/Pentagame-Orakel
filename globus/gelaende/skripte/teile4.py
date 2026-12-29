import json
exec(open('bild.py').read().split("Hs=cv2")[0].split("_c=np.where")[0])
F=np.load('fl.npz');f_='/home/claude/globus/namen.json';O=json.load(open(f_))
for i,x in enumerate(O['F']):
    v=SW[F[str(i)]].copy()
    for _ in range(3):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
    k=sorted(set(range(0,len(v),3))|{len(v)-1});p=v[k]/np.linalg.norm(v[k],axis=1)[:,None];O['F'][i]=x[:3]+[[[round(float(c),3) for c in q] for q in p]]
json.dump(O,open(f_,'w'),ensure_ascii=False,separators=(',',':'))
