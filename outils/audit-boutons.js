// Audit des boutons : sur chaque écran, clique chaque bouton visible (page neuve à chaque fois) et vérifie
// qu'il produit un effet (texte, fenêtre, état du jeu, sauvegarde, appel au navigateur), qu'il a un nom
// lisible et qu'aucune erreur JavaScript ne survient.
// Usage : node audit-boutons.js [plateformes]   (pc, tel, ios, android ; rapport dans travail/audit-boutons/)
const { chromium } = require('playwright');
const { open } = require('./harness');
const fs = require('fs');
const FC = fs.readFileSync(__dirname + '/fakeclock.js', 'utf8');
const OUT = __dirname + '/travail/audit-boutons/';
fs.mkdirSync(OUT, { recursive: true });
const PLATS = { pc: [1366, 768, 'web', false], tel: [390, 664, 'web', true], ios: [390, 844, 'ios', true], android: [412, 915, 'android', true] };
const plats = (process.argv[2] || 'pc,tel,ios,android').split(',');

const PSEUDO = 'Testeur';
const records = [{ score: 8800, pseudo: PSEUDO, joue: '2026-12-11T10:00:00Z', nom: 'Samuel', medaille: 'or', delai: 120, cout: 5000, qualite: 80, date: '2026-12-11' }];
const succes = { cumul: { pieces: 5000 }, deco: { achats: {}, pose: {} } };
const lignes = [...Array(6)].map((_, i) => ({ pseudo: 'Joueur ' + i, hero: ['francois', 'gabriel', 'hugues', 'samuel'][i % 4], score: 9500 - i * 100, created_at: '2026-12-20T10:00:00Z' }));
const supabase = (r) => (r.request().url().includes('/classement') ? r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(lignes) }) : r.fulfill({ status: 200, body: 'null', contentType: 'application/json' }));
// Espions : appels au navigateur qui ne changent pas forcément la page
const espions = `;window.__appels=[];(()=>{const n=(k)=>(...a)=>{window.__appels.push(k);return Promise.resolve()};try{navigator.share=n('share');}catch(e){}try{Object.defineProperty(navigator,'clipboard',{value:{writeText:n('clipboard')},configurable:true});}catch(e){}Element.prototype.requestFullscreen=n('fullscreen');document.exitFullscreen=n('exitFullscreen');window.open=(u)=>{window.__appels.push('open '+u);return null};})();`;
const appli = (pl) => (pl === 'web' ? '' : `;(()=>{const mm=window.matchMedia.bind(window);window.matchMedia=(q)=>/display-mode:\\s*(standalone|fullscreen)/.test(q)?{matches:true,media:q,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}:mm(q);${pl === 'ios' ? "Object.defineProperty(Navigator.prototype,'standalone',{get:()=>true});" : ''}})();`);
const init = `try{localStorage.setItem("bpe-simulator-pseudo",${JSON.stringify(JSON.stringify(PSEUDO))});localStorage.setItem("bpe-simulator-records-v3",${JSON.stringify(JSON.stringify(records))});localStorage.setItem("bpe-simulator-succes-v1",${JSON.stringify(JSON.stringify(succes))})}catch(e){}`;

// Écrans de départ : chaque fonction amène une page neuve dans l'état voulu
const clic = async (p, re) => { await p.getByRole('button', { name: re }).first().click({ timeout: 3000 }); await adv(p, 4); };
const adv = (p, n = 10) => p.evaluate((n) => { for (let i = 0; i < n; i++) window.__adv(250); }, n);
const enJeu = async (p) => { await p.evaluate(() => window.__start('samuel')); await adv(p, 12); };
const ECRANS = {
  accueil: async () => {},
  profil: async (p) => clic(p, /^Profil/),
  règles: async (p) => clic(p, /Règles du jeu/),
  succès: async (p) => clic(p, /^(Voir les succès|Succès)$/),
  boutique: async (p) => { await clic(p, /^Boutique/); await adv(p, 20); },
  jeu: enJeu,
  pause: async (p) => { await enJeu(p); await p.keyboard.press('p'); await adv(p, 4); },
  visiteur: async (p) => { await enJeu(p); await p.evaluate(() => { const g = window.__api.n.current; g.energy = 80; window.__api.dn({ type: 'ticket', palier: 40 }); }); for (let i = 0; i < 60 && !(await p.evaluate(() => !!window.__api.n.current.dilemma)); i++) await adv(p, 1); await adv(p, 8); },
  rapport: async (p) => { await enJeu(p); await p.evaluate(() => { const g = window.__api.n.current; g.busy = null; g.dilemma = null; g.gonogo = 'go'; g.pu = 1e5; g.puMax = 1e5; g.nextMilestone = 100; window.__api.ln(); }); await adv(p, 40); await p.waitForTimeout(500); await adv(p, 20); },
  'rapport comex': async (p) => { await ECRANS.rapport(p); await clic(p, /Voir le rapport/); await adv(p, 10); },
};

// État observable de la page
const etat = () => {
  const g = window.__api && window.__api.n && window.__api.n.current;
  const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (!/partie-v/.test(k)) ls[k] = localStorage.getItem(k); }
  const d = [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].map((x) => x.getAttribute('aria-label') || '?');
  return {
    texte: document.body.innerText.replace(/\d+(,\d+)?\s?%|\d[\d\s]*pts|J\+\d+/g, '#').replace(/\s+/g, ' '),
    dlg: d.join('|'), ls: JSON.stringify(ls), appels: (window.__appels || []).join(','),
    jeu: g ? JSON.stringify([g.clicks, g.energy, g.quality, g.paused, g.busy, !!g.dilemma, g.days, g.coffeeCount, g.boostCalls]) : '',
    focus: document.activeElement ? (document.activeElement.getAttribute('aria-label') || document.activeElement.textContent || '').trim().slice(0, 30) : '',
    html: document.body.innerHTML.length,
  };
};
const boutons = () => {
  const vis = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false; } const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const d = [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter(vis).pop();
  return [...(d || document).querySelectorAll('button,a[href],[role=button],summary,input[type=checkbox],input[type=range]')].filter((e) => vis(e) && !e.closest('[aria-hidden=true]')).map((e, i) => ({
    i, nom: (e.getAttribute('aria-label') || e.title || e.innerText || e.value || '').replace(/\s+/g, ' ').trim().slice(0, 40), tag: e.tagName.toLowerCase() + (e.type ? ':' + e.type : ''), off: !!e.disabled || e.getAttribute('aria-disabled') === 'true',
  }));
};

(async () => {
  const b = await chromium.launch();
  const rapport = {};
  for (const pk of plats) {
    const [w, h, pl, tactile] = PLATS[pk];
    const ouvrir = async () => {
      const r = await open({ browser: b, url: 'http://bpe.test/game.html', viewport: { width: w, height: h }, ctx: { hasTouch: tactile, isMobile: tactile }, wait: 300, init: FC + appli(pl) + espions + init, supabase });
      await adv(r.p, 12);
      return r;
    };
    for (const [ec, aller] of Object.entries(ECRANS)) {
      let liste;
      { const r = await ouvrir(); try { await aller(r.p); liste = await r.p.evaluate(boutons); } catch (e) { rapport[`${pk} ${ec}`] = [{ pb: 'écran non atteint : ' + String(e.message).split('\n')[0] }]; } await r.ctx.close(); }
      if (!liste) continue;
      const res = [];
      for (const bt of liste) {
        if (!bt.nom) res.push({ bouton: `#${bt.i} ${bt.tag}`, pb: 'sans nom lisible' });
        if (bt.off) { res.push({ bouton: bt.nom, ok: 'grisé' }); continue; }
        const r = await ouvrir();
        try {
          await aller(r.p);
          const av = await r.p.evaluate(etat);
          const el = r.p.locator('button,a[href],[role=button],summary,input[type=checkbox],input[type=range]');
          // retrouver le même bouton dans la page neuve
          const idx = await r.p.evaluate(([n, i]) => {
            const vis = (e) => { for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false; } const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
            const d = [...document.querySelectorAll('[role=dialog],[role=alertdialog]')].filter(vis).pop();
            const l = [...(d || document).querySelectorAll('button,a[href],[role=button],summary,input[type=checkbox],input[type=range]')].filter((e) => vis(e) && !e.closest('[aria-hidden=true]'));
            const t = l[i]; const tous = [...document.querySelectorAll('button,a[href],[role=button],summary,input[type=checkbox],input[type=range]')];
            return t ? tous.indexOf(t) : -1;
          }, [bt.nom, bt.i]);
          if (idx < 0) throw new Error('bouton introuvable');
          const cible = el.nth(idx);
          if (bt.tag.startsWith('input:range')) await cible.evaluate((e) => { const v = (+e.min + +e.max) / 3; Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(e, String(v)); e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); });
          else if (bt.tag.startsWith('a')) await cible.evaluate((a) => a.addEventListener('click', (e) => e.preventDefault(), { once: true })).then(() => cible.click({ timeout: 3000 }));
          else await cible.click({ timeout: 3000 });
          await adv(r.p, 8);
          await r.p.waitForTimeout(150);
          const ap = await r.p.evaluate(etat);
          const ch = ['dlg', 'texte', 'ls', 'appels', 'jeu', 'html'].filter((k) => av[k] !== ap[k]);
          if (bt.tag.startsWith('a')) ch.push('lien');
          res.push(ch.length ? { bouton: bt.nom, ok: ch.join('+') + (ap.dlg !== av.dlg ? ` (${av.dlg || '-'} → ${ap.dlg || '-'})` : '') + (ap.appels !== av.appels ? ` [${ap.appels}]` : '') } : { bouton: bt.nom, pb: 'aucun effet visible' });
        } catch (e) { res.push({ bouton: bt.nom, pb: 'clic impossible : ' + String(e.message).split('\n')[0].slice(0, 100) }); }
        if (r.errs.length) res.push({ bouton: bt.nom, pb: 'erreur JS : ' + r.errs[0].slice(0, 140) });
        await r.ctx.close();
      }
      rapport[`${pk} ${ec}`] = res;
      const pbs = res.filter((x) => x.pb);
      console.log(`${pk} ${ec} : ${liste.length} boutons, ${pbs.length} problème(s)` + (pbs.length ? '\n   ' + pbs.map((x) => `${x.bouton} → ${x.pb}`).join('\n   ') : ''));
    }
  }
  fs.writeFileSync(OUT + 'rapport.json', JSON.stringify(rapport, null, 1));
  await b.close();
})();
