// Captures de toutes les fenêtres de l'accueil (bienvenue, pseudo, code, règles, paramètres, succès, boutique, onglet du classement, compteur de pièces, mentions, tutoriel) sur 12 tailles d'écran
// Usage : node ecrans.js [tailles] [fenêtres]   ex. node ecrans.js p320,land accueil,parametres
const { chromium } = require('playwright');
const { open } = require('./harness');
const fs = require('fs');
const OUT = process.env.OUT || __dirname + '/travail/ecrans';
fs.mkdirSync(OUT, { recursive: true });
const ALL = { p320: [320, 568], p360: [360, 640], p390s: [390, 664], p412: [412, 915], lse: [667, 375], l600: [600, 420], land: [844, 390], l800: [800, 600], l932: [932, 430], tab: [768, 1024], tabL: [1024, 768], lap: [1366, 768], mac: [1440, 900], hd: [1920, 1080], qhd: [2560, 1440] };
const only = (process.argv[2] || Object.keys(ALL).join(',')).split(',');
const steps = (process.argv[3] || '').split(',').filter(Boolean);
const PS = ['Alexia', 'Ele du Sud', 'Bob', 'Zoé la Terrible', 'Maximilien-Alexandre', 'Kiki', 'Léo', 'Nina', 'Tom', 'Paulo', 'Capture', 'Ana'];
const HE = ['francois', 'gabriel', 'hugues', 'samuel'];
const rows = PS.map((p, i) => ({ pseudo: p, hero: HE[i % 4], score: 9800 - i * 317, created_at: '2026-12-0' + (1 + i % 9) + 'T10:00:00Z' }));
const sb = async (r) => {
  const u = new URL(r.request().url());
  if (u.pathname.endsWith('/classement')) {
    let d = rows.slice();
    const h = u.searchParams.get('hero'); if (h) d = d.filter((x) => x.hero === h.replace('eq.', ''));
    const ps = u.searchParams.get('pseudo'); if (ps) d = d.filter((x) => x.pseudo === decodeURIComponent(ps.replace('eq.', '')));
    const gt = u.searchParams.get('score'); if (gt) d = d.filter((x) => x.score > +gt.replace('gt.', ''));
    d = d.slice(0, +(u.searchParams.get('limit') || 50));
    return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(d) });
  }
  return r.fulfill({ status: 200, contentType: 'application/json', body: 'null' });
};
const check = (p) => p.evaluate(() => {
  const out = []; const W = innerWidth, H = innerHeight;
  if (document.documentElement.scrollWidth > W + 1) out.push('scroll-x page ' + document.documentElement.scrollWidth);
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const t = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (own && (cs.overflowX === 'hidden' || cs.textOverflow === 'ellipsis' || cs.overflow === 'hidden') && el.scrollWidth > el.clientWidth + 1) out.push('coupé-x «' + t + '» ' + el.scrollWidth + '>' + el.clientWidth);
    if (own && cs.overflowY === 'hidden' && el.scrollHeight > el.clientHeight + 2 && el.clientHeight > 0) out.push('coupé-y «' + t + '»');
    if (own && (r.right > W + 1 || r.left < -1)) out.push('hors écran x «' + t + '» ' + Math.round(r.left) + '..' + Math.round(r.right));
    if (el.tagName === 'BUTTON' && !/^(François|Gabriel|Hugues|Samuel)$/.test(t) && r.width > 0 && r.width < 24 && r.height < 24) out.push('petit bouton «' + t + '» ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  const dlg = document.querySelector('[role=dialog]');
  if (dlg) { const r = dlg.getBoundingClientRect(); if (r.bottom > H + 1 || r.top < -1) out.push('dialogue dépasse ' + Math.round(r.top) + '..' + Math.round(r.bottom) + ' / ' + H); }
  return [...new Set(out)].slice(0, 15);
});
const STEPS = {
  bienvenue: { vierge: true, go: async (p) => {} },
  pseudo: { vierge: true, go: async (p) => { await p.getByRole('button', { name: 'Nouveau joueur' }).click(); } },
  code: { vierge: true, go: async (p) => { await p.getByRole('button', { name: "J'ai déjà joué" }).click(); } },
  accueil: { go: async (p) => {} },
  regles: { go: async (p) => { await p.getByRole('button', { name: 'Règles du jeu' }).first().click(); } },
  parametres: { go: async (p) => { await p.getByRole('button', { name: 'Paramètres' }).first().click(); } },
  succes: { go: async (p) => { await p.getByRole('button', { name: 'Succès' }).last().click(); } },
  boutique: { go: async (p) => { await p.getByRole('button', { name: 'Boutique' }).last().click(); } },
  tous: { go: async (p) => { await p.getByRole('group', { name: 'Classement' }).locator('button[aria-pressed="false"]').first().click(); } },
  pieces: { go: async (p) => { await p.getByRole('button', { name: /Ouvrir la Boutique/ }).first().click(); } },
  mentions: { go: async (p) => { await p.getByText('Mentions légales').first().click(); } },
  tuto: { vierge: true, pseudo: true, go: async (p) => { await p.getByRole('button', { name: 'Commencer le projet' }).click(); } },
};
(async () => {
  const b = await chromium.launch();
  const rep = {};
  for (const sz of only) {
    const [w, h] = ALL[sz];
    for (const st of steps.length ? steps : Object.keys(STEPS)) {
      const S = STEPS[st];
      const init = S.vierge && !S.pseudo ? '' : 'try{localStorage.setItem("bpe-simulator-pseudo",JSON.stringify("Capture"));localStorage.setItem("bpe-simulator-joueur","11111111-1111-1111-1111-111111111111")}catch(e){}';
      const { p, ctx, errs } = await open({ browser: b, url: 'http://bpe.test/game.html', viewport: { width: w, height: h }, ctx: { deviceScaleFactor: 1, hasTouch: w < 1100 && Math.min(w, h) < 800, isMobile: Math.min(w, h) < 500 }, wait: 1800, vierge: !!S.vierge, supabase: sb, init });
      try { await S.go(p); await p.waitForTimeout(1500); } catch (e) { errs.push('STEP ' + e.message.split('\n')[0]); }
      await p.screenshot({ path: `${OUT}/${sz}_${st}.png` });
      const r = await check(p); if (errs.length) r.push(...errs);
      rep[sz + ' ' + st] = r;
      if (r.length) console.log(sz, st, JSON.stringify(r));
      await ctx.close();
    }
  }
  fs.writeFileSync(OUT + '/report.json', JSON.stringify(rep, null, 1));
  await b.close();
})();
