import { clubName, deals, fee, FREE, look, money, photo, profit, season, slug, type Deal } from './data';

export const esc = (s: string | number) => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
export type Side = 'from' | 'to';

// ---- colour ----
function rgb(c: string): [number, number, number] {
  if (c[0] === '#') return [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)) as [number, number, number];
  const [h, s, l] = c.match(/[\d.]+/g)!.map(Number), a = (s / 100) * Math.min(l / 100, 1 - l / 100);
  return [0, 8, 4].map(n => { const k = (n + h / 30) % 12; return 255 * (l / 100 - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))); }) as [number, number, number];
}
export const light = (c: string) => { const [r, g, b] = rgb(c); return (0.299 * r + 0.587 * g + 0.114 * b) / 255; };
/** The club's main colour, or its second when the first would vanish on a dark background. */
export function glow(name: string) {
  const { c1, c2 } = look(name);
  if (light(c1) > 0.22) return c1;
  if (light(c2) > 0.22) return c2;
  const [r, g, b] = rgb(c1); return `rgb(${[r, g, b].map(v => Math.round(v + (255 - v) * 0.45)).join(' ')})`;
}
export const ink = (c: string) => (light(c) > 0.55 ? '#10161b' : '#ffffff');

// ---- pieces ----
export function crest(name: string, size: number) {
  const l = look(name);
  return l.crest
    ? `<img class="crest" src="/crests/${slug(name)}.png" alt="" width="${size}" height="${size}">`
    : `<svg class="crest" width="${size}" height="${size}" viewBox="0 0 40 40" aria-hidden="true"><path d="M5 4h30v17c0 9-7 13-15 16C12 34 5 30 5 21z" fill="${l.c1}" stroke="${l.c2}" stroke-width="2.5"/><text x="20" y="23" text-anchor="middle" font-size="${l.mono.length > 2 ? 11 : 14}" font-weight="800" fill="${ink(l.c1)}" font-family="Barlow Condensed">${esc(l.mono)}</text></svg>`;
}
export const badge = (d: Deal) => (d.grade ? `<span class="badge g${d.grade.letter[0]}" aria-label="Grade ${d.grade.letter}">${d.grade.letter}</span>` : '');
export const price = (d: Deal) => (d.kind === FREE ? 'Free' : money(fee(d)));

/** Where the surname starts, keeping "van Dijk" and "De Bruyne" whole. */
function split(player: string) {
  const w = player.split(' '); let i = w.length - 1;
  while (i > 1 && /^(van|von|de|der|den|di|da|dos|del|la|le|el|ter|ten|mac|ben|saint)$/i.test(w[i - 1])) i--;
  return player.length - w.slice(i).join(' ').length - 1;
}
export const surname = (player: string) => player.slice(split(player) + 1);

function name(d: Deal) {
  const i = split(d.player);
  return i < 0 ? `<b>${esc(d.player)}</b>` : `<small>${esc(d.player.slice(0, i))}</small><b>${esc(d.player.slice(i + 1))}</b>`;
}

/** Photo in the right kit, or a poster in that club's colours when no free photo exists. */
export function art(d: Deal, side: Side) {
  const club = clubName(d, side), p = photo(d, side), l = look(club);
  return p
    ? `<img class="photo" src="/players/${p.key}.jpg" alt="${esc(d.player)} ${p.other ? esc(p.other) : `playing for ${esc(club)}`}" style="object-position:${p.x}% ${Math.max(0, p.y - 8)}%">${p.other ? `<span class="other">Pictured ${esc(p.other)}</span>` : ''}`
    : `<div class="poster" style="--a:${l.c1};--b:${l.c2}">${crest(club, 220)}</div>`;
}

/** Scale and shift a photo so the face fills a circle of the given size. */
export function headshot(p: { x: number; y: number; w: number; h: number }, size: number) {
  const scale = (size * 2.3) / Math.min(p.w, p.h), w = p.w * scale, h = p.h * scale;
  const left = Math.min(0, Math.max(size - w, size / 2 - (p.x / 100) * w)), top = Math.min(0, Math.max(size - h, size / 2 - (p.y / 100) * h));
  return `width:${w}px;height:${h}px;left:${left}px;top:${top}px`;
}

/** Small round photo, or the crest when there is none. */
export function avatar(d: Deal, size = 56) {
  const p = photo(d, 'from') ?? photo(d, 'to');
  return `<span class="avatar" style="width:${size}px;height:${size}px;--c:${glow(clubName(d, 'to'))}">${p ? `<img src="/players/${p.key}.jpg" alt="" loading="lazy" style="${headshot(p, size)}">` : crest(clubName(d, 'to'), Math.round(size * 0.68))}</span>`;
}

export function card(d: Deal, rank: number, side: Side, size = '', stat = price(d), note = '') {
  const a = clubName(d, 'from'), b = clubName(d, 'to');
  return `<button type="button" class="card ${size}" data-deal="${d.id}" style="--to:${glow(b)}">
    ${art(d, side)}
    <span class="rank">${rank}</span>${badge(d)}
    <span class="info">
      <span class="name" style="--n:${Math.max(...surname(d.player).split(/[ -]/).map(w => w.length))}">${name(d)}</span>
      <span class="fee">${stat}${note ? `<small>${esc(note)}</small>` : ''}</span>
      <span class="route">${crest(a, 34)}<span>${esc(a)}</span><i aria-label="to">→</i>${crest(b, 34)}<span>${esc(b)}</span></span>
    </span></button>`;
}

export function row(d: Deal, rank: number, stat = price(d), note = '') {
  const a = clubName(d, 'from'), b = clubName(d, 'to');
  return `<li><button type="button" class="row" data-deal="${d.id}">
    <span class="n">${rank}</span>
    <span class="pair">${crest(a, 30)}<i aria-hidden="true">→</i>${crest(b, 30)}</span>
    <span class="who"><b>${esc(d.player)}</b><span>${esc(a)} to ${esc(b)}</span></span>
    ${badge(d) || '<span></span>'}
    <span class="amount"><b>${stat}</b>${note ? `<span>${esc(note)}</span>` : ''}</span></button></li>`;
}

// ---- deal window ----
const plural = (n: number, one: string, many = `${one}s`) => `${n.toLocaleString('en')} ${n === 1 ? one : many}`;
/** Share of signings that a bell-curve score beats. */
function beats(z: number) {
  const t = 1 / (1 + 0.2316419 * Math.abs(z)), k = 0.3989423 * Math.exp((-z * z) / 2);
  const p = k * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return Math.round(100 * Math.min(Math.max(z > 0 ? 1 - p : p, 0.01), 0.99));
}

function verdict(d: Deal, last: number) {
  const g = d.grade;
  if (!g) return `<p>${d.to < 0 ? 'No grade: the buyer is outside our seven leagues.' : d.year < 2010 ? 'No grade: our match data only starts in 2012.'
    : d.year >= last ? 'No grade yet: too early to judge.' : 'No grade: not enough match data for this player at this club.'}</p>`;
  const won = (f: (t: string) => boolean) => g.won.filter(([t]) => f(t)).length;
  const league = won(t => t === 'league'), cup = won(t => t === 'cup'), euro = won(t => t !== 'league' && t !== 'cup');
  const facts = [plural(g.mins, 'minute') + (g.partial ? ' since 2012' : ''), plural(g.ga, 'goal or assist', 'goals and assists')];
  if (league) facts.push(plural(league, 'league title'));
  if (cup) facts.push(plural(cup, 'domestic cup'));
  if (euro) facts.push(plural(euro, 'European trophy', 'European trophies'));
  const meters = ([['Football', g.football], ['Winning', g.winning], ['Money', g.money]] as const).map(([k, z]) =>
    `<div class="meter"><span>${k}</span><div class="bar"><i style="width:${beats(z)}%"></i></div><span>Beats ${beats(z)}%</span></div>`).join('');
  return `${meters}<ul class="facts">${facts.map(f => `<li>${f}</li>`).join('')}</ul>
    ${g.partial ? '<p>Arrived before our match data starts, so the early seasons are estimated.</p>' : ''}
    ${g.here ? '<p>Still at the club, so this grade can change.</p>' : ''}`;
}

export function openDeal(d: Deal, side: Side, last: number) {
  const box = document.getElementById('deal') as HTMLDialogElement;
  const flip: Side = side === 'from' ? 'to' : 'from', here = photo(d, side), there = photo(d, flip);
  const shown: Side = there && (!here || (here.other && !there.other)) ? flip : side, p = photo(d, shown);
  const out = d.exit >= 0 ? deals[d.exit] : null;
  const next = out && (out.kind === FREE ? `Left for ${esc(clubName(out, 'to'))} on a free in ${season(out.year)}.`
    : `Sold to ${esc(clubName(out, 'to'))} for ${money(fee(out))} in ${season(out.year)}${profit(d) > 0 ? `, a profit of ${money(profit(d))}` : ''}.`);
  const club = (s: Side) => { const n = clubName(d, s); return d[s] < 0 ? `<span class="club">${crest(n, 56)}${esc(n)}</span>` : `<a class="club" href="#/club/${slug(n)}">${crest(n, 56)}${esc(n)}</a>`; };
  box.innerHTML = `<div class="art">${art(d, shown)}${p ? `<a class="credit" href="${esc(p.page)}" target="_blank" rel="noopener">Photo: ${esc(p.author.replace(/^photo(graph)? by /i, ''))}, ${esc(p.licence)}</a>` : ''}</div>
    <div class="body"><button type="button" class="close" aria-label="Close">×</button>
      <p class="when">${season(d.year)}${d.age ? `, aged ${d.age}` : ''}</p>
      <h2>${esc(d.player)}</h2>
      <div class="clubs">${club('from')}<i>→</i>${club('to')}</div>
      <div class="headline"><span class="fee">${price(d)}</span>${badge(d)}</div>
      ${verdict(d, last)}${next ? `<p>${next}</p>` : ''}</div>`;
  box.showModal();
}
