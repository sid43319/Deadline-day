import '@fontsource/barlow/400.css';
import '@fontsource/barlow/600.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/800.css';
import './style.css';
import {
  clubName, clubs, currency, deals, fee, first, FREE, last, letter, load, money, PAID, photos, profit, season, setCurrency, slug, standings, today,
  type Currency, type Deal,
} from './data';
import { drawMap } from './map';
import { avatar, card, crest, esc, glow, ink, openDeal, row, type Side } from './ui';

await load();
const table = standings();
const page = document.getElementById('page')!;
let year = 2017, kind = PAID, allTab = 'best', side: Side = 'from', lastSeason: Deal[] = [];

const byFee = (a: Deal, b: Deal) => b.raw - a.raw;
const byGrade = (a: Deal, b: Deal) => b.grade!.pct - a.grade!.pct;
const seg = (id: string, on: string | number, items: [string | number, string][]) => `<div class="seg" id="${id}" role="group">${items.map(([v, t]) =>
  `<button type="button" data-v="${v}" aria-pressed="${v === on}">${t}</button>`).join('')}</div>`;

/** One large card, four medium ones. */
const bento = (l: Deal[], s: Side, note?: (d: Deal) => string, stat?: (d: Deal) => string) =>
  `<div class="bento">${l.slice(0, 5).map((d, i) => card(d, i + 1, s, i ? '' : 'big', stat?.(d), note?.(d))).join('')}</div>`;

function seasonPage() {
  side = 'from';
  const list = deals.filter(d => d.year === year && d.kind === kind);
  list.sort(kind === FREE ? (a, b) => b.value - a.value || profit(b) - profit(a) : byFee);
  lastSeason = list;
  const totals = Array.from({ length: last - first + 1 }, (_, i) =>
    deals.reduce((s, d) => s + (d.year === first + i && d.kind === PAID && d.to >= 0 ? fee(d) : 0), 0));
  const top = Math.max(...totals), bought = list.filter(d => d.to >= 0);
  const ungraded = year < 2010 ? 'No grades this far back: they need minutes, goals and trophies, and our match data only starts in 2012.'
    : year < 2012 ? 'Some signings have no grade, because our match data only starts in 2012.'
    : year === last ? 'No grades yet: it’s too early to judge these signings.' : '';
  page.innerHTML = `
    <div class="seasonbar">
      <button type="button" class="step" data-year="${year - 1}" ${year === first ? 'disabled' : ''} aria-label="Previous season">‹</button>
      <h1>${season(year)}</h1>
      <button type="button" class="step" data-year="${year + 1}" ${year === last ? 'disabled' : ''} aria-label="Next season">›</button>
      <div class="years" role="group" aria-label="Choose a season, bar height shows total spending">${totals.map((v, i) => `<button type="button" data-year="${first + i}" aria-pressed="${first + i === year}"
        title="${season(first + i)}: ${money(v)} spent" aria-label="${season(first + i)}, ${money(v)} spent"><i style="height:${Math.round((v / top) * (innerWidth < 760 ? 34 : 46))}px"></i><span>’${String((first + i) % 100).padStart(2, '0')}</span></button>`).join('')}</div>
      ${seg('kind', kind, [[PAID, 'Paid'], [FREE, 'Free']])}
    </div>
    <h2>${kind === FREE ? 'Biggest names to move for free' : 'Biggest signings'}</h2>
    ${ungraded ? `<p class="lead">${ungraded}</p>` : ''}
    ${bento(list, 'from')}
    <div class="split">
      <section><h2>${kind === FREE ? 'Where they went' : 'Where the money went'}</h2>
        <p class="lead">${kind === FREE ? `${bought.length} free transfers` : `${money(totals[year - first])} spent on ${bought.length} players`} across the seven leagues. The map shows the ${innerWidth < 700 ? 'three' : 'six'} biggest moves.</p>
        <div id="map"></div></section>
      <section><h2>The next 20</h2><ol class="rows">${list.slice(5, 25).map((d, i) => row(d, i + 6)).join('')}</ol></section>
    </div>
    ${kind === PAID ? spenders(list) : ''}`;
  drawMap(document.getElementById('map')!, list);
}

/** The ten clubs that spent most this season, with what they got back from sales. */
function spenders(list: Deal[]) {
  const sum = new Map<number, [number, number]>();
  for (const d of list) for (const [c, i] of [[d.to, 0], [d.from, 1]]) if (c >= 0) {
    const s = sum.get(c) ?? [0, 0]; s[i] += fee(d); sum.set(c, s);
  }
  const rows = [...sum].sort((a, b) => b[1][0] - a[1][0]).slice(0, 10), top = Math.max(...rows.flatMap(r => r[1]));
  return `<section class="spenders"><h2>Biggest spenders</h2>${KEY}
    <ol>${rows.map(([c, [out, back]]) => { const n = clubs[c].name; return `<li><a href="#/club/${slug(n)}">${crest(n, 44)}<b>${esc(n)}</b>
      <span class="bars"><span><i class="spent" style="width:${(out / top) * 78}%"></i>${money(out)}</span><span><i class="got" style="width:${(back / top) * 78}%"></i>${money(back)}</span></span></a></li>`; }).join('')}</ol></section>`;
}
const KEY = '<p class="key"><span><i class="spent"></i>Spent</span><span><i class="got"></i>Received</span></p>';

/** Money in (up) and out (down) for every season. */
function clubMoney(ins: Deal[], outs: Deal[]) {
  const add = (l: Deal[], y: number) => l.reduce((s, d) => s + (d.year === y && d.kind === PAID ? fee(d) : 0), 0);
  const all = Array.from({ length: last - first + 1 }, (_, i) => ({ y: first + i, out: add(ins, first + i), back: add(outs, first + i) }));
  const up = Math.max(...all.map(a => a.back), 1), down = Math.max(...all.map(a => a.out), 1), px = 190 / (up + down);
  const peak = (k: 'out' | 'back') => all.reduce((a, b) => (b[k] > a[k] ? b : a)).y, hi = peak('back'), lo = peak('out');
  return `<section class="money"><h2>Money in and out</h2>${KEY}<div class="flow" style="--up:${up * px + 22}px;--down:${down * px + 24}px">${all.map(a => `<div tabindex="0" aria-label="${season(a.y)}: received ${money(a.back)}, spent ${money(a.out)}">
      <span class="in">${a.y === hi && a.back ? money(a.back) : ''}<i class="got" style="height:${a.back * px}px"></i></span><span class="out"><i class="spent" style="height:${a.out * px}px"></i>${a.y === lo && a.out ? money(a.out) : ''}</span>
      <small>’${String(a.y % 100).padStart(2, '0')}</small><em><b>${season(a.y)}</b>Received ${money(a.back)}<br>Spent ${money(a.out)}</em></div>`).join('')}</div></section>`;
}

/** Share of a club's signings at each grade. */
function gradeBar(l: Deal[], labels = false) {
  const n = [...'ABCDF'].map(g => [g, l.filter(d => d.grade!.letter[0] === g).length] as const).filter(([, c]) => c);
  return `<span class="mix ${labels ? 'tall' : ''}" role="img" aria-label="${n.map(([g, c]) => `${c} graded ${g}`).join(', ')}">${n.map(([g, c]) => `<i class="g${g}" style="flex:${c}">${labels && c / l.length > 0.05 ? `${g} <b>${c}</b>` : ''}</i>`).join('')}</span>`;
}

/** Football and winning at their grade weights (55 and 20), leaving money out. */
const impact = (d: Deal) => 0.55 * d.grade!.football + 0.2 * d.grade!.winning;

const ALL: Record<string, { name: string; lead: string; side: Side; pick: () => Deal[]; stat?: (d: Deal) => string; note?: (d: Deal) => string }> = {
  best: { name: 'Best value', lead: 'Who beat expectations most for the price? The highest grades since 2010 among players who cost a fee.', side: 'to', pick: () => deals.filter(d => d.grade && d.kind === PAID).sort(byGrade) },
  impact: { name: 'Biggest impact', lead: 'Who did the most on the pitch, whatever he cost? Ranked on football and trophies since 2010, compared with what similar clubs usually get. The fee doesn’t count here, but it does count in the grade.', side: 'to', pick: () => deals.filter(d => d.grade).sort((a, b) => impact(b) - impact(a)) },
  free: { name: 'Best free transfers', lead: 'The highest grades for players who cost nothing.', side: 'to', pick: () => deals.filter(d => d.grade && d.kind === FREE).sort(byGrade) },
  worst: { name: 'Worst signings', lead: 'The lowest grades among deals that would cost €20m or more today.', side: 'to', pick: () => deals.filter(d => d.grade && d.adj >= 20).sort((a, b) => byGrade(b, a)) },
  flips: { name: 'Biggest profits', lead: 'Players bought, then sold on for far more.', side: 'to', pick: () => deals.filter(d => d.to >= 0 && profit(d) > 0).sort((a, b) => profit(b) - profit(a)), stat: d => `+${money(profit(d))}`, note: d => (d.kind === FREE ? 'signed free' : `bought for ${money(fee(d))}`) },
  fees: { name: 'Record fees', lead: 'The most expensive transfers since 2000, at the price paid.', side: 'from', pick: () => deals.filter(d => d.kind === PAID).sort((a, b) => fee(b) - fee(a)) },
};

function allTimePage() {
  const t = ALL[allTab], list = t.pick().slice(0, 50); side = t.side;
  const note = t.note ?? (d => season(d.year));
  page.innerHTML = `<nav class="tabs">${Object.entries(ALL).map(([k, v]) => `<a href="#/all-time/${k}" ${k === allTab ? 'aria-current="page"' : ''}>${v.name}</a>`).join('')}</nav>
    <h1>${t.name}</h1><p class="lead">${t.lead}</p>
    ${bento(list, t.side, note, t.stat)}
    <div class="grid">${list.slice(5, 13).map((d, i) => card(d, i + 6, t.side, 'small', t.stat?.(d), note(d))).join('')}</div>
    <ol class="rows wide">${list.slice(13).map((d, i) => row(d, i + 14, t.stat?.(d), note(d))).join('')}</ol>`;
}

const LEAGUES: Record<string, string> = { England: 'Premier League', Spain: 'La Liga', Italy: 'Serie A', Germany: 'Bundesliga', France: 'Ligue 1', Netherlands: 'Eredivisie', Portugal: 'Liga Portugal' };
const seasons = (n: number) => `${n} season${n === 1 ? '' : 's'}`;

const nth = (n: number) => `${n}${n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th'}`;
/** Each ranked club's place across all seven leagues and within its own. */
const places = new Map<number, { overall: number; home: number; of: number }>();
for (const country of Object.keys(LEAGUES)) {
  const own = table.filter(s => clubs[s.club].country === country);
  own.forEach((s, i) => places.set(s.club, { overall: table.indexOf(s) + 1, home: i + 1, of: own.length }));
}

/** One tick per season since 2000, lit when the club was in the top flight. */
const spells = (top: number[]) => `<span class="spells" role="img" aria-label="In the league: ${top.map(season).join(', ')}">${Array.from({ length: last - first + 1 }, (_, i) =>
  `<i ${top.includes(first + i) ? 'class="up"' : ''}></i>`).join('')}</span>`;

function clubsPage(id: string) {
  const country = Object.keys(LEAGUES).find(c => slug(LEAGUES[c]) === id), rank = new Map(table.map((s, i) => [s.club, { ...s, rank: i + 1 }]));
  const byClub = new Map<number, Deal[]>();
  for (const d of deals) if (d.grade) (byClub.get(d.to) ?? byClub.set(d.to, []).get(d.to)!).push(d);
  const tabs = `<nav class="tabs" aria-label="Leagues"><a href="#/clubs" ${country ? '' : 'aria-current="page"'}>Ranking</a>${Object.values(LEAGUES).map(l =>
    `<a href="#/clubs/${slug(l)}" ${country && LEAGUES[country] === l ? 'aria-current="page"' : ''}>${l}</a>`).join('')}</nav>`;
  const tile = (i: number, n: string | number, sub: string, foot: string) => {
    const c = clubs[i], r = rank.get(i);
    return `<li><a href="#/club/${slug(c.name)}"><span class="n">${n}</span>${crest(c.name, 48)}<span class="who"><b>${esc(c.name)}</b><span>${sub}</span></span>
      <span class="avg">${r ? `<b>${letter(r.avg)}</b><span>${r.avg.toFixed(2)}</span>` : ''}</span>${foot}</a></li>`;
  };
  if (!country) {
    page.innerHTML = `${tabs}<h1>Who does the best business?</h1>
      <p class="lead">Average grade across every signing since 2010, judged against what clubs of that size in that league usually get. Clubs need 30 graded signings. The bars show how each club’s grades split, from A to F. Averages are close, so a few places either way mean little.</p>
      <ol class="clubs">${table.map((s, n) => tile(s.club, n + 1, `${nth(places.get(s.club)!.home)} in ${LEAGUES[clubs[s.club].country]}`, gradeBar(byClub.get(s.club)!))).join('')}</ol>`;
    return;
  }
  const all = clubs.map((c, i) => ({ c, i })).filter(({ c }) => c.country === country)
    .sort((a, b) => (rank.get(a.i)?.rank ?? 999) - (rank.get(b.i)?.rank ?? 999) || b.c.top.length - a.c.top.length);
  const now = all.filter(({ c }) => c.top.includes(last)), gone = all.filter(({ c }) => !c.top.includes(last)).sort((a, b) => b.c.top.at(-1)! - a.c.top.at(-1)! || b.c.top.length - a.c.top.length);
  const list = (l: typeof all, sub: (c: (typeof clubs)[number]) => string) => `<ol class="clubs">${l.map(({ c, i }, n) => tile(i, places.get(i)?.home ?? '–', `${places.has(i) ? `${nth(places.get(i)!.overall)} overall` : 'Unranked'} · ${sub(c)}`, spells(c.top))).join('')}</ol>`;
  page.innerHTML = `${tabs}<h1>${LEAGUES[country]}</h1>
    <p class="lead">All ${all.length} clubs that have played in it since ${season(first)}, including the ones that went down. Lit ticks are seasons in the league. Clubs are ranked by average grade, and need 30 graded signings.</p>
    <h2>In the league in ${season(last)}</h2>${list(now, c => (c.top.length === last - first + 1 ? 'every season since 2000' : seasons(c.top.length)))}
    <h2 class="later">Not in it right now</h2>${list(gone, c => `${seasons(c.top.length)}, last in ${season(c.top.at(-1)!)}`)}`;
}

function clubPage(id: string) {
  const i = clubs.findIndex(c => slug(c.name) === id);
  if (i < 0) { location.hash = '#/clubs'; return; }
  const c = clubs[i], rank = table.findIndex(s => s.club === i), color = glow(c.name); side = 'to';
  const ins = deals.filter(d => d.to === i), outs = deals.filter(d => d.from === i), total = (l: Deal[]) => l.filter(d => d.kind === PAID).reduce((s, d) => s + fee(d), 0);
  const graded = ins.filter(d => d.grade).sort(byGrade), spent = total(ins), got = total(outs);
  const block = (title: string, l: Deal[]) => (l.length ? `<section><h2>${title}</h2><ol class="rows">${l.slice(0, 10).map((d, n) => row(d, n + 1, undefined, season(d.year))).join('')}</ol></section>` : '');
  page.innerHTML = `<header class="clubhead" style="--c:${color};--ink:${ink(color)}">${crest(c.name, 132)}<div><p><a href="#/clubs/${slug(LEAGUES[c.country])}">${LEAGUES[c.country]}</a>, ${c.top.length === last - first + 1 ? 'every season since 2000' : `${seasons(c.top.length)} since 2000`}${c.top.includes(last) ? '' : `, last in ${season(c.top.at(-1)!)}`}</p><h1>${esc(c.name)}</h1>
      <p>${rank >= 0 ? `Ranked ${nth(rank + 1)} of ${table.length} overall and ${nth(places.get(i)!.home)} of ${places.get(i)!.of} in ${['England', 'Germany', 'Netherlands'].includes(c.country) ? 'the ' : ''}${LEAGUES[c.country]}, average grade ${letter(table[rank].avg)}` : 'Fewer than 30 graded signings, so no ranking'}</p></div>
      <dl><div><dt>Spent</dt><dd>${money(spent)}</dd></div><div><dt>Received</dt><dd>${money(got)}</dd></div><div><dt>Balance</dt><dd>${money(got - spent)}</dd></div></dl></header>
    ${graded.length ? `<h2>Best signings</h2>${bento(graded, 'to', d => season(d.year))}` : ''}
    <div class="two">${clubMoney(ins, outs)}${graded.length ? `<section><h2>How ${graded.length} signings graded</h2>${gradeBar(graded, true)}</section>` : ''}</div>
    <div class="columns">${block('Biggest buys', [...ins].filter(d => d.kind === PAID).sort(byFee))}${block('Biggest sales', [...outs].filter(d => d.kind === PAID).sort(byFee))}${block('Worst signings', graded.filter(d => d.grade!.pct < 40).reverse())}</div>
    <p class="lead">Totals since ${season(first)}. Years outside the top division are incomplete.</p>`;
}

function thenNowPage() {
  const list = deals.filter(d => d.kind === PAID).sort((a, b) => b.adj - a.adj).slice(0, 50), top = today(list[0]); side = 'from';
  page.innerHTML = `<h1>What would they cost today?</h1>
    <p class="lead">Transfer prices have climbed since 2000. This scales old fees to the ${season(last)} market, using the 100 biggest deals of each season as the measure.</p>
    <p class="key"><span><i class="then"></i>Paid then</span><span><i class="now"></i>In ${season(last)} prices</span></p>
    <ol class="compare">${list.map((d, i) => { const f = fee(d), t = today(d); return `<li><button type="button" class="row" data-deal="${d.id}"><span class="n">${i + 1}</span>${avatar(d)}
      <span class="who"><b>${esc(d.player)}</b><span>${esc(clubName(d, 'from'))} to ${esc(clubName(d, 'to'))}, ${season(d.year)}</span></span>
      <span class="bars"><span><i class="then" style="width:${(f / top) * 82}%"></i>${money(f)}</span><span><i class="now" style="width:${(t / top) * 82}%"></i><b>${money(t)}</b></span></span></button></li>`; }).join('')}</ol>`;
}

const CREST_FILES = [['Hansa Rostock', 'F.C. Hansa Rostock Logo.svg'], ['GFC Ajaccio', 'GFCA Foot.png'], ['Grenoble', 'Logo GF38 (cropped).png'], ['Murcia', 'Real Murcia badge.svg'],
  ['Palermo', 'STEMMAPALERMO1987.png'], ['Al-Sadd', 'Al sadd.gif'], ['Danubio', 'Escudo Danubio.svg'], ['Vancouver', 'VAN Logo PRI FC RGB 2160x2160.png']];
function creditsPage() {
  page.innerHTML = `<h1>Credits</h1><p class="lead">Photos are from Wikimedia Commons, resized and cropped. Club crests belong to their clubs and are used only to identify them. This site is not affiliated with any club or league.
    Transfer data: ewenme/transfers and transfermarkt-datasets, both collected from Transfermarkt. Exchange rates: European Central Bank.</p>
    <p class="lead">Crests from Wikimedia Commons, CC BY-SA: ${CREST_FILES.map(([n, f]) => `<a href="https://commons.wikimedia.org/wiki/File:${encodeURIComponent(f)}" target="_blank" rel="noopener">${n}</a>`).join(', ')}. The other crests come from the football-logos collection on GitHub.</p>
    <ul class="credits">${Object.entries(photos).sort(([a], [b]) => a.localeCompare(b)).map(([k, p]) => `<li><a href="${esc(p.page)}" target="_blank" rel="noopener">${esc(k.replace('--', ' at ').replace(/-/g, ' '))}</a>, ${esc(p.author)}, ${esc(p.licence)}</li>`).join('')}</ul>`;
}

const NAV = [['season', 'Season'], ['all-time', 'All-time'], ['clubs', 'Clubs'], ['then-and-now', 'Then and now']];
function render(keep = false) {
  const [, where = 'season', arg = ''] = decodeURIComponent(location.hash).split('/');
  if (where === 'all-time') { allTab = Object.hasOwn(ALL, arg) ? arg : 'best'; allTimePage(); }
  else if (where === 'clubs') clubsPage(arg);
  else if (where === 'club') clubPage(arg);
  else if (where === 'then-and-now') thenNowPage();
  else if (where === 'credits') creditsPage();
  else { if (+arg >= first && +arg <= last) year = +arg; seasonPage(); }
  document.getElementById('nav')!.innerHTML = NAV.map(([k, t]) => `<a href="#/${k}" ${k === where || (k === 'clubs' && where === 'club') || (k === 'season' && !NAV.some(n => n[0] === where) && !['club', 'credits'].includes(where)) ? 'aria-current="page"' : ''}>${t}</a>`).join('');
  document.getElementById('currency')!.innerHTML = seg('cur', currency, [['EUR', '€'], ['GBP', '£'], ['USD', '$']]);
  if (!keep) scrollTo(0, 0);
}

document.addEventListener('click', e => {
  const t = e.target as Element, hit = t.closest<HTMLElement | SVGElement>('[data-deal],[data-year],[data-v]');
  const box = document.getElementById('deal') as HTMLDialogElement;
  if (t === box || t.closest('.close') || t.closest('.club')) box.close();
  if (!hit) return;
  // The buttons are redrawn on every change, so hand keyboard focus to the new copy.
  const refocus = (q: string) => document.querySelector<HTMLElement>(q)?.focus({ preventScroll: true });
  const { deal, year: y, v } = hit.dataset;
  if (deal) openDeal(deals[+deal], side, last);
  else if (y) {
    const step = hit.classList.contains('step') ? hit.getAttribute('aria-label') : '';
    history.replaceState(null, '', `#/season/${y}`); render(true);
    refocus(step ? `.step[aria-label="${step}"]:enabled` : `.years [data-year="${y}"]`);
  }
  else if (v !== undefined) {
    const id = hit.parentElement!.id;
    if (id === 'cur') setCurrency(v as Currency);
    if (id === 'kind') kind = +v;
    render(true); refocus(`#${id} [data-v="${v}"]`);
  }
});
document.addEventListener('mouseover', e => {
  const id = (e.target as Element).closest<HTMLElement>('#map [data-deal]')?.dataset.deal;
  const map = document.getElementById('map');
  map?.classList.toggle('picking', !!id);
  map?.querySelectorAll<HTMLElement>('[data-deal]').forEach(n => n.classList.toggle('on', n.dataset.deal === id));
});
document.getElementById('names')!.innerHTML = clubs.map(c => c.name).sort().map(n => `<option value="${esc(n)}">`).join('');
// Go as soon as the text can only mean one club; Enter takes the best match.
for (const type of ['input', 'change']) document.getElementById('search')!.addEventListener(type, e => {
  const box = e.target as HTMLInputElement, text = slug(box.value), close = text ? clubs.filter(c => slug(c.name).startsWith(text)) : [];
  const c = close.find(c => slug(c.name) === text) ?? (type === 'change' ? close[0] : undefined);
  if (c && (type === 'change' || close.length === 1)) { box.value = ''; box.blur(); location.hash = `#/club/${slug(c.name)}`; }
});
addEventListener('hashchange', () => { (document.getElementById('deal') as HTMLDialogElement).close(); render(); });
let wait = 0, width = innerWidth;
addEventListener('resize', () => {
  if (innerWidth === width) return;
  width = innerWidth; clearTimeout(wait);
  wait = window.setTimeout(() => { const m = document.getElementById('map'); if (m) drawMap(m, lastSeason); }, 150);
});
render();
