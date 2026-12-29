import json
exec(open('bild.py').read().split("Hs=cv2")[0].split("_c=np.where")[0])
f_='/home/claude/globus/daten.json';D=json.load(open(f_));t2=cKDTree(S);riv=np.where((A>200)&~oz)[0];tr=cKDTree(S[riv])
AN={w['n']:w['a'] for w in D['w']}
for k,v in D['v'].items():
    a_,b_=map(int,k.split('-'))
    if D['n'][k][1] in(0,3) or D['n'][k][0]=='Seereise':continue
    v=np.array(v);d,q=t2.query(v,k=4);w_=1/(d+1e-4);w_/=w_.sum(1,keepdims=True);e=v+((SW-S)[q]*w_[:,:,None]).sum(1);e/=np.linalg.norm(e,axis=1)[:,None];e[0],e[-1]=v[0],v[-1];D['v'][k]=[[round(float(x),4) for x in p] for p in e]
json.dump(D,open(f_,'w'),ensure_ascii=False,separators=(',',':'))
