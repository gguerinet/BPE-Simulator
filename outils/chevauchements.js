// Audit des chevauchements : parcourt les écrans du jeu avec des valeurs extrêmes (pseudo long, gros solde,
// scores à 10 000, coûts élevés…) dans plusieurs tailles d'écran, et signale :
//   chevauche : deux éléments (texte, bouton, icône) qui se recouvrent
//   déborde   : un texte ou un bouton qui sort de son encart (bloc à bordure ou à fond coloré)
//   coupé     : un texte rogné sans « … »
//   hors écran, défilement horizontal de la page
// Usage : node chevauchements.js [tailles] [écrans]   (captures et rapport dans travail/chevauchements/)
const { chromium } = require('playwright');
const { open } = require('./harness');
const fs = require('fs');
const FC = fs.readFileSync(__dirname + '/fakeclock.js', 'utf8');
const OUT = __dirname + '/travail/chevauchements/';
fs.mkdirSync(OUT, { recursive: true });

const TAILLES = { p280: [280, 600], p320: [320, 568], p375: [375, 667], p390: [390, 844], pay667: [667, 375], pay844: [844, 390], tab: [768, 1024], lap: [1280, 800], hd: [1920, 1080] };
const tailles = process.argv[2] ? process.argv[2].split(',') : Object.keys(TAILLES);
const ecrans = process.argv[3] ? process.argv[3].split(',') : null;

// Données extrêmes
const PSEUDOS = ['WWWWWWWWWWWWWWWWWWWW', 'Le grand chef projet'];
const HEROS = ['francois', 'gabriel', 'hugues', 'samuel'];
const lignes = [...Array(10)].map((_, i) => ({ pseudo: PSEUDOS[i % 2], hero: HEROS[i % 4], score: 10000 - i, created_at: '2026-12-2' + (i % 9) + 'T10:00:00Z' }));
const records = [...Array(10)].map((_, i) => ({ score: 10000 - i * 11, pseudo: PSEUDOS[0], joue: '2026-12-11T10:00:00Z', nom: ['François', 'Gabriel', 'Hugues', 'Samuel'][i % 4], medaille: 'platine', delai: 175.9, cout: 30000, qualite: 100, date: '2026-12-11' }));
const succes = { cumul: { pieces: 999999 }, deco: { achats: {}, pose: {} } };
const init = (pseudo) => FC + `;window.__noDraw=false;try{localStorage.setItem("bpe-simulator-pseudo",${JSON.stringify(JSON.stringify(pseudo))});localStorage.setItem("bpe-simulator-records-v3",${JSON.stringify(JSON.stringify(records))});localStorage.setItem("bpe-simulator-succes-v1",${JSON.stringify(JSON.stringify(succes))})}catch(e){}`;
const supabase = (r) => r.request().url().includes('/classement') ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(lignes) }) : r.fulfill({ status: 200, body: 'null', contentType: 'application/json' });

// Détection, dans la page
const detecter = () => {
  const W = innerWidth, H = innerHeight, out = [];
  const vis = (el) => { const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const visTout = (el) => { for (let x = el; x && x !== document.body; x = x.parentElement) { const cs = getComputedStyle(x); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return false; } return true; };
  if (document.documentElement.scrollWidth > W + 1) out.push(['défilement-x', 'page ' + document.documentElement.scrollWidth + ' > ' + W]);
  // Portée : la dernière fenêtre ouverte (dialogue), sinon toute la page
  const dlg = [...document.querySelectorAll('[role=dialog]')].filter((d) => vis(d) && visTout(d));
  const racine = dlg.length ? dlg[dlg.length - 1] : document.body;
  const txt = (el) => (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 30);
  const propre = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
  const atome = (el) => /^(BUTTON|INPUT|CANVAS|SVG|IMG|svg)$/.test(el.tagName) || el.getAttribute('role') === 'img' || propre(el);
  // Calque : ancêtre fixe ou collant le plus proche (les contenus qui défilent sous une bande collante ne comptent pas)
  const calque = (el) => { for (let x = el.parentElement; x; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === 'fixed' || p === 'sticky') return x; } return null; };
  // Défilement : ancêtre qui défile (un élément sorti de sa zone de défilement n'est pas visible)
  const zone = (el) => { for (let x = el.parentElement; x && x !== document.body; x = x.parentElement) { const cs = getComputedStyle(x); if (/(auto|scroll|hidden)/.test(cs.overflowY + cs.overflowX) && (x.scrollHeight > x.clientHeight + 1 || x.scrollWidth > x.clientWidth + 1)) return x; } return null; };
  const dedans = (r, z) => { if (!z) return true; const q = z.getBoundingClientRect(); return r.bottom > q.top + 1 && r.top < q.bottom - 1 && r.right > q.left + 1 && r.left < q.right - 1; };
  let atomes = [...racine.querySelectorAll('*')].filter((el) => atome(el) && vis(el) && visTout(el) && !el.closest('[aria-hidden=true]:not(svg)') && !el.closest('.jde-scene, [data-audit-ignore]'));
  // un atome dans un bouton est vérifié par rapport au bouton, pas aux autres
  const dansBouton = (el) => el.parentElement && el.parentElement.closest('button');
  atomes = atomes.filter((el) => { const c = el.closest('canvas'); return !(el.tagName === 'CANVAS' && el.width >= 300); });
  const R = new Map(atomes.map((el) => [el, el.getBoundingClientRect()]));
  const vrais = atomes.filter((el) => { const r = R.get(el); return r.bottom > 0 && r.top < H && dedans(r, zone(el)); });
  // Chevauchements
  const top = vrais.filter((el) => !dansBouton(el));
  for (let i = 0; i < top.length; i++)
    for (let j = i + 1; j < top.length; j++) {
      const a = top[i], b = top[j];
      if (a.contains(b) || b.contains(a)) continue;
      if (calque(a) !== calque(b)) continue;
      const ra = R.get(a), rb = R.get(b);
      const ix = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), iy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
      if (ix > 2 && iy > 2) out.push(['chevauche', `«${txt(a)}» × «${txt(b)}» (${Math.round(ix)}×${Math.round(iy)})`]);
    }
  // Débordements et textes coupés
  for (const el of vrais) {
    const r = R.get(el), cs = getComputedStyle(el);
    if ((r.right > W + 1 || r.left < -1) && cs.position !== 'fixed') out.push(['hors-écran', `«${txt(el)}» ${Math.round(r.left)}..${Math.round(r.right)}`]);
    if (propre(el) && cs.textOverflow !== 'ellipsis' && /(hidden|clip)/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1) out.push(['coupé', `«${txt(el)}» ${el.scrollWidth}>${el.clientWidth}`]);
    // encart : ancêtre le plus proche avec une bordure ou un fond
    for (let x = el.parentElement; x && x !== racine.parentElement && x !== document.body; x = x.parentElement) {
      const xs = getComputedStyle(x);
      const encart = parseFloat(xs.borderLeftWidth) > 0 || parseFloat(xs.borderTopWidth) > 0 || (xs.backgroundColor !== 'rgba(0, 0, 0, 0)' && xs.backgroundColor !== 'transparent');
      if (!encart) continue;
      const q = x.getBoundingClientRect();
      if (q.width >= W - 2 && q.height >= H - 2) break; // fond de page qui défile : pas un encart
      const d = Math.max(q.left - r.left, r.right - q.right, q.top - r.top, r.bottom - q.bottom);
      if (d > 1.5 && !/(auto|scroll)/.test(xs.overflowY + xs.overflowX)) out.push(['déborde', `«${txt(el)}» sort de «${txt(x)}» de ${Math.round(d)} px`]);
      break;
    }
  }
  return [...new Map(out.map((o) => [o.join(' '), o])).values()].slice(0, 40);
};

(async () => {
  const b = await chromium.launch();
  const rapport = {};
  for (const tz of tailles) {
    const [w, h] = TAILLES[tz];
    for (const pseudo of PSEUDOS) {
      const pk = pseudo[0] === 'W' ? 'W' : 'esp';
      const { p, ctx, errs } = await open({ browser: b, url: 'http://bpe.test/game.html', viewport: { width: w, height: h }, ctx: { deviceScaleFactor: 1, hasTouch: w < 900, isMobile: w < 900 && h > w }, wait: 300, init: init(pseudo), supabase });
      const adv = (n = 10) => p.evaluate((n) => { for (let i = 0; i < n; i++) window.__adv(250); }, n);
      const veut = (nom) => !ecrans || ecrans.includes(nom);
      const releve = async (nom) => {
        await adv(6);
        const k = `${tz} ${pk} ${nom}`;
        const res = await p.evaluate(detecter);
        rapport[k] = res;
        if (res.length || process.env.TOUT) await p.screenshot({ path: `${OUT}${tz}_${pk}_${nom}.png` });
      };
      const clic = async (re) => { const l = p.getByRole('button', { name: re }).first(); await l.click(); await adv(4); };
      const echap = async () => { await p.keyboard.press('Escape'); await adv(4); };
      await adv(10);
      try {
        if (veut('accueil')) { await releve('accueil'); await p.evaluate(() => { const o = document.querySelector('ol'); o && o.scrollIntoView(); }); await releve('accueil-bas'); }
        if (veut('boutique')) { await clic(/^.*Boutique$/); await releve('boutique'); await clic(/^Aperçu$/); await releve('apercu'); await echap(); await echap(); }
        if (veut('succes')) { await clic(/Succès|Voir les succès/); await releve('succes'); await echap(); }
        if (veut('parametres')) { await clic(/Paramètres|Réglages/); await releve('parametres'); await echap(); }
        if (veut('pseudo')) { await clic(/Modifier le pseudo/); await releve('pseudo'); await echap(); }
        if (veut('jeu') || veut('rapport') || veut('pause') || veut('visiteurs')) {
          await p.evaluate(() => window.__start('hugues')); await adv(12);
          // valeurs extrêmes : coût élevé, qualité 100, énergie pleine, fin de projet tardive
          await p.evaluate(() => { const g = window.__api.n.current; g.pu = 99500; g.puMax = 99500; g.nextMilestone = 100; g.phaseVue = 5; g.days = 170; g.dayClick = 20; g.energy = 100; g.quality = 100; g.bwSpent = 30000; g.dirty = true; });
          await adv(8);
          if (veut('jeu')) await releve('jeu');
          if (veut('pause')) { await p.keyboard.press('p'); await releve('pause'); await p.keyboard.press('p'); await adv(4); }
          if (veut('visiteurs'))
            for (const [k, nom] of [['gap', 'besoin'], ['ticket', 'ticket'], ['atelier', 'atelier'], ['direction', 'direction'], ['gonogo', 'gonogo']]) {
              await p.evaluate((k) => window.__api.dn(k === 'gap' ? { type: 'gap', idx: 4, palier: 99 } : { type: k, palier: 99 }), k);
              await adv(30); await releve('visiteur-' + nom);
              await p.evaluate(() => window.__api.ze('B')); await adv(40);
            }
          if (veut('rapport')) {
            await p.evaluate(() => { const g = window.__api.n.current; g.busy = null; g.dilemma = null; g.gonogo = 'go'; g.quality = 100; g.bwSpent = 0; g.pu = 1e5; g.puMax = 1e5; g.nextMilestone = 100; window.__api.ln(); });
            await adv(40); await p.waitForTimeout(4000); await adv(10);
            await releve('rapport');
            await p.evaluate(() => { const s = document.querySelector('.jde-rapport'); s && s.scrollIntoView({ block: 'end' }); }); await releve('rapport-bas');
          }
        }
      } catch (e) { rapport[`${tz} ${pk} ERREUR`] = [['script', String(e.message).split('\n')[0]]]; }
      if (errs.length) rapport[`${tz} ${pk} erreurs`] = errs.map((e) => ['console', e]);
      await ctx.close();
    }
  }
  fs.writeFileSync(OUT + 'rapport.json', JSON.stringify(rapport, null, 1));
  let n = 0;
  for (const [k, v] of Object.entries(rapport)) if (v.length) { n += v.length; console.log('\n# ' + k); for (const [t, d] of v) console.log('  ' + t.padEnd(12) + d); }
  console.log(`\n${n} signalement(s)`);
  await b.close();
})();
