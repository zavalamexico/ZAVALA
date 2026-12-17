// Genera las imágenes para compartir (Open Graph) y los íconos del sitio.
// Requiere Node y Playwright:  npm i -D playwright && npx playwright install chromium
// Uso (desde la raíz del sitio):  node _fuente/imagenes_sociales.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const piezas = JSON.parse(fs.readFileSync(path.join(__dirname, 'piezas.json'), 'utf8'));
const imgs = JSON.parse(fs.readFileSync(path.join(__dirname, 'imagenes.json'), 'utf8'));
const svg = (n) => fs.readFileSync(path.join(ROOT, 'assets/img/marca', n + '.svg'), 'utf8');
const url = (rel) => 'file://' + path.join(ROOT, rel);

function lum(hex) {
  const c = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map(v => v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}
const on = (hex) => lum(hex) > 0.22 ? '#1e1e1e' : '#f4f1ec';

const base = `
@font-face{font-family:U;font-weight:900;src:url(${url('assets/fonts/unbounded-latin-900-normal.woff2')})}
@font-face{font-family:S;font-weight:700;src:url(${url('assets/fonts/open-sauce-one-latin-700-normal.woff2')})}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;font-family:S}
svg{display:block}`;

function ogPieza(p) {
  const [c1, c2, c3] = p.paleta;
  const foto = url(imgs[p.slug + '/0'].slice(-1)[0].src);
  const long = p.nombre.length > 16;
  return `<html><style>${base}
  body{background:${c1};color:${on(c1)};display:flex}
  .l{flex:1;padding:64px 56px;display:flex;flex-direction:column}
  .w{width:240px;color:${on(c1)}}
  h1{font:900 ${long ? 58 : 84}px/.92 U;text-transform:uppercase;letter-spacing:-.04em;margin-top:auto}
  .d{display:flex;gap:14px;margin-top:30px}.d i{width:40px;height:40px;border-radius:50%;box-shadow:0 0 0 2px ${on(c1)}33}
  p{font:700 18px/1 S;letter-spacing:.14em;text-transform:uppercase;margin-top:34px;opacity:.85}
  .r{width:470px;height:630px;position:relative;background:${c2}}
  .r img{position:absolute;inset:40px 40px 0 0;width:430px;height:590px;object-fit:cover}
  </style><body><div class="l"><div class="w">${svg('zavala')}</div><h1>${p.nombre}</h1>
  <div class="d"><i style="background:${c1}"></i><i style="background:${c2}"></i><i style="background:${c3}"></i></div>
  <p>Stock limitado · Hecha a mano</p></div><div class="r"><img src="${foto}"></div></body></html>`;
}

function ogHome() {
  const ojos = url(imgs['marca/ojos'].slice(-1)[0].src);
  return `<html><style>${base}
  body{background:#f2f0ec;color:#1e1e1e;padding:40px}
  .e{height:250px;overflow:hidden}.e img{width:100%;height:100%;object-fit:cover;filter:grayscale(1)}
  .row{display:flex;justify-content:space-between;font:700 20px/1 S;text-transform:uppercase;margin:18px 0 36px}
  </style><body><div class="e"><img src="${ojos}"></div>
  <div class="row"><span>Bolsas de autor · Hecho en México</span><span>Style made permanent</span></div>
  ${svg('zavala')}</body></html>`;
}

function icon(size, pad) {
  const ojo = svg('ojo').replace('<svg ', '<svg style="width:100%;height:auto" ');
  return `<html><style>*{margin:0}body{width:${size}px;height:${size}px;background:#f2f0ec;display:flex;align-items:center;justify-content:center;padding:${pad}px;color:#1e1e1e}</style><body>${ojo}</body></html>`;
}

(async () => {
  const b = await chromium.launch();
  fs.mkdirSync(path.join(ROOT, 'assets/og'), { recursive: true });
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const shot = async (html, file) => {
    const tmp = path.join(ROOT, '_fuente', '.tmp.html');
    fs.writeFileSync(tmp, html);
    await p.goto('file://' + tmp);
    await p.waitForLoadState('networkidle');
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(ROOT, file), type: file.endsWith('.jpg') ? 'jpeg' : 'png', quality: file.endsWith('.jpg') ? 82 : undefined });
    fs.unlinkSync(tmp);
  };
  await shot(ogHome(), 'assets/og/zavala.jpg');
  for (const pz of piezas) await shot(ogPieza(pz), `assets/og/${pz.slug}.jpg`);
  for (const [s, pad, f] of [[512, 70, 'assets/icons/icon-512.png'], [192, 26, 'assets/icons/icon-192.png'], [180, 22, 'assets/icons/apple-touch-icon.png'], [32, 2, 'assets/icons/favicon-32.png']]) {
    await p.setViewportSize({ width: s, height: s });
    await shot(icon(s, pad), f);
  }
  await b.close();
  console.log('Imágenes sociales e íconos listos');
})();
