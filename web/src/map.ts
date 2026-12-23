import { geoConicConformal, geoPath } from 'd3-geo';
import { select } from 'd3-selection';
import { zoom, zoomIdentity, type ZoomTransform } from 'd3-zoom';
import { feature, mesh } from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import { clubs, type Deal, type Money } from './data';

export const IN = '#b98c00', OUT = '#3987e5';
const REST: [number, number] = [-13, 46.5];       // everyone outside the seven leagues
const topo = world as any;
const land = feature(topo, topo.objects.land) as any;
const borders = mesh(topo, topo.objects.countries, (a: any, b: any) => a !== b) as any;

interface Flow { a: number; b: number; value: number; n: number; seed: number }
interface Pt { x: number; y: number }

export function createMap(canvas: HTMLCanvasElement, onPick: (club: number) => void,
                          onHover: (club: number, x: number, y: number) => void) {
  const ctx = canvas.getContext('2d')!;
  const base = document.createElement('canvas');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let w = 0, h = 0, dpr = 1, t: ZoomTransform = zoomIdentity;
  let pts: Pt[] = [], rest: Pt = { x: 0, y: 0 };
  let flows: Flow[] = [], totals = new Map<number, number>(), max = 1;
  let selected = -1, hover = -1, focus: Deal | null = null, equal = false;
  const proj = geoConicConformal().rotate([-4, 0]).center([0, 47]).parallels([38, 55]);

  const at = (i: number): Pt => {
    const p = i < 0 ? rest : pts[i];
    return { x: t.applyX(p.x), y: t.applyY(p.y) };
  };

  function drawBase() {
    base.width = w * dpr; base.height = h * dpr;
    const c = base.getContext('2d')!;
    c.setTransform(dpr * t.k, 0, 0, dpr * t.k, dpr * t.x, dpr * t.y);
    const path = geoPath(proj, c);
    c.fillStyle = '#1a2d38'; c.beginPath(); path(land); c.fill();
    c.strokeStyle = '#0d1a22'; c.lineWidth = 1.1 / t.k; c.beginPath(); path(borders); c.stroke();
  }

  function resize() {
    const r = canvas.getBoundingClientRect();
    w = r.width; h = r.height; dpr = Math.min(devicePixelRatio || 1, 2);
    if (!w || !h) return;
    canvas.width = w * dpr; canvas.height = h * dpr;
    const pad = Math.min(w, h) * 0.05;
    proj.fitExtent([[pad, pad + (w > 700 ? 20 : 40)], [w - pad, h - pad]],
      { type: 'MultiPoint', coordinates: [[-14, 46], [18.5, 41], [-9, 36.5], [-2, 55.5], [14, 54]] });
    // Clubs on Atlantic islands are pulled in to the edge of the map.
    pts = clubs.map(c => {
      const p = proj([Math.max(c.lon, -12.5), Math.max(c.lat, 35.6)])!;
      return { x: p[0], y: p[1] };
    });
    const p = proj(REST)!; rest = { x: p[0], y: p[1] };
    drawBase();
  }

  const curve = (a: Pt, b: Pt) => {
    const dx = b.x - a.x, dy = b.y - a.y;
    return { x: (a.x + b.x) / 2 + dy * 0.18, y: (a.y + b.y) / 2 - dx * 0.18 };
  };
  const along = (a: Pt, c: Pt, b: Pt, s: number): Pt => ({
    x: (1 - s) ** 2 * a.x + 2 * (1 - s) * s * c.x + s * s * b.x,
    y: (1 - s) ** 2 * a.y + 2 * (1 - s) * s * c.y + s * s * b.y,
  });

  function frame(now: number) {
    if (w && h) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      ctx.drawImage(base, 0, 0, w, h);
      ctx.lineCap = 'round';
      const who = selected >= 0 ? selected : hover;
      for (const f of flows) {
        const mine = who < 0 || f.a === who || f.b === who;
        if (selected >= 0 && !mine) continue;
        const isFocus = !!focus && f.a === focus.from && f.b === focus.to;
        const a = at(f.a), b = at(f.b), c = curve(a, b);
        const size = equal ? 0.12 : Math.sqrt(f.value / max);
        const color = who >= 0 && f.a === who ? OUT : IN;
        ctx.strokeStyle = color;
        ctx.globalAlpha = isFocus ? 1 : focus ? 0.07 : who >= 0 ? (mine ? 0.65 : 0.05) : 0.1 + size * 0.6;
        ctx.lineWidth = isFocus ? Math.max(3, size * 7.6) : 0.6 + size * 7;
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.quadraticCurveTo(c.x, c.y, b.x, b.y); ctx.stroke();
        if (isFocus || (!focus && mine && (size > 0.1 || equal))) {
          const p = along(a, c, b, calm ? 0.6 : (now / 3200 + f.seed) % 1);
          ctx.globalAlpha = isFocus || who >= 0 ? 1 : 0.35 + size * 0.65;
          ctx.fillStyle = '#fff';
          ctx.beginPath(); ctx.arc(p.x, p.y, 1.1 + size * 2, 0, 7); ctx.fill();
        }
      }
      drawClubs(who);
    }
    requestAnimationFrame(frame);
  }

  function drawClubs(who: number) {
    const partners = new Set<number>();
    if (who >= 0) for (const f of flows) if (f.a === who || f.b === who) { partners.add(f.a); partners.add(f.b); }
    const ranked = [...totals].sort((a, b) => b[1] - a[1]);
    const biggest = ranked.length ? ranked[0][1] : 1;
    ctx.globalAlpha = 1;
    if (focus) { partners.clear(); partners.add(focus.from); partners.add(focus.to); }
    for (const [i, v] of ranked) {
      if (i < 0) continue;
      const p = at(i), dim = focus ? !partners.has(i) : who >= 0 && i !== who && !partners.has(i);
      ctx.globalAlpha = dim ? 0.15 : 1;
      ctx.beginPath(); ctx.arc(p.x, p.y, 2 + 5 * Math.sqrt(v / biggest), 0, 7);
      ctx.fillStyle = i === who ? '#ffd60a' : '#e8eef1'; ctx.fill();
      ctx.lineWidth = 1.5; ctx.strokeStyle = '#0d1a22'; ctx.stroke();
    }
    // Labels: most active clubs first, skipping any that would overlap.
    const boxes: number[][] = [];
    ctx.font = '600 13px "Barlow", sans-serif'; ctx.textBaseline = 'middle';
    const order = focus ? [focus.to, focus.from] : who >= 0 ? [who, ...ranked.map(r => r[0]).filter(i => i !== who && partners.has(i))]
      : ranked.map(r => r[0]);
    let shown = 0; const limit = who >= 0 ? 24 : Math.round((w < 700 ? 9 : 16) * Math.min(t.k, 4));
    for (const i of [-1, ...order.filter(i => i >= 0)]) {
      if (shown >= limit) break;
      if (i < 0 && (!totals.has(-1) || ((focus || who >= 0) && !partners.has(-1)))) continue;
      const p = at(i), text = i < 0 ? 'Rest of world' : clubs[i].name, tw = ctx.measureText(text).width;
      const spot = [[p.x + 9, p.y], [p.x - 9 - tw, p.y], [p.x - tw / 2, p.y - 14], [p.x - tw / 2, p.y + 14]]
        .map(([x, y]) => [x, y - 8, x + tw, y + 8])
        .find(b => b[0] > 4 && b[2] < w - 4 && !boxes.some(o => b[0] < o[2] + 3 && b[2] > o[0] - 3 && b[1] < o[3] && b[3] > o[1]));
      if (!spot) continue;
      boxes.push(spot); shown++;
      ctx.globalAlpha = 1; ctx.lineWidth = 3.5; ctx.strokeStyle = '#0d1a22'; ctx.lineJoin = 'round';
      ctx.strokeText(text, spot[0], spot[1] + 8);
      ctx.fillStyle = i >= 0 && i === who ? '#ffd60a' : '#e8eef1'; ctx.fillText(text, spot[0], spot[1] + 8);
    }
    ctx.globalAlpha = 1;
  }

  const nearest = (e: MouseEvent) => {
    const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    let best = -1, dist = 16;
    for (const i of totals.keys()) {
      if (i < 0) continue;
      const p = at(i), d = Math.hypot(p.x - x, p.y - y);
      if (d < dist) { dist = d; best = i; }
    }
    return { best, x, y };
  };
  canvas.addEventListener('mousemove', e => {
    const n = nearest(e); hover = n.best;
    canvas.style.cursor = hover >= 0 ? 'pointer' : 'grab';
    onHover(hover, n.x, n.y);
  });
  canvas.addEventListener('mouseleave', () => { hover = -1; onHover(-1, 0, 0); });
  canvas.addEventListener('click', e => onPick(nearest(e).best));
  select(canvas).call(zoom<HTMLCanvasElement, unknown>().scaleExtent([1, 9])
    // One finger scrolls the page on phones; two fingers move the map.
    .filter(e => !e.button && !(e.type.startsWith('touch') && e.touches.length < 2))
    .translateExtent([[-200, -200], [2600, 1800]])
    .on('zoom', e => { t = e.transform; drawBase(); }) as any).on('dblclick.zoom', null);
  new ResizeObserver(resize).observe(canvas);
  resize(); requestAnimationFrame(frame);

  return {
    show(list: Deal[], money: Money, free: boolean, club: number, picked: Deal | null) {
      selected = club; focus = picked; equal = free; flows = []; totals = new Map();
      const pairs = new Map<string, Flow>();
      for (const d of list) {
        const k = `${d.from}>${d.to}`, v = free ? 1 : d[money];
        const f = pairs.get(k) ?? { a: d.from, b: d.to, value: 0, n: 0, seed: (d.id * 0.618) % 1 };
        f.value += v; f.n++; pairs.set(k, f);
        for (const c of [d.from, d.to]) totals.set(c, (totals.get(c) ?? 0) + v);
      }
      flows = [...pairs.values()].sort((a, b) => a.value - b.value);
      max = flows.length ? flows[flows.length - 1].value : 1;
    },
  };
}
