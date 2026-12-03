// Erzeugt klang/vorschau.png (1200 x 630): das Vorschaubild, das soziale Netzwerke beim Teilen der App zeigen.
// Aufruf: node tools/vorschaubild.js   (braucht Playwright mit Chromium und Netz für Google Fonts)
// Nur nötig, wenn sich das Bild ändern soll; klang/vorschau.png liegt im Repository.
const path = require('path');
const { chromium } = require('playwright');

const EL = [['木', '#3f9b4a', '#fff'], ['火', '#d8402f', '#fff'], ['土', '#e9b928', '#16171a'],
            ['金', '#f4f4f2', '#16171a'], ['水', '#2f5fb8', '#fff']];   // Holz, Feuer, Erde, Metall, Wasser
const C = 260, R = 185;
const pos = EL.map((_, i) => { const a = -Math.PI / 2 + i * 2 * Math.PI / 5; return [C + R * Math.cos(a), C + R * Math.sin(a)]; });
let brett = `<circle cx="${C}" cy="${C}" r="${R}" fill="none" stroke="#d9d9dc" stroke-width="3"/>`;
pos.forEach((p, i) => { const q = pos[(i + 2) % 5]; brett += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" stroke="#d9d9dc" stroke-width="3"/>`; });
pos.forEach(([x, y], i) => { const [h, f, t] = EL[i];
  brett += `<circle cx="${x}" cy="${y}" r="50" fill="${f}" stroke="#16171a" stroke-width="2"/>` +
    `<text x="${x}" y="${y}" fill="${t}" font-size="46" text-anchor="middle" dominant-baseline="central" style="font-family:'Noto Serif SC',serif;font-weight:600">${h}</text>`; });

const html = `<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif:wght@400;700&family=Noto+Serif+SC:wght@600&display=block" rel="stylesheet">
<style>html,body{margin:0;width:1200px;height:630px;background:#fff;color:#16171a;font-family:"Noto Serif",serif}
.w{display:flex;align-items:center;height:630px;padding:0 70px 0 50px;gap:40px}
svg{width:540px;height:540px;flex:none}
h1{font-size:72px;line-height:1.02;margin:0 0 18px;font-weight:700}
p{font-size:30px;line-height:1.4;color:#55575d;margin:0 0 30px}
.u{font-size:26px;color:#16171a;border-top:3px solid #e9b928;padding-top:16px;display:inline-block}</style></head>
<body><div class="w"><svg viewBox="-20 -20 560 560">${brett}</svg>
<div><h1>Pentagame-<br>Orakel: Klang</h1>
<p>Fünf Elemente, fünf Töne. Wähle drei Farben, höre ihren Klang und lies den Spruch.</p>
<div class="u">orakel.pentagame.org</div></div></div></body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, '..', 'klang', 'vorschau.png') });
  await b.close();
  console.log('klang/vorschau.png geschrieben');
})();
