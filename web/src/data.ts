export const PAID = 0, FREE = 1;
export interface Club { name: string; country: string; lat: number; lon: number }
export interface Grade {
  letter: string; pct: number; football: number; winning: number; money: number;
  mins: number; ga: number; won: [string, number][]; here: boolean; partial: boolean;
}
export interface Deal {
  grade: Grade | null;
  id: number; player: string; from: number; to: number; other: string;
  year: number; kind: number; raw: number; adj: number; exit: number;
}
export type Money = 'adj' | 'raw';

type Row = [string, number | null, string, number, number, string, number, number, number, number, number, number, any[] | null];

export let clubs: Club[] = [];
export let deals: Deal[] = [];
export let first = 0, last = 0;

const toGrade = (g: any[] | null): Grade | null => g && {
  letter: g[0], pct: g[1], football: g[2], winning: g[3], money: g[4],
  mins: g[5], ga: g[6], won: g[7], here: !!g[8], partial: !!g[9],
};
const POINTS: Record<string, number> = { 'A+': 4.3, A: 4, 'A-': 3.7, 'B+': 3.3, B: 3, 'B-': 2.7, 'C+': 2.3, C: 2, 'C-': 1.7, D: 1, F: 0 };
export interface Standing { club: number; avg: number; n: number }
/** Average grade per club. Small samples are pulled toward the overall average, so 30 good deals can't beat 90. */
export function standings(): Standing[] {
  const by = new Map<number, number[]>();
  let sum = 0, all = 0;
  for (const d of deals) if (d.grade) {
    const p = POINTS[d.grade.letter]; sum += p; all++;
    by.set(d.to, [...(by.get(d.to) ?? []), p]);
  }
  const mean = sum / all;
  return [...by].filter(([, l]) => l.length >= 30)
    .map(([club, l]) => ({ club, n: l.length, avg: (l.reduce((a, b) => a + b, 0) + mean * 15) / (l.length + 15) }))
    .sort((a, b) => b.avg - a.avg);
}

export async function load() {
  const res = await fetch('/data.json');
  if (!res.ok) throw new Error(`data.json: ${res.status}`);
  const d = await res.json();
  ({ clubs, first, last } = d);
  deals = (d.deals as Row[]).map((r, id) => ({
    id, player: r[0], from: r[3], to: r[4], other: r[5], year: r[6],
    kind: r[8], raw: r[9], adj: r[10], exit: r[11], grade: toGrade(r[12]),
  }));
}

export const clubName = (i: number, d: Deal) => (i < 0 ? d.other : clubs[i].name);
export const season = (y: number) => `${y}/${String((y + 1) % 100).padStart(2, '0')}`;
export const euro = (v: number) => {
  const a = Math.abs(v), sign = v < 0 ? '−' : '';
  if (a >= 1000) return `${sign}€${(a / 1000).toFixed(1)}bn`;
  return `${sign}€${a >= 10 || a === 0 ? Math.round(a) : a.toFixed(1)}m`;
};
/** Sale price minus purchase price, for signings the club later let go. */
export const profit = (d: Deal, m: Money) => (d.exit < 0 ? 0 : deals[d.exit][m] - d[m]);
