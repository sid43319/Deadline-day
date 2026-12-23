import { geoConicConformal, geoPath } from 'd3-geo';
import { feature, mesh } from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import { clubName, clubs, FREE, look, photo, slug, type Deal } from './data';
import { crest, esc, glow, headshot, price, surname } from './ui';

const topo = world as any;
const countries = (feature(topo, topo.objects.countries) as any).features;
const LEAGUES = new Set(['Germany', 'Netherlands', 'Portugal', 'France', 'United Kingdom', 'Spain', 'Italy']);
const MAJOR = ['Real Madrid', 'Barcelona', 'Atlético Madrid', 'Sevilla', 'Valencia', 'Man United', 'Liverpool', 'Arsenal', 'Newcastle',
  'Aston Villa', 'Bayern Munich', 'Dortmund', 'Leipzig', 'RB Leipzig', 'Hamburg', 'Frankfurt', 'Juventus', 'Inter', 'Roma', 'Napoli', 'Fiorentina',
  'PSG', 'Marseille', 'Lyon', 'Lille', 'Bordeaux', 'Monaco', 'Ajax', 'PSV', 'Porto', 'Benfica'];

interface Node { x: number; y: number; hx: number; hy: number; r: number; name: string; away: boolean; busy: boolean; fixed?: boolean }

/** Nudge overlapping crests and photos apart while keeping them close to home. */
function relax(nodes: Node[], w: number, h: number) {
  for (let step = 0; step < 160; step++) {
    for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) {
      const a = nodes[i], b = nodes[j], need = a.r + b.r + 3;
      let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
      if (d >= need) continue;
      if (d < 0.01) { dx = 1; dy = (i % 3) - 1; d = Math.hypot(dx, dy); }
      const push = (need - d) / 2 / d;
      a.x -= dx * push; a.y -= dy * push; b.x += dx * push; b.y += dy * push;
    }
    for (const n of nodes) {
      n.x += (n.hx - n.x) * 0.04; n.y += (n.hy - n.y) * 0.04;
      n.x = Math.min(Math.max(n.x, n.r + 6), w - n.r - 6); n.y = Math.min(Math.max(n.y, n.r + 6), h - n.r - 20);
    }
  }
}

export function drawMap(box: HTMLElement, all: Deal[]) {
  const w = box.clientWidth, h = box.clientHeight;
  if (!w || !h) return;
  const small = w < 620, list = all.slice(0, small ? 3 : 6);
  const proj = geoConicConformal().rotate([-4, 0]).center([0, 47]).parallels([38, 55])
    .fitExtent([[small ? 6 : 60, 24], [w - (small ? 6 : 60), h - 24]], { type: 'MultiPoint', coordinates: [[-9.6, 38], [18.4, 41], [-3, small ? 36 : 36.6], [-2, 56], [14.5, 54]] });
  const path = geoPath(proj);
  const land = countries.map((c: any) => {
    const d = path(c); return d ? `<path class="${LEAGUES.has(c.properties.name) ? 'league' : 'land'}" d="${d}"/>` : '';
  }).join('');
  const borders = path(mesh(topo, topo.objects.countries, (a: any, b: any) => a !== b) as any);

  const nodes = new Map<string, Node>();
  const add = (name: string, lat: number, lon: number, busy: boolean) => {
    const old = nodes.get(name);
    if (old) { old.busy ||= busy; if (busy) old.r = small ? 17 : 24; return; }
    let [x, y] = proj([lon, lat])!, away = false;
    if (x < 0 || x > w || y < 0 || y > h) {         // far-away clubs sit on the edge, in their direction
      const cx = w / 2, cy = h / 2, a = Math.atan2(-(lat - 47), lon - 4);
      const s = Math.min((w / 2 - 34) / Math.abs(Math.cos(a) || 1e-6), (h / 2 - 34) / Math.abs(Math.sin(a) || 1e-6));
      x = cx + Math.cos(a) * s; y = cy + Math.sin(a) * s; away = true;
    }
    nodes.set(name, { x, y, hx: x, hy: y, r: busy ? (small ? 17 : 24) : small ? 9 : 13, name, away, busy });
  };
  const place = (d: Deal, side: 'from' | 'to') => {
    const name = clubName(d, side), own = d[side] >= 0 ? clubs[d[side]] : null, l = look(name);
    add(name, l.lat || own?.lat || 20, l.lat ? l.lon : own?.lat ? own.lon : -40, true); return nodes.get(name)!;
  };
  const ends = list.map(d => [place(d, 'from'), place(d, 'to')] as const);
  for (const name of MAJOR) { const c = clubs.find(c => c.name === name); const l = look(name); if (c && !(small && nodes.size > 22)) add(name, l.lat || c.lat, l.lat ? l.lon : c.lon, false); }
  relax([...nodes.values()], w, h);

  // The biggest moves carry the player's photo; their line bends to pass through it.
  const heads = list.length, top = Math.max(...list.map(d => d.raw), 1);
  const bubbles = list.map((d, i): Node => {
    const [a, b] = ends[i], side = i % 2 ? 1 : -1, len = Math.hypot(b.x - a.x, b.y - a.y), near = len < 90 ? (i < heads ? 46 : 16) : 0;
    const x = (a.x + b.x) / 2 + ((b.y - a.y) * 0.16 + near) * side, y = (a.y + b.y) / 2 - (b.x - a.x) * 0.16 * side - near;
    return { x, y, hx: x, hy: y, r: i < heads ? (small ? 25 : i === 0 ? 54 : 40) : 4, name: d.player, away: false, busy: true };
  });
  const held = [...nodes.values()], spots = new Map(held.map(n => [n, [n.x, n.y]]));
  // Leave room for the name tag under each photo.
  const tag = bubbles.map((m, i) => ({ ...m, r: i < heads ? m.r + (small ? 10 : 15) : 4, y: m.y + 8, hy: m.hy + 8 }));
  for (let k = 0; k < 14; k++) { relax([...tag, ...held], w, h); for (const [n, [x, y]] of spots) { n.x = x; n.y = y; } }
  bubbles.forEach((m, i) => { m.x = tag[i].x; m.y = tag[i].y - 8; });

  const defs: string[] = [], lines: string[] = [], faces: string[] = [];
  list.forEach((d, i) => {
    const [a, b] = ends[i], m = bubbles[i], from = glow(a.name), to = glow(b.name);
    const cx = 2 * m.x - (a.x + b.x) / 2, cy = 2 * m.y - (a.y + b.y) / 2;
    const width = (d.kind === FREE ? 5 : 3 + 10 * Math.sqrt(d.raw / top)) * (small ? 0.65 : 1), p = `M${a.x} ${a.y}Q${cx} ${cy} ${b.x} ${b.y}`;
    defs.push(`<linearGradient id="g${i}" gradientUnits="userSpaceOnUse" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}"><stop offset=".15" stop-color="${from}"/><stop offset=".85" stop-color="${to}"/></linearGradient>`);
    lines.unshift(`<g class="move" data-deal="${d.id}"><path d="${p}" stroke="#070c10" stroke-width="${width + 5}" opacity=".7"/>
      <path class="line" pathLength="1" d="${p}" stroke="url(#g${i})" stroke-width="${width}"/><path class="dash" d="${p}" stroke-width="${Math.max(1.5, width / 4)}"/><path d="${p}" stroke="transparent" stroke-width="24"/></g>`);
    if (i >= heads) return;
    const ph = photo(d, 'from') ?? photo(d, 'to'), r = m.r;
    faces.push(`<button type="button" class="face ${i ? '' : 'first'}" data-deal="${d.id}" style="left:${m.x}px;top:${m.y}px;--r:${r}px;--c:${to}">
      ${ph ? `<i><img src="/players/${ph.key}.jpg" alt="" style="${headshot(ph, r * 2)}"></i>` : `<em>${crest(a.name, Math.round(r * 1.2))}</em>`}
      <span><b>${esc(surname(d.player))}</b> ${price(d)}</span></button>`);
  });
  const marks = held.map(n => `<a class="spot ${n.busy ? 'busy' : ''}" ${clubs.some(c => c.name === n.name) ? `href="#/club/${slug(n.name)}"` : ''} title="${esc(n.name)}" aria-label="${esc(n.name)}"
    style="left:${n.x}px;top:${n.y}px;--r:${n.r}px">${crest(n.name, Math.round(n.r * (n.busy ? 1.35 : 1.7)))}${n.away ? `<span>${esc(n.name)}</span>` : ''}</a>`).join('');
  box.innerHTML = `<svg viewBox="0 0 ${w} ${h}" aria-hidden="true"><defs>${defs.join('')}</defs>${land}<path class="border" d="${borders}"/>${lines.join('')}</svg>${marks}${faces.join('')}`;
}
