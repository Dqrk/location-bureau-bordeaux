// Tests navigateur du site construit (Playwright + axe-core), rejouables en local et en CI.
// Prérequis : python3 build.py, puis python3 tests/serveur.py 8772 en arrière-plan.
// Lancer : node tests/navigateur.js [http://127.0.0.1:8772]
// Chaque contrôle reprend un constat de l'audit 360 (identifiant entre crochets).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.argv[2] || 'http://127.0.0.1:8772';
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const sitemap = fs.readFileSync(path.join(__dirname, '..', 'dist', 'prod', 'sitemap.xml'), 'utf8');
const PAGES = [...sitemap.matchAll(/<loc>https?:\/\/[^/]+(\/[^<]*)<\/loc>/g)].map(m => m[1]).concat(['/merci/', '/404.html']);
const echecs = [];
const ok = (cond, msg) => { if (!cond) echecs.push(msg); };

async function formulaire(b) {
  // [FONC-50] /merci/ seulement sur réponse 2xx ; sinon message et saisie conservée
  const cas = {
    succes: r => r.fulfill({ status: 201, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{"success":true}' }),
    limite: r => r.fulfill({ status: 429, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{}' }),
    serveur: r => r.fulfill({ status: 500, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{}' }),
    coupure: r => r.abort('connectionrefused'),
  };
  for (const [nom, rep] of Object.entries(cas)) {
    const c = await b.newContext(); const p = await c.newPage();
    await p.route('**/f/**', r => r.request().method() === 'POST' ? rep(r) : r.continue());
    await p.goto(BASE + '/contact/?besoin=visite');
    await p.fill('#nom', 'Test Audit'); await p.fill('#email', 'test@exemple.fr');
    if (await p.$('#consentement')) await p.check('#consentement');
    await p.click('form [type=submit]');
    await p.waitForTimeout(1200);
    const url = new URL(p.url()).pathname;
    if (nom === 'succes') ok(url === '/merci/', `[FONC-50] envoi réussi : on reste sur ${url}`);
    else {
      ok(url === '/contact/', `[FONC-50] ${nom} : redirection vers ${url}`);
      ok((await p.inputValue('#nom')) === 'Test Audit', `[FONC-50] ${nom} : saisie perdue`);
      ok(((await p.textContent('.envoi-etat').catch(() => '')) || '').includes('pas pu partir'), `[FONC-50] ${nom} : pas de message d'échec`);
    }
    await c.close();
  }
}

async function formulaireChamps(b) {
  const c = await b.newContext(); const p = await c.newPage(); let envois = 0;
  await p.route('**/f/**', r => { envois++; r.fulfill({ status: 201, headers: { 'access-control-allow-origin': '*' }, body: '{}' }); });
  // [UX-01] champs propres au besoin : la date de salle n'apparaît et n'est requise que pour une salle
  await p.goto(BASE + '/contact/?besoin=salle');
  ok(await p.isVisible('#date_salle'), '[UX-01] date de salle absente pour ?besoin=salle');
  ok(!(await p.isVisible('#jours_flex')), '[UX-01] champ flex visible pour une salle');
  // [A11Y-10] récapitulatif des erreurs, focalisé, avec liens vers les champs
  await p.click('form [type=submit]'); await p.waitForTimeout(200);
  const recap = await p.evaluate(() => { const r = document.querySelector('.recap-erreurs'); return r && !r.hidden && document.activeElement === r ? r.querySelectorAll('a').length : 0; });
  ok(recap >= 3, `[A11Y-10] récapitulatif des erreurs : ${recap} lien(s)`);
  // [FONC-05] téléphone contrôlé
  await p.fill('#telephone', 'abc'); await p.click('form [type=submit]'); await p.waitForTimeout(100);
  ok((await p.getAttribute('#telephone', 'aria-invalid')) === 'true', '[FONC-05] téléphone « abc » accepté');
  // [FONC-03] robot qui remplit le piège : faux succès, rien n'est envoyé
  await p.goto(BASE + '/contact/?besoin=visite');
  await p.fill('#nom', 'Robot'); await p.fill('#email', 'robot@exemple.fr');
  await p.evaluate(() => { document.getElementById('website').value = 'http://spam'; });
  await p.click('form [type=submit]'); await p.waitForTimeout(800);
  ok(envois === 0 && new URL(p.url()).pathname === '/merci/', `[FONC-03] piège : ${envois} envoi(s), page ${new URL(p.url()).pathname}`);
  await c.close();
}

async function pages(b) {
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const c = await b.newContext({ viewport: { width: w, height: h } });
    for (const chemin of PAGES) {
      const p = await c.newPage(); const erreurs = [];
      p.on('console', m => { if (m.type() === 'error') erreurs.push(m.text()); });
      p.on('pageerror', e => erreurs.push(e.message));
      await p.goto(BASE + chemin, { waitUntil: 'load' });
      // [SECU-03] la CSP ne bloque rien du site
      ok(!erreurs.length, `${chemin} @${w} : erreurs console ${erreurs.join(' | ').slice(0, 200)}`);
      // [A11Y] axe-core, WCAG 2.2 AA : aucune violation grave ou critique
      await p.evaluate(AXE);  // evaluate n'est pas soumis à la CSP de la page
      const v = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })).violations
        .filter(x => ['serious', 'critical'].includes(x.impact)).map(x => x.id + ' (' + x.nodes.length + ')'));
      ok(!v.length, `${chemin} @${w} : axe ${v.join(', ')}`);
      // [A11Y-51] aucun débordement horizontal, y compris police à 150 %
      const deb = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      ok(deb <= 0, `${chemin} @${w} : débordement horizontal de ${deb} px`);
      await p.close();
    }
    await c.close();
  }
  for (const w of [320, 1024]) {
    const c = await b.newContext({ viewport: { width: w, height: 800 } }); const p = await c.newPage();
    for (const chemin of ['/', '/tarifs/', '/contact/', '/location-bureaux-bordeaux/']) {
      await p.goto(BASE + chemin); await p.evaluate(() => { document.documentElement.style.fontSize = '150%'; }); await p.waitForTimeout(100);
      const deb = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      ok(deb <= 0, `[A11Y-51] ${chemin} @${w} police 150 % : débordement de ${deb} px`);
    }
    await c.close();
  }
}

async function carrousel(b) {
  // [PERF-50] les diapositives 2 et suivantes ne se chargent qu'à l'approche du carrousel
  const c = await b.newContext({ viewport: { width: 390, height: 844 } }); const p = await c.newPage();
  const demandees = new Set(); p.on('request', r => { if (r.url().includes('/img/photos/')) demandees.add(r.url()); });
  await p.goto(BASE + '/', { waitUntil: 'networkidle' });
  const differees = await p.evaluate(() => document.querySelectorAll('.slide img[data-src]').length);
  ok(differees > 0, '[PERF-50] aucune diapositive différée au chargement');
  await p.evaluate(() => document.querySelector('.slider').scrollIntoView()); await p.waitForTimeout(800);
  ok(await p.evaluate(() => !document.querySelector('.slide img[data-src]')), '[PERF-50] diapositives non chargées après défilement');
  await c.close();
}

async function focus(b) {
  // [A11Y-50] en Maj+Tab, l'élément qui reçoit le focus ne passe pas sous l'en-tête fixe
  for (const w of [1440, 390]) {
    const c = await b.newContext({ viewport: { width: w, height: 900 }, reducedMotion: 'reduce' }); const p = await c.newPage();
    await p.goto(BASE + '/'); await p.evaluate(() => scrollTo(0, document.body.scrollHeight));
    let masques = 0;
    for (let i = 0; i < 40; i++) {
      await p.keyboard.press('Shift+Tab'); await p.waitForTimeout(60);
      masques += await p.evaluate(() => { const e = document.activeElement, h = document.querySelector('.entete').getBoundingClientRect().bottom, r = e.getBoundingClientRect(); return e !== document.body && r.bottom > 0 && r.top < h - 1 && !e.closest('.entete') && !e.closest('.nav') ? 1 : 0; });
    }
    ok(masques === 0, `[A11Y-50] @${w} : ${masques} éléments masqués par l'en-tête en Maj+Tab`);
    await c.close();
  }
}

async function sansJs(b) {
  const c = await b.newContext({ javaScriptEnabled: false }); const p = await c.newPage();
  await p.goto(BASE + '/contact/');
  ok(await p.$('form[action*="/f/"][method="post"]'), '[sans JS] formulaire sans envoi natif');
  await p.goto(BASE + '/');
  ok((await p.$$eval('.slide', s => s.filter(x => x.getBoundingClientRect().height > 0).length)) > 0, '[sans JS] carrousel vide');
  await c.close();
}

(async () => {
  const b = await chromium.launch();
  try { for (const t of [formulaire, formulaireChamps, pages, carrousel, focus, sansJs]) await t(b); }
  finally { await b.close(); }
  if (echecs.length) { console.log(echecs.map(e => '✗ ' + e).join('\n')); console.log(`${echecs.length} échec(s)`); process.exit(1); }
  console.log(`Tests navigateur : OK (${PAGES.length} pages × 2 largeurs)`);
})();
