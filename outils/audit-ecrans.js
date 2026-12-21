// Audit complet des écrans et des fenêtres, multi-taille et multi-plateforme.
// Parcourt : entrée (bienvenue, code, pseudo, première fois, tutoriel), accueil et ses fenêtres
// (profil, renommer, code joueur, crédits, installer, déconnexion, règles, succès, boutique, aperçu,
// classements, atouts), puis une partie complète jouée par un robot qui s'arrête sur chaque nouvelle
// fenêtre (bandeaux de phase, visiteurs, réunion, week-end, maladie, nuit, messages, pause, fin, rapport).
// Sur chaque écran : chevauchements, débordements, textes coupés, hors écran, zones sûres (appli iPhone),
// boutons trop petits, défilement horizontal, erreurs JavaScript. Capture de chaque écran.
// Usage : node audit-ecrans.js [configs séparées par des virgules]   (rapport dans travail/audit-ecrans/)
const { chromium } = require('playwright');
const { open } = require('./harness');
const fs = require('fs');
const FC = fs.readFileSync(__dirname + '/fakeclock.js', 'utf8');
const BOT = fs.readFileSync(__dirname + '/bot.js', 'utf8').replace('if (g.golive) return;', 'const K = window.__cleF && window.__cleF(g, A); if (K && !window.__vu[K]) { window.__vu[K] = 1; window.__gel = K; } if (window.__gel) return; if (g.golive) return;');
const { S, toSrc } = require('./strats');
const OUT = (process.env.OUT || __dirname + '/travail/audit-ecrans') + '/';
fs.mkdirSync(OUT, { recursive: true });

// Configurations : [largeur, hauteur, plateforme, orientation, options]
const IOS_INS = { portrait: { top: 47, bottom: 34, left: 0, right: 0 }, paysage: { top: 0, bottom: 21, left: 47, right: 47 } };
const CONFIGS = {
  // téléphones dans le navigateur
  p320: [320, 568, 'web', 'portrait'], p360: [360, 640, 'web', 'portrait'], i13: [390, 664, 'web', 'portrait'],
  px7: [412, 839, 'web', 'portrait'], promax: [430, 739, 'web', 'portrait'],
  l568: [568, 320, 'web', 'paysage'], l640: [640, 360, 'web', 'paysage'], i13L: [750, 342, 'web', 'paysage'], px7L: [863, 360, 'web', 'paysage'],
  // applis installées
  iosSE: [375, 667, 'ios', 'portrait'], ios13: [390, 844, 'ios', 'portrait'], iosMax: [430, 932, 'ios', 'portrait'],
  ios13L: [844, 390, 'ios', 'paysage'], iosMaxL: [932, 430, 'ios', 'paysage'],
  and: [412, 915, 'android', 'portrait'], andL: [915, 412, 'android', 'paysage'], andTab: [800, 1280, 'android', 'portrait'],
  // tablettes
  ipad: [810, 1080, 'web', 'portrait'], ipadL: [1080, 810, 'web', 'paysage'], gtabL: [1138, 712, 'web', 'paysage'],
  // ordinateur
  pc600: [1280, 600, 'web', 'pc'], pc657: [1366, 657, 'web', 'pc'], pc125: [1514, 658, 'web', 'pc'], pc730: [1536, 730, 'web', 'pc'],
  hd960: [1920, 960, 'web', 'pc'], hd: [1920, 1080, 'web', 'pc'], qhd: [2560, 1440, 'web', 'pc'], carre: [1000, 1000, 'web', 'pc'],
  etroit: [800, 900, 'web', 'pc'], zoom150: [1280, 720, 'web', 'pc'],
};
const choix = process.argv[2] ? process.argv[2].split(',') : Object.keys(CONFIGS);

// Données extrêmes (pseudo de 20 W, 10 records, classement plein, pièces au maximum)
const PSEUDO = 'WWWWWWWWWWWWWWWWWWWW';
const HEROS = ['francois', 'gabriel', 'hugues', 'samuel'];
const lignes = [...Array(10)].map((_, i) => ({ pseudo: i % 2 ? 'Le grand chef projet' : PSEUDO, hero: HEROS[i % 4], score: 10000 - i, created_at: '2026-12-2' + (i % 9) + 'T10:00:00Z' }));
const records = [...Array(10)].map((_, i) => ({ score: 10000 - i * 11, pseudo: PSEUDO, joue: '2026-12-11T10:00:00Z', nom: ['François', 'Gabriel', 'Hugues', 'Samuel'][i % 4], medaille: 'platine', delai: 175.9, cout: 30000, qualite: 100, date: '2026-12-11' }));
const succes = { cumul: { pieces: 999999 }, deco: { achats: {}, pose: {} } };
const supabase = (r) => (r.request().url().includes('/classement') ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(lignes) }) : r.fulfill({ status: 200, body: 'null', contentType: 'application/json' }));

// Copie du jeu par plateforme (iPhone : zones sûres de l'encoche et de la barre d'accueil)
const jeu = (pl, ori) => {
  if (pl !== 'ios') return 'game.html';
  const f = `game_ios_${ori}.html`;
  let s = fs.readFileSync(__dirname + '/travail/game.html', 'utf8');
  for (const k of ['top', 'bottom', 'left', 'right']) s = s.replace(new RegExp('env\\(safe-area-inset-' + k + ',\\s*0px\\)', 'g'), IOS_INS[ori][k] + 'px');
  fs.writeFileSync(__dirname + '/travail/' + f, s);
  return f;
};
const appli = (pl) => {
  if (pl === 'web') return '';
  return `;(()=>{const mm=window.matchMedia.bind(window);window.matchMedia=(q)=>/display-mode:\\s*(standalone|fullscreen)/.test(q)?{matches:true,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}:mm(q);${pl === 'ios' ? "Object.defineProperty(Navigator.prototype,'standalone',{get:()=>true});" : ''}})();`;
};

// Détection dans la page (reprend chevauchements.js, plus zones sûres et taille tactile)
const detecter = ([ins, tactile]) => {
  const W = innerWidth, H = innerHeight, out = [];
  const vis = (el) => { const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const visTout = (el) => { for (let x = el; x && x !== document.body; x = x.parentElement) { const cs = getComputedStyle(x); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return false; if (x !== el && /(hidden|clip)/.test(cs.overflowY) && x.getBoundingClientRect().height < 2) return false; } return true; };
  if (document.documentElement.scrollWidth > W + 1) out.push(['défilement-x', 'page ' + document.documentElement.scrollWidth + ' > ' + W]);
  const dlg = [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter((d) => vis(d) && visTout(d));
  const racine = dlg.length ? dlg[dlg.length - 1] : document.body;
  const txt = (el) => (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 30);
  const propre = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
  const atome = (el) => /^(BUTTON|INPUT|CANVAS|SVG|IMG|svg)$/.test(el.tagName) || el.getAttribute('role') === 'img' || propre(el);
  const calque = (el) => { for (let x = el; x; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === 'fixed' || p === 'sticky') return x; } return null; };
  const zone = (el) => { for (let x = el.parentElement; x && x !== document.body; x = x.parentElement) { const cs = getComputedStyle(x); if (/(auto|scroll|hidden)/.test(cs.overflowY + cs.overflowX) && (x.scrollHeight > x.clientHeight + 1 || x.scrollWidth > x.clientWidth + 1)) return x; } return null; };
  const defile = (el) => { for (let x = el.parentElement; x; x = x.parentElement) { const cs = getComputedStyle(x); if (/(auto|scroll)/.test(cs.overflowY + cs.overflowX) && (x.scrollHeight > x.clientHeight + 1 || x.scrollWidth > x.clientWidth + 1)) return true; } return false; };
  const dedans = (r, z) => { if (!z) return true; const q = z.getBoundingClientRect(); return r.bottom > q.top + 1 && r.top < q.bottom - 1 && r.right > q.left + 1 && r.left < q.right - 1; };
  let atomes = [...racine.querySelectorAll('*')].filter((el) => atome(el) && vis(el) && visTout(el) && !el.closest('[aria-hidden=true]:not(svg)') && !el.closest('.jde-scene, [data-audit-ignore], svg[aria-label=Divalife], [aria-label^="Faire balancer"]'));
  const dansBouton = (el) => el.parentElement && el.parentElement.closest('button');
  atomes = atomes.filter((el) => !(el.tagName === 'CANVAS' && el.width >= 300));
  const R = new Map(atomes.map((el) => [el, el.getBoundingClientRect()]));
  const vrais = atomes.filter((el) => { const r = R.get(el); return r.bottom > 0 && r.top < H && dedans(r, zone(el)); });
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
  for (const el of vrais) {
    const r = R.get(el), cs = getComputedStyle(el);
    if ((r.right > W + 1 || r.left < -1) && cs.position !== 'fixed') out.push(['hors-écran', `«${txt(el)}» ${Math.round(r.left)}..${Math.round(r.right)}`]);
    if (propre(el) && cs.textOverflow !== 'ellipsis' && /(hidden|clip)/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1) out.push(['coupé', `«${txt(el)}» ${el.scrollWidth}>${el.clientWidth}`]);
    if (propre(el) && parseFloat(cs.fontSize) < 10) out.push(['texte-minuscule', `«${txt(el)}» ${cs.fontSize}`]);
    for (let x = el.parentElement; x && x !== racine.parentElement && x !== document.body; x = x.parentElement) {
      const xs = getComputedStyle(x);
      const encart = parseFloat(xs.borderLeftWidth) > 0 || parseFloat(xs.borderTopWidth) > 0 || (xs.backgroundColor !== 'rgba(0, 0, 0, 0)' && xs.backgroundColor !== 'transparent');
      if (!encart) continue;
      const q = x.getBoundingClientRect();
      if (q.width >= W - 2 && q.height >= H - 2) break;
      const d = Math.max(q.left - r.left, r.right - q.right, q.top - r.top, r.bottom - q.bottom);
      if (d > 1.5 && !/(auto|scroll)/.test(xs.overflowY + xs.overflowX)) out.push(['déborde', `«${txt(el)}» sort de «${txt(x)}» de ${Math.round(d)} px`]);
      break;
    }
  }
  // boutons : zones sûres, accessibilité (dans l'écran ou atteignables en défilant), taille tactile
  for (const e of racine.querySelectorAll('button,a,input,[role=button]')) {
    if (!vis(e) || !visTout(e) || e.closest('[aria-hidden=true]')) continue;
    const q = e.getBoundingClientRect(), nom = (e.getAttribute('aria-label') || e.textContent || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 26);
    if (!defile(e) && (q.left < ins.left - 1 || q.right > W - ins.right + 1 || q.top < ins.top - 1 || q.bottom > H - ins.bottom + 1)) out.push(['zone-sûre', `«${nom}» [${q.left | 0},${q.top | 0},${q.right | 0},${q.bottom | 0}] / ${W}×${H}`]);
    if (tactile && (q.width < 24 || q.height < 24) && !/^(François|Gabriel|Hugues|Samuel)$/.test(nom)) out.push(['petit-bouton', `«${nom}» ${Math.round(q.width)}×${Math.round(q.height)}`]);
  }
  return [...new Map(out.map((o) => [o.join(' '), o])).values()].slice(0, 40);
};

const NOMS = { visiteur: 'visiteur', reunion: 'réunion gaps', weekend: 'week-end', maladie: 'arrêt maladie', nuit: 'nuit', msg: 'message' };

async function lancer(b, nom) {
  const [w, h, pl, ori] = CONFIGS[nom];
  const ins = pl === 'ios' ? IOS_INS[ori] : { top: 0, bottom: 0, left: 0, right: 0 };
  const tactile = ori !== 'pc';
  const ctxOpt = { deviceScaleFactor: 1, hasTouch: tactile, isMobile: tactile && pl !== 'web' ? true : tactile && w < 900 };
  const rapport = {};
  const url = 'http://bpe.test/' + jeu(pl, ori);
  const ouvrir = async (init) => {
    const r = await open({ browser: b, url, viewport: { width: w, height: h }, ctx: ctxOpt, wait: 300, init: FC + appli(pl) + ';window.__noDraw=false;' + (init || ''), supabase, vierge: !init });
    r.adv = (n = 10) => r.p.evaluate((n) => { for (let i = 0; i < n; i++) window.__adv(250); }, n);
    await r.adv(12);
    return r;
  };
  const releve = async (r, ecran) => {
    await r.adv(6);
    await r.p.waitForTimeout(/^phase/.test(ecran) ? 900 : 350);
    const res = await r.p.evaluate(detecter, [ins, tactile]);
    rapport[ecran] = res;
    await r.p.screenshot({ path: `${OUT}${nom}__${ecran}.png` });
  };
  const essai = async (ecran, f) => { try { await f(); } catch (e) { rapport[ecran + ' (non atteint)'] = [['script', String(e.message).split('\n')[0].slice(0, 160)]]; } };
  const bouton = (r, re) => r.p.getByRole('button', { name: re }).first();
  const clic = async (r, re) => { await bouton(r, re).click({ timeout: 3000 }); await r.adv(4); };
  const echap = async (r, n = 1) => { for (let i = 0; i < n; i++) { await r.p.keyboard.press('Escape'); await r.adv(4); } };

  // 1. Entrée (premier lancement, sans pseudo ni tutoriel vu)
  {
    const r = await ouvrir(null);
    await essai('bienvenue', async () => { await releve(r, 'bienvenue'); });
    await essai('code-autre-appareil', async () => { await clic(r, /J'ai déjà joué/); await releve(r, 'code-autre-appareil'); await clic(r, /Retour/); });
    await essai('pseudo', async () => { await clic(r, /Nouveau joueur/); await releve(r, 'pseudo'); await r.p.fill('input[aria-label=Pseudo]', PSEUDO); await releve(r, 'pseudo-long'); await clic(r, /^Valider$/); await r.adv(8); await releve(r, 'accueil-premier'); });
    await essai('proposition-tuto', async () => { await clic(r, /^Commencer un projet|JOUER/); await r.adv(8); await releve(r, 'proposition-tuto'); });
    await essai('tutoriel', async () => { await clic(r, /Suivre le tutoriel/); for (let i = 1; i <= 8; i++) { await r.adv(8); await releve(r, 'tutoriel-' + i); const s = bouton(r, /Suivant|Compris|OK|Continuer/); if (!(await s.count())) break; await s.click({ timeout: 2000 }); } });
    if (r.errs.length) rapport['entrée : erreurs JS'] = r.errs.map((e) => ['console', e.slice(0, 160)]);
    await r.ctx.close();
  }
  // 2. Accueil et fenêtres (valeurs extrêmes)
  const init = `try{localStorage.setItem("bpe-simulator-pseudo",${JSON.stringify(JSON.stringify(PSEUDO))});localStorage.setItem("bpe-simulator-records-v3",${JSON.stringify(JSON.stringify(records))});localStorage.setItem("bpe-simulator-succes-v1",${JSON.stringify(JSON.stringify(succes))})}catch(e){}`;
  const r = await ouvrir(init);
  await essai('accueil', async () => { await r.adv(30); await releve(r, 'accueil'); await r.p.evaluate(() => { const o = document.querySelector('ol'); o && o.scrollIntoView(); }); await releve(r, 'accueil-bas'); await r.p.evaluate(() => scrollTo(0, 0)); });
  for (const h of ['Gabriel', 'Hugues', 'Samuel']) await essai('héros-' + h, async () => { await r.p.getByRole('button', { name: h, exact: true }).first().click({ timeout: 2000 }); await r.adv(6); await releve(r, 'héros-' + h.toLowerCase()); });
  await essai('atout', async () => { await clic(r, /^Atout :/); await releve(r, 'atout'); await echap(r); });
  for (const h of ['François', 'Samuel']) await essai('classement-' + h, async () => { await clic(r, new RegExp('Classement de ' + h)); await releve(r, 'classement-' + h.toLowerCase()); });
  await essai('profil', async () => { await clic(r, /^Profil/); await releve(r, 'profil'); });
  for (const [re, ec] of [[/Se renommer/, 'renommer'], [/Voir mon code joueur/, 'code-joueur'], [/Crédits/, 'crédits'], [/Installer le jeu/, 'installer'], [/Se déconnecter/, 'déconnexion']])
    await essai(ec, async () => { if (!(await r.p.getByRole('dialog', { name: 'Profil' }).count())) await clic(r, /^Profil/); await clic(r, re); await releve(r, ec); await echap(r); });
  await echap(r, 2);
  await essai('règles', async () => { await clic(r, /Règles du jeu/); await releve(r, 'règles'); await r.p.evaluate(() => { const d = [...document.querySelectorAll('[role=dialog]')].pop(); const s = d && [...d.querySelectorAll('*')].find((x) => x.scrollHeight > x.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(x).overflowY)); s && (s.scrollTop = s.scrollHeight); }); await releve(r, 'règles-bas'); await echap(r); });
  await essai('succès', async () => { await clic(r, /^(Voir les succès|Succès)$/); await releve(r, 'succès'); await echap(r); });
  await essai('boutique', async () => { await clic(r, /^Boutique/); await r.adv(20); await releve(r, 'boutique'); await clic(r, /^Aperçu$/); await releve(r, 'aperçu-bureau'); await echap(r, 2); });
  // 3. Partie complète : le robot s'arrête à chaque nouvel écran
  await essai('partie', async () => {
    await r.p.addScriptTag({ content: BOT });
    await r.p.evaluate(() => {
      window.__vu = {}; window.__gel = null; window.__res = null; window.__end = (f) => (window.__res = f);
      window.__cleF = (g, A) => {
        const ph = document.querySelector('.jde-phase'); if (ph) return 'phase-' + (g.phaseVue + 1);
        const m = A.msg(); if (m && m.ok) return 'message' + (m.choix && m.choix.length > 1 ? '-choix' : '');
        if (g.dilemma) return 'visiteur-' + g.dilemma.kind;
        if (g.busy === 'reunion' && A.reunion()) return 'réunion-gaps';
        if (g.busy === 'weekend' && A.we()) return 'week-end';
        if (g.busy === 'sick' && A.sick()) return 'arrêt-maladie';
        if (g.inNight) return 'nuit';
        return null;
      };
      window.__start('samuel');
    });
    await r.adv(8);
    await releve(r, 'jeu-début');
    await essai('pause', async () => { await r.p.keyboard.press('p'); await r.adv(4); await releve(r, 'pause'); await clic(r, /^Règles$/); await releve(r, 'pause-règles'); await echap(r); if (await r.p.getByRole('dialog', { name: 'Pause' }).count()) await clic(r, /Reprendre/); });
    await r.p.evaluate((src) => window.__bot(eval('(' + src + ')')), toSrc(S.humain));
    const t0 = Date.now(); let fini = false;
    while (Date.now() - t0 < 600000) {
      const st = await r.p.evaluate(() => { for (let i = 0; i < 8 && !window.__gel && !window.__res; i++) window.__adv(250); return { gel: window.__gel, res: !!window.__res }; });
      if (st.gel) {
        await r.p.waitForTimeout(50);
        await releve(r, st.gel);
        if (/^visiteur/.test(st.gel)) await essai(st.gel + '-info', async () => { const i = bouton(r, /Comment ça marche/); if (await i.count()) { await i.click({ timeout: 2000 }); await r.adv(3); await releve(r, st.gel + '-info'); await echap(r); } });
        await r.p.evaluate(() => (window.__gel = null));
      }
      if (st.res) { fini = true; break; }
    }
    if (!fini) throw new Error('partie non terminée en 10 min');
    await r.adv(40); await r.p.waitForTimeout(500); await r.adv(20);
    await releve(r, 'fin');
    // fenêtres successives de fin (succès de la partie, rapport…) puis rapport défilé
    for (let k = 1; k <= 4; k++) {
      const d = await r.p.evaluate(() => { const x = [...document.querySelectorAll('[role=dialog]')].pop(); return x ? x.getAttribute('aria-label') || 'dialogue' : null; });
      if (!d) break;
      const suite = bouton(r, /Continuer|Suivant|Voir le rapport|OK|Super/);
      if (!(await suite.count())) break;
      await suite.click({ timeout: 2000 }); await r.adv(20); await releve(r, 'fin-' + k);
    }
    await r.p.evaluate(() => { const s = document.querySelector('.jde-rapport'); s && s.scrollIntoView({ block: 'end' }); });
    await releve(r, 'rapport-bas');
    await essai('journal', async () => { const j = bouton(r, /Journal|arbitrages/); if (await j.count()) { await j.click({ timeout: 2000 }); await r.adv(6); await releve(r, 'journal-arbitrages'); await echap(r); } });
  });
  if (r.errs.length) rapport['erreurs JS'] = r.errs.map((e) => ['console', e.slice(0, 160)]);
  await r.ctx.close();
  return rapport;
}

(async () => {
  const b = await chromium.launch();
  for (const nom of choix) {
    const t0 = Date.now();
    let rap;
    try { rap = await lancer(b, nom); } catch (e) { rap = { ERREUR: [['script', String(e.message).split('\n')[0]]] }; }
    fs.writeFileSync(`${OUT}${nom}.json`, JSON.stringify(rap, null, 1));
    const n = Object.values(rap).reduce((s, v) => s + v.length, 0);
    console.log(`${nom} : ${Object.keys(rap).length} écrans, ${n} signalement(s), ${Math.round((Date.now() - t0) / 1000)} s`);
  }
  await b.close();
})();
