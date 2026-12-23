import '@fontsource/barlow/400.css';
import '@fontsource/barlow/600.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/800.css';
import './style.css';
import { clubName, clubs, deals, euro, first, FREE, last, load, PAID, profit, season, standings, type Deal, type Money } from './data';
import { createMap, IN, OUT } from './map';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
function el(tag: string, cls = '', text = '') {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text) n.textContent = text;
  return n;
}

type Tab = 'season' | 'best' | 'worst' | 'flips' | 'fees' | 'clubs';
const state = { year: 2017, club: -1, kind: PAID, money: 'adj' as Money, tab: 'season' as Tab, focus: null as Deal | null };
let timer = 0;

await load();
const table = standings();
$('tagline').textContent = `Every signing graded, every fee in ${season(last)} money`;
const map = createMap($<HTMLCanvasElement>('map'), pickClub, hoverClub);
const inLeagues = (d: Deal) => d.to >= 0;
const mine = (d: Deal) => state.club < 0 || d.from === state.club || d.to === state.club;
const seasonDeals = () => deals.filter(d => d.year === state.year && d.kind === state.kind);
const sum = (l: Deal[]) => l.reduce((s, d) => s + d[state.money], 0);

function pickClub(i: number) { state.club = i === state.club ? -1 : i; state.focus = null; render(); }
function setYear(y: number) { state.year = y; state.focus = null; render(); }
function stop() { clearInterval(timer); timer = 0; $('play').textContent = 'Play'; }

function hoverClub(i: number, x: number, y: number) {
  const tip = $('tip'); tip.hidden = i < 0;
  if (i < 0) return;
  const all = seasonDeals(), ins = all.filter(d => d.to === i), outs = all.filter(d => d.from === i);
  tip.replaceChildren(el('b', '', clubs[i].name),
    el('span', '', state.kind === FREE ? `${ins.length} arrived free, ${outs.length} left free`
      : `Spent ${euro(sum(ins))}, received ${euro(sum(outs))}`));
  tip.style.left = `${Math.min(x + 14, $('stage').clientWidth - tip.offsetWidth - 8)}px`;
  tip.style.top = `${Math.max(8, y - 50)}px`;
}

function renderBars() {
  const rows = [];
  for (let y = first; y <= last; y++) {
    const l = deals.filter(d => d.year === y && d.kind === state.kind && (state.club < 0 ? inLeagues(d) : d.to === state.club));
    rows.push({ y, v: state.kind === FREE ? l.length : sum(l) });
  }
  const top = Math.max(...rows.map(r => r.v), 1);
  $('bars').replaceChildren(...rows.map(({ y, v }) => {
    const b = el('button', y === state.year ? 'on' : '') as HTMLButtonElement;
    const label = `${season(y)}: ${state.kind === FREE ? `${v} free transfers` : `${euro(v)} spent`}`;
    b.type = 'button'; b.title = label; b.setAttribute('aria-label', label);
    b.setAttribute('aria-pressed', String(y === state.year));
    const bar = el('i'); bar.style.height = `${Math.max(2, (v / top) * 100)}%`;
    const box = el('div'); box.append(bar);
    b.append(box, el('span', '', `’${String(y % 100).padStart(2, '0')}`));
    b.onclick = () => { stop(); setYear(y); };
    return b;
  }));
}

function renderClub() {
  const box = $('club'); box.replaceChildren();
  if (state.club < 0) return;
  const paid = deals.filter(d => d.kind === PAID && mine(d));
  const spent = sum(paid.filter(d => d.to === state.club)), got = sum(paid.filter(d => d.from === state.club));
  const head = el('div', 'clubhead'), x = el('button', 'text', 'Show all clubs') as HTMLButtonElement;
  x.type = 'button'; x.onclick = () => pickClub(-1);
  head.append(el('h2', '', clubs[state.club].name), x);
  const stats = el('dl');
  for (const [k, v] of [['Spent', euro(spent)], ['Received', euro(got)], ['Balance', euro(got - spent)]]) {
    const d = el('div'); d.append(el('dt', '', k), el('dd', '', v)); stats.append(d);
  }
  const rank = table.findIndex(s => s.club === state.club);
  if (rank >= 0) {
    const line = el('p', 'rank', `${ordinal(rank + 1)} of ${table.length} clubs for business, averaging ${table[rank].avg.toFixed(2)} over ${table[rank].n} graded signings`);
    stats.append(line);
  }
  box.append(head, el('p', 'sub', `${clubs[state.club].country}. Totals since ${season(first)}. Years outside the top division are incomplete`), stats);
}

const ordinal = (n: number) => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th');
const plural = (n: number, one: string, many = `${one}s`) => `${n.toLocaleString('en')} ${n === 1 ? one : many}`;

/** Share of signings a bell-curve score beats. */
function beats(z: number) {
  const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp(-z * z / 2);
  const p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return Math.round(100 * Math.min(Math.max(z > 0 ? 1 - p : p, 0.01), 0.99));
}

function badge(d: Deal) {
  const l = d.grade?.letter ?? '';
  const b = el('span', `badge g${l ? l[0] : 'none'}`, l || '–');
  b.setAttribute('aria-label', l ? `Grade ${l}` : 'No grade'); return b;
}

function detail(d: Deal) {
  const box = el('div', 'detail'), g = d.grade;
  if (!g) {
    box.append(el('p', '', d.to < 0 ? 'No grade: the buyer is outside our seven leagues.'
      : d.year < 2010 ? 'No grade: our match data only starts in 2012.'
      : d.year >= last ? 'No grade yet: too early to judge.'
      : 'No grade: not enough match data for this player at this club.'));
    return box;
  }
  for (const [k, z] of [['Football', g.football], ['Winning', g.winning], ['Money', g.money]] as [string, number][]) {
    const p = beats(z), row = el('div', 'meter'), bar = el('div', 'bar'), fill = el('i');
    fill.style.width = `${p}%`; bar.append(fill);
    row.append(el('span', '', k), bar, el('span', '', `Beats ${p}%`)); box.append(row);
  }
  const count = (f: (t: string) => boolean) => g.won.filter(([t]) => f(t)).length;
  const league = count(t => t === 'league'), cups = count(t => t === 'cup'), europe = count(t => t !== 'league' && t !== 'cup');
  const facts = [`${plural(g.mins, 'minute')}${g.partial ? ' since 2012' : ''}`, plural(g.ga, 'goal or assist', 'goals and assists')];
  if (league) facts.push(plural(league, 'league title'));
  if (cups) facts.push(plural(cups, 'domestic cup'));
  if (europe) facts.push(plural(europe, 'European trophy', 'European trophies'));
  box.append(el('p', '', facts.join(', ')));
  if (g.partial) box.append(el('p', '', 'Arrived before our match data starts, so the early seasons are estimated.'));
  if (g.here) box.append(el('p', '', 'Still at the club, so this grade can change.'));
  return box;
}

const NOTES = {
  best: ['Best signings since 2010, for the price and the size of the club', 'Best free signings since 2010, for the size of the club'],
  worst: ['Worst signings since 2010 that cost €20m or more', 'Worst free signings since 2010'],
  clubs: ['Best business: average grade, with at least 30 graded signings', 'Best business: average grade, with at least 30 graded signings'],
  season: ['Biggest fees this season', 'Free transfers this season, best graded first'],
  fees: ['Biggest fees since 2000', 'Free signings since 2000, starting with those later sold for most'],
  flips: ['Most profit from buying a player and selling them on', 'Most made from a player who arrived for nothing'],
};

function renderList() {
  const tabs: [Tab, string][] = state.kind === FREE
    ? [['season', season(state.year)], ['best', 'Best'], ['worst', 'Worst'], ['flips', 'Flips']]
    : [['season', season(state.year)], ['best', 'Best'], ['worst', 'Worst'], ['flips', 'Flips'], ['fees', 'Fees']];
  if (state.club < 0) tabs.push(['clubs', 'Clubs']);
  if (!tabs.some(([id]) => id === state.tab)) state.tab = 'season';
  $('tabs').replaceChildren(...tabs.map(([id, name]) => {
    const b = el('button', state.tab === id ? 'on' : '', name) as HTMLButtonElement;
    b.type = 'button'; b.setAttribute('aria-pressed', String(state.tab === id));
    b.onclick = () => { state.tab = id; state.focus = null; render(); $('list').scrollTop = 0; };
    return b;
  }));
  $('note').textContent = NOTES[state.tab][state.kind];

  if (state.tab === 'clubs') {
    $('list').replaceChildren(...table.map((s, i) => {
      const li = el('li'), b = el('button') as HTMLButtonElement, who = el('div', 'who'), val = el('div', 'val');
      b.type = 'button';
      who.append(el('b', '', clubs[s.club].name), el('span', '', `${clubs[s.club].country}, ${s.n} graded signings`));
      val.append(el('b', '', s.avg.toFixed(2)));
      b.append(el('i', '', String(i + 1)), who, val);
      b.onclick = () => { state.tab = 'best'; pickClub(s.club); };
      li.append(b); return li;
    }));
    return;
  }

  const graded = state.tab === 'best' || state.tab === 'worst', way = state.tab === 'worst' ? -1 : 1;
  const flips = state.tab === 'flips', m = state.money;
  let l = (state.tab === 'season' ? seasonDeals() : deals.filter(d => d.kind === state.kind));
  l = flips ? l.filter(d => d.exit >= 0 && profit(d, m) > 0 && (state.club < 0 ? inLeagues(d) : d.to === state.club)) : l.filter(mine);
  if (graded) l = l.filter(d => d.grade && (state.club < 0 || d.to === state.club) && (way > 0 || state.club >= 0 || state.kind === FREE || d.adj >= 20));
  if (state.club >= 0 && state.tab === 'worst') l = l.filter(d => d.grade!.pct < 50);
  const score = (d: Deal) => (graded ? way * d.grade!.pct : !flips && state.kind === FREE ? d.grade?.pct ?? -1 : flips ? profit(d, m) : d[m]);
  l = l.sort((a, b) => score(b) - score(a)).slice(0, 50);

  const at = $('list').scrollTop;
  $('list').replaceChildren(...l.map((d, i) => {
    const li = el('li'), b = el('button', d === state.focus ? 'on' : '') as HTMLButtonElement;
    b.type = 'button';
    const who = el('div', 'who'), val = el('div', 'val');
    who.append(el('b', '', d.player), el('span', '', `${clubName(d.from, d)} → ${clubName(d.to, d)}${state.tab === 'season' ? '' : `, ${season(d.year)}`}`));
    if (flips || state.kind === FREE) {
      const e = d.exit >= 0 ? deals[d.exit] : null, p = profit(d, m);
      if (e && p > 0) {
        val.append(el('b', '', `+${euro(p)}`), el('span', '', `sold ${season(e.year)}`));
        who.append(el('span', '', `${d.kind === FREE ? 'Free' : euro(d[m])}, sold to ${clubName(e.to, e)} for ${euro(e[m])}`));
      } else val.append(el('b', '', 'Free'));
    } else {
      val.append(el('b', '', euro(d[m])), el('span', '', m === 'adj' ? `paid ${euro(d.raw)}` : `${euro(d.adj)} adjusted`));
    }
    b.append(el('i', '', String(i + 1)), badge(d), who, val);
    b.setAttribute('aria-expanded', String(d === state.focus));
    b.onclick = () => { stop(); state.year = d.year; state.focus = d === state.focus ? null : d; render(); };
    li.append(b); if (d === state.focus) li.append(detail(d)); return li;
  }));
  $('list').scrollTop = at;
  if (!l.length) $('list').append(el('li', 'empty', state.tab === 'season'
    ? 'No deals of this type in this season. Pick another season below the map.' : 'No deals of this type in our data.'));
}

function render() {
  $('season').textContent = season(state.year);
  const key = (c: string, text: string) => { const s = el('span', '', text), i = el('i'); i.style.background = c; s.prepend(i); return s; };
  $('legend').replaceChildren(...(state.club >= 0 ? [key(IN, 'Arrivals'), key(OUT, 'Departures')]
    : [key(IN, state.kind === FREE ? 'Free transfer' : 'Thicker line, bigger fee')]));
  for (const [id, v] of [['kind', String(state.kind)], ['money', state.money]] as const)
    for (const b of $(id).querySelectorAll('button')) {
      b.classList.toggle('on', b.dataset.v === v); b.setAttribute('aria-pressed', String(b.dataset.v === v));
    }
  renderBars(); renderClub(); renderList();
  map.show(seasonDeals(), state.money, state.kind === FREE, state.club, state.focus);
}

$('kind').onclick = e => { const v = (e.target as HTMLElement).dataset.v; if (v) { state.kind = +v; state.focus = null; render(); } };
$('money').onclick = e => { const v = (e.target as HTMLElement).dataset.v; if (v) { state.money = v as Money; render(); } };
$('play').onclick = () => {
  if (timer) return stop();
  if (state.year === last) setYear(first);
  $('play').textContent = 'Pause';
  timer = window.setInterval(() => (state.year >= last ? stop() : setYear(state.year + 1)), 1600);
};
$('clubs').append(...clubs.map(c => c.name).sort().map(n => { const o = el('option') as HTMLOptionElement; o.value = n; return o; }));
$<HTMLInputElement>('search').oninput = e => {
  const box = e.target as HTMLInputElement, i = clubs.findIndex(c => c.name.toLowerCase() === box.value.trim().toLowerCase());
  if (i >= 0) { state.club = i; state.focus = null; box.value = ''; box.blur(); render(); }
};
render();
