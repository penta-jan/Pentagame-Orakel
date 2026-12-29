def ed(f,rs):
    s=open(f).read()
    for a,b in rs:
        assert s.count(a)==1,(f,s.count(a),a[:70]);s=s.replace(a,b)
    open(f,'w').write(s)
ed('/tmp/g/teile3.py',[
 ("x=max(c,key=lambda q:E[q]);","x=max(c,key=lambda q:(q in ben,E[q]));"),
 ("st=[w for w in st if gl_(w)>7]+[w for w in seit if gl_(w)>12]","nahK=lambda w:min(dg(S[w],P[q-1]).min() for q in (3,4,5,18,22,26,36,40,49,56,57))<1.1;st=[w for w in st if gl_(w)>(9 if nahK(w) else 15)]+[w for w in seit if gl_(w)>(12 if nahK(w) else 21)]"),
 ("if a>be and a>20:be,nm=a,k","if a>be and a>45:be,nm=a,k"),
 ("ser=komp(see);","u_,c_=np.unique(M[M>=0],return_counts=True);kl_=[x for x,k in zip(u_,c_) if k*KM<2e4]\nfor x in kl_:k_=np.where(M==x)[0];o_=np.where((M>=0)&(M!=x))[0];M[k_]=M[o_[cKDTree(S[o_]).query(S[k_].mean(0))[1]]]\nser=komp(see);"),
 ("b=min(be)\n","b=min(be);ub=[k for k,v in GT.items() if set(v)&set(na)];b=(0,ub[0]) if len(ub)==1 else b\n"),
])
s=open('/tmp/g/teile3.py').read();i=s.index("exec(open('bild.py').read().split(\"f=lambda a\")[0]");s=s[:i]+"np.savez('fl.npz',**{str(i):y['w'] for i,y in enumerate(zf)})\n";open('/tmp/g/teile3.py','w').write(s)
open('/tmp/g/teile4.py','w').write('''import json
exec(open('bild.py').read().split("Hs=cv2")[0].split("_c=np.where")[0])
F=np.load('fl.npz');f_='/home/claude/globus/namen.json';O=json.load(open(f_))
for i,x in enumerate(O['F']):
    v=SW[F[str(i)]].copy()
    for _ in range(3):v[1:-1]=(v[:-2]+2*v[1:-1]+v[2:])/4
    k=sorted(set(range(0,len(v),3))|{len(v)-1});p=v[k]/np.linalg.norm(v[k],axis=1)[:,None];O['F'][i]=x[:3]+[[[round(float(c),3) for c in q] for q in p]]
json.dump(O,open(f_,'w'),ensure_ascii=False,separators=(',',':'))
''')
ed('/home/claude/globus/index.html',[
 ('<button data-l="0" aria-pressed="true">Tunnel</button></div>','''<button data-l="0" aria-pressed="true">Tunnel</button><button data-l="12" aria-pressed="true">Übrige Wege</button><button data-l="k" aria-pressed="true">Kulissen</button></div>
<p class="l" style="margin:16px 0 0">Zum Benennen, mit Nummern und Grenzen:</p>
<div class="k" id="b" role="group" aria-label="Nummern und Grenzen"></div>
<section id="nl" hidden></section>'''),
 ("#i button{display:block;","#nl{background:var(--feld);border-radius:12px;padding:14px 14px 8px;margin:0 0 16px}#nl .r{max-height:340px;overflow:auto;margin:8px 0 0}#nl label{display:grid;grid-template-columns:44px minmax(0,1fr);gap:2px 8px;padding:7px 4px;border-top:1px solid #35525f}#nl label.w{background:#2c4b5a}#nl b{color:var(--gold);align-self:center;cursor:pointer}#nl input{font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1px solid #48697a;border-radius:6px;padding:5px 8px;width:100%}#nl small{grid-column:2;color:var(--leise);font-size:14px}#nl textarea{width:100%;height:120px;margin-top:8px;font:inherit;font-size:14px;background:var(--bg);color:var(--ink);border:1px solid #48697a;border-radius:6px}\n#i button{display:block;"),
 ("const aus=new Set();","""const aus=new Set();
const ART={L:['Länder','#7a1414'],G:['Gebirge','#6a3000'],M:['Meere','#0d3c66'],K:['Küsten','#8a2a10'],D:['Mündungen','#0b5a6a'],I:['Inseln','#1c5a2a'],F:['Flüsse','#14508a'],S:['Seen','#0a5a86'],V:['Vulkane','#5a1a10']},an=new Set(),EIG={},SP='pentagonien-namen';let NA=null,hier=null;const huell={};
try{Object.assign(EIG,JSON.parse(localStorage.getItem(SP)||'{}'))}catch(e){}
const nam=c=>EIG[c]!==undefined?EIG[c]:NA[c[0]][c.slice(1)-1][2];
function huelle(c,ein){if(!'LGMK'.includes(c))return;if(!huell[c]&&ein){const r=1.0012+'MLGK'.indexOf(c)*.0004;huell[c]=new THREE.Mesh(new THREE.SphereGeometry(r,128,96),new THREE.MeshBasicMaterial({map:lade('g_'+c+'.png'),transparent:true,depthWrite:false}));huell[c].renderOrder=1+'MLGK'.indexOf(c);sc.add(huell[c])}if(huell[c])huell[c].visible=ein}
let schild=[];function schilder(r){schild=[];if(!NA)return;
 if(an.has('F'))NA.F.forEach((f,i)=>{for(const [c,w] of [['#fff',6],[('F'+(i+1))===hier?'#ff5a26':['#0b6fd0','#7a3fc0','#00897b','#c2571a'][i%4],3.6]]){x.strokeStyle=c;x.lineWidth=w;x.lineJoin='round';x.beginPath();let on=0;for(const p of f[3]){const s=sicht(p);if(s){on?x.lineTo(s[0],s[1]):x.moveTo(s[0],s[1]);on=1}else on=0}x.stroke()}});
 for(const c of 'MLKGIFSDV')if(an.has(c))NA[c].forEach((e,i)=>{const s=sicht(e[0]);if(!s)return;const k=c+(i+1),t=nam(k)||k,g=r*(c==='L'||c==='M'?1.25:1.02);x.font=`700 ${g}px "Alegreya Sans",sans-serif`;const w=x.measureText(t).width/2+5,h=g*.68;x.globalAlpha=s[2];x.beginPath();x.rect(s[0]-w,s[1]-h,2*w,2*h);x.fillStyle=k===hier?'#ffe14d':'rgba(255,252,240,.93)';x.fill();x.lineWidth=1.6;x.strokeStyle=ART[c][1];x.stroke();x.fillStyle=ART[c][1];x.fillText(t,s[0],s[1]+1);x.globalAlpha=1;schild.push([k,s[0],s[1],w,h])})}
function liste(){const q=$('nl');q.hidden=!an.size;q.textContent='';if(!an.size||!NA)return;const p=document.createElement('p');p.style.margin='0';p.className='l';p.textContent='Tippe im Globus auf eine Nummer oder schreib hier Namen hinein. Sie erscheinen sofort auf der Karte und bleiben in diesem Browser gespeichert. Fest eingetragen werden sie, wenn du die Liste kopierst und Claude in den Chat schickst.';const k=document.createElement('button');k.textContent='Namensliste kopieren';k.style.marginTop='10px';
 k.onclick=()=>{const z=[];for(const c in ART)NA[c].forEach((e,i)=>{const n=nam(c+(i+1));if(n)z.push(c+(i+1)+' '+n)});const t=z.join('\\n');const zeig_=()=>{let a=q.querySelector('textarea');if(!a){a=document.createElement('textarea');a.setAttribute('aria-label','Namensliste');k.after(a)}a.value=t;a.select()};const cb=navigator.clipboard;if(cb&&cb.writeText)cb.writeText(t).then(()=>{k.textContent='Kopiert';setTimeout(()=>k.textContent='Namensliste kopieren',1600)},zeig_);else zeig_()};
 const l=document.createElement('div');l.className='r';for(const c in ART)if(an.has(c))NA[c].forEach((e,i)=>{const n=c+(i+1),z=document.createElement('label'),b=document.createElement('b'),f=document.createElement('input'),s=document.createElement('small');z.dataset.n=n;b.textContent=n;b.onclick=v=>{v.preventDefault();hier=n;ziel=[Math.atan2(e[0][1],e[0][0]),Math.asin(e[0][2])];mark();dirty=true};f.value=nam(n);f.setAttribute('aria-label','Name für '+n);f.oninput=()=>{EIG[n]=f.value.trim();try{localStorage.setItem(SP,JSON.stringify(EIG))}catch(v){}dirty=true};f.onfocus=()=>{hier=n;mark();dirty=true};s.textContent=e[1];z.append(b,f,s);l.append(z)});q.append(p,k,l);mark()}
function mark(){for(const z of $('nl').querySelectorAll('label'))z.className=z.dataset.n===hier?'w':''}
function waehl(k){hier=k;mark();const z=$('nl').querySelector('label[data-n="'+k+'"]');if(z){const r=z.parentNode;r.scrollTop=z.offsetTop-r.offsetTop-60}dirty=true}
"""),
 ("for(const [p,a] of D.vk||[]){","if(!an.has('V'))for(const [p,a] of D.vk||[]){"),
 ("for(const [t,p] of D.f){","if(!an.has('F'))for(const [t,p] of D.f){"),
 ("for(const [t,p] of D.g){const s=","for(const [t,p] of D.g){if(/meer/i.test(t)?an.has('M'):an.has('G')||an.has('L'))continue;const s="),
 ("for(const e of D.w){const s=sicht(e.p);if(!s)continue;","schilder(r);if(!aus.has('k'))for(const e of D.w){const s=sicht(e.p);if(!s)continue;"),
 ("if(!aus.has(D.n[k][1]))L[D.n[k][1]].push(k)}","if(!aus.has(D.n[k][1])&&!(aus.has(12)&&(D.n[k][1]===1||D.n[k][1]===2)))L[D.n[k][1]].push(k)}"),
 ("const l=+b.dataset.l,an=aus.has(l);an?aus.delete(l):aus.add(l);b.setAttribute('aria-pressed',an);if(!an&&strecke&&D.n[strecke][1]===l)zeig(wahl);dirty=true};","const l=b.dataset.l==='k'?'k':+b.dataset.l,da=aus.has(l);da?aus.delete(l):aus.add(l);b.setAttribute('aria-pressed',da);if(!da&&strecke&&(D.n[strecke][1]===l||l===12&&D.n[strecke][1]<3&&D.n[strecke][1]>0))zeig(wahl);dirty=true};\nfor(const c in ART){const b=document.createElement('button');b.textContent=ART[c][0];b.setAttribute('aria-pressed',false);b.onclick=()=>{const e=!an.has(c);e?an.add(c):an.delete(c);b.setAttribute('aria-pressed',e);huelle(c,e);liste();dirty=true};$('b').append(b)}\nfetch('namen.json').then(r=>r.json()).then(d=>{NA=d;liste();dirty=true});"),
 ("let z=D.w.some(w=>","let z=schild.some(q=>Math.abs(q[1]-px)<q[3]&&Math.abs(q[2]-py)<q[4])||!aus.has('k')&&D.w.some(w=>"),
 ("let best=null,m=Math.max(22,sz/40);for(const w of D.w){","for(const q of [...schild].reverse())if(Math.abs(q[1]-px)<q[3]+3&&Math.abs(q[2]-py)<q[4]+4){waehl(q[0]);zg=null;return}let best=null,m=Math.max(22,sz/40);if(!aus.has('k'))for(const w of D.w){"),
])
