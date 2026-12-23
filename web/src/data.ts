import { RATES } from './rates';

export const PAID = 0, FREE = 1;
export interface Club { name: string; country: string; lat: number; lon: number; top: number[] }
export interface Grade {
  letter: string; pct: number; football: number; winning: number; money: number;
  mins: number; ga: number; won: [string, number][]; here: boolean; partial: boolean;
}
export interface Deal {
  id: number; player: string; age: number | null; pos: string; from: number; to: number; other: string;
  year: number; kind: number; raw: number; adj: number; exit: number; grade: Grade | null; value: number;
}
export interface Look { name: string; crest: boolean; c1: string; c2: string; mono: string; lat: number; lon: number }
export interface Photo { x: number; y: number; w: number; h: number; author: string; licence: string; page: string; /** set when the shirt is not the one the page asks for */ other?: string; season?: number }

export let clubs: Club[] = [], deals: Deal[] = [];
export let first = 0, last = 0;
export let looks: Record<string, Look> = {}, photos: Record<string, Photo> = {};

const json = async (path: string) => {
  const r = await fetch(path);
  if (!r.ok || !r.headers.get('content-type')?.includes('json')) throw new Error(`${path}: ${r.status}`);
  return r.json();
};

export async function load() {
  const [d, l, p] = await Promise.all([json('/data.json'), json('/clubs.json').catch(() => ({})), json('/photos.json').catch(() => ({}))]);
  ({ clubs, first, last } = d); looks = l; photos = p;
  deals = d.deals.map((r: any[], id: number): Deal => ({
    id, player: r[0], age: r[1], pos: r[2], from: r[3], to: r[4], other: r[5], year: r[6], kind: r[8],
    raw: r[9], adj: r[10], exit: r[11], value: r[13] ?? 0,
    grade: r[12] && {
      letter: r[12][0], pct: r[12][1], football: r[12][2], winning: r[12][3], money: r[12][4],
      mins: r[12][5], ga: r[12][6], won: r[12][7], here: !!r[12][8], partial: !!r[12][9],
    },
  }));
}

const FOLD: Record<string, string> = { ø: 'o', ł: 'l', ı: 'i', ß: 'ss', đ: 'd', æ: 'ae' };
export const slug = (s: string) => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  .replace(/[øłıßđæ]/g, c => FOLD[c]).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export const clubName = (d: Deal, side: 'from' | 'to') => (d[side] < 0 ? d.other : clubs[d[side]].name);
export const season = (y: number) => `${y}/${String((y + 1) % 100).padStart(2, '0')}`;

const hue = (s: string) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
export function look(name: string): Look {
  const known = looks[slug(name)];
  if (known) return known;
  const mono = name.replace(/[^\p{L} ]/gu, '').split(' ').filter(w => w.length > 2).map(w => w[0]).join('').slice(0, 3).toUpperCase();
  return { name, crest: false, c1: `hsl(${hue(name)} 45% 38%)`, c2: '#e8eef1', mono: mono.length > 1 ? mono : name.slice(0, 3).toUpperCase(), lat: 0, lon: 0 };
}
/** A photo of the player in the kit of the club he is leaving or joining. */
export function photo(d: Deal, side: 'from' | 'to') {
  const key = `${slug(d.player)}--${slug(clubName(d, side))}`;
  const p = photos[key];
  // Years apart means a different player with the same name (Emerson, Pepe).
  return p && Math.abs(d.year - (p.season ?? d.year)) <= 8 ? { key, ...p } : null;
}

// ---- money ----
export type Currency = 'EUR' | 'GBP' | 'USD';
const SIGN: Record<Currency, string> = { EUR: '€', GBP: '£', USD: '$' };
export let currency: Currency = 'EUR';
export function setCurrency(c: Currency) { currency = c; localStorage.setItem('currency', c); }
const saved = localStorage.getItem('currency');
if (saved && saved in SIGN) currency = saved as Currency;

/** Euro millions in the chosen currency, at the average rate of that season's first year. */
export const convert = (v: number, year: number) => v * (currency === 'EUR' ? 1 : RATES[currency][Math.min(year, 2025) - 2000]);
export const fee = (d: Deal) => convert(d.raw, d.year);
export const today = (d: Deal) => convert(d.adj, last);
export const profit = (d: Deal) => (d.exit < 0 ? 0 : fee(deals[d.exit]) - fee(d));
export function money(v: number) {
  const a = Math.abs(v), s = (v < 0 ? '−' : '') + SIGN[currency];
  if (a >= 1000) return `${s}${(a / 1000).toFixed(1)}bn`;
  if (a >= 10 || a === 0) return `${s}${Math.round(a)}m`;
  return a >= 1 ? `${s}${a.toFixed(1)}m` : `${s}${Math.round(a * 1000)}k`;
}

// ---- clubs ----
const POINTS: Record<string, number> = { 'A+': 4.3, A: 4, 'A-': 3.7, 'B+': 3.3, B: 3, 'B-': 2.7, 'C+': 2.3, C: 2, 'C-': 1.7, D: 1, F: 0 };
const CURVE: [number, string][] = [[3.85, 'A'], [3.5, 'A-'], [3.15, 'B+'], [2.85, 'B'], [2.5, 'B-'], [2.15, 'C+'], [1.85, 'C'], [1.35, 'C-'], [0.5, 'D'], [0, 'F']];
export const letter = (avg: number) => CURVE.find(([min]) => avg >= min)![1];
export interface Standing { club: number; avg: number; n: number; hits: number; misses: number }
/** Average grade per club. Small samples are pulled toward the overall average, so 30 good deals can't beat 90. */
export function standings(): Standing[] {
  const by = new Map<number, number[]>(); let sum = 0, all = 0;
  for (const d of deals) if (d.grade) {
    const p = POINTS[d.grade.letter]; sum += p; all++;
    if (!by.has(d.to)) by.set(d.to, []);
    by.get(d.to)!.push(p);
  }
  return [...by].filter(([, l]) => l.length >= 30).map(([club, l]) => ({
    club, n: l.length, avg: (l.reduce((a, b) => a + b, 0) + (sum / all) * 15) / (l.length + 15),
    hits: l.filter(p => p >= 3.7).length, misses: l.filter(p => p <= 1).length,
  })).sort((a, b) => b.avg - a.avg);
}
