// Course data. index.json opens first; words and lessons follow; books and texts are fetched when opened.
import * as store from './store.js';
import * as srs from './srs.js';
const json = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
export let idx = null, grammar = null, texts = null;
export const words = []; // id -> {id,h,l,g,f,e,n,d,x,s}; x is a line on spelling or look-alikes
export async function boot() {
  const parts = await Promise.all([json('data/index.json'), json('data/grammar.json'), json('data/texts.json'), ...[1, 2, 3, 4, 5].map(s => json(`data/w${s}.json`))]);
  [idx, grammar, texts] = parts;
  parts.slice(3).forEach((list, k) => { for (const [id, h, l, g, f, e, n, d, x] of list) words[id] = { id, h, l, g, f, e, n, d, x, s: k + 1 }; });
}
const kept = new Map();
const keep = (key, f) => { if (!kept.has(key)) { kept.set(key, f().catch(e => { kept.delete(key); throw e; })); if (kept.size > 12) kept.delete(kept.keys().next().value); } return kept.get(key); };
export const text = id => keep('passages', () => json('data/passages.json')).then(all => all[id]);
export const book = id => keep('b' + id, () => json(`data/b/${id}.json`));
export const sounds = () => keep('snd', () => json('data/sounds.json'));

export const wdoc = id => 'w' + Math.floor(id / 100);
export const card = id => id < 0 ? undefined : store.get(wdoc(id), id);
export const setCard = (id, c) => store.put(wdoc(id), id, c);
export const gcard = i => store.get('g0', i);
export const setG = (i, c) => store.put('g0', i, c);
export const started = c => !!c && c[0] >= 0;
export const knows = id => started(card(id));
export const pref = (k, d) => store.get('prefs', k)?.[0] ?? d;
export const setPref = (k, v) => store.put('prefs', k, [v, Date.now()]);
// words met in the library that the course does not teach: [stage, due, last, reps, lapses, headword, meaning, time]
export const ownKey = h => { let n = 7; for (const c of h) n = (n * 31 + c.codePointAt(0)) >>> 0; return h.normalize('NFD').replace(/[^a-zA-Z]/g, '').slice(0, 12).toLowerCase() + n.toString(36); };
export const own = () => Object.entries(store.all('own')).filter(([, r]) => r[0] >= 0).map(([key, r]) => ({ key, h: r[5], g: r[6], c: [...r.slice(0, 5), r[7]] }));
export const setOwn = (o, c) => store.put('own', o.key, [...c.slice(0, 5), o.h, o.g, c[5]]);

export const stageOf = id => { let s = 1; while (id >= idx.start[s]) s++; return s; };
export function tally() { // what has been learned, counted once per call
  const r = { n: 0, per: [0, 0, 0, 0, 0, 0], bible: 0, dante: 0, box: Array(10).fill(0), g: 0 };
  for (let id = 0; id < idx.n.length; id++) {
    const c = card(id); if (!started(c)) continue;
    r.n++; r.per[stageOf(id)]++; r.bible += idx.n[id]; r.dante += idx.dn[id]; r.box[c[0]]++;
  }
  r.bible /= idx.tot[0]; r.dante /= idx.tot[1];
  idx.gs.forEach((_, i) => { if (started(gcard(i))) r.g++; });
  return r;
}
export function due(now = Date.now()) {
  const out = [];
  for (let id = 0; id < idx.n.length; id++) if (srs.isDue(card(id), now)) out.push({ t: 'w', id, at: card(id)[1] });
  idx.gs.forEach((_, i) => { if (srs.isDue(gcard(i), now)) out.push({ t: 'g', id: i, at: gcard(i)[1] }); });
  for (const o of own()) if (srs.isDue(o.c, now)) out.push({ t: 'o', id: o.key, at: o.c[1] });
  return out.sort((a, b) => a.at - b.at);
}
export function nextDue(now = Date.now()) {
  let at = Infinity; const see = c => { if (srs.isActive(c) && c[1] > now / 1000) at = Math.min(at, c[1]); };
  for (let id = 0; id < idx.n.length; id++) see(card(id));
  idx.gs.forEach((_, i) => see(gcard(i))); own().forEach(o => see(o.c));
  return at;
}
// days: '2026-01-31.device' -> [new words, reviews, right answers, lessons, seconds, time]
export function dayRow(key) { const r = [0, 0, 0, 0, 0]; for (const [k, v] of Object.entries(store.all('days'))) if (k.startsWith(key + '.')) for (let i = 0; i < 5; i++) r[i] += +v[i] || 0; return r; }
export function log(i, n = 1) {
  const now = Date.now(), k = srs.dayKey(now) + '.' + store.device, r = [...(store.get('days', k) || [0, 0, 0, 0, 0, now])];
  r[i] += n; r[5] = now; store.put('days', k, r);
}
export function dayMap() { const m = new Map(); for (const [k, v] of Object.entries(store.all('days'))) { const d = k.split('.')[0], r = m.get(d) || [0, 0, 0, 0, 0]; for (let i = 0; i < 5; i++) r[i] += +v[i] || 0; m.set(d, r); } return m; }
export function streak() {
  const m = dayMap(), now = Date.now(), on = p => { const r = m.get(srs.dayAt(now, p)); return !!r && r[0] + r[1] + r[3] > 0; };
  let n = 0, p = on(0) ? 0 : -1; while (on(p)) { n++; p--; } return n;
}
export function plan() {
  const now = Date.now(), done = dayRow(srs.dayKey(now)), reviews = due(now);
  const perDay = pref('perDay', 10), quota = Math.max(0, srs.newQuota(perDay, reviews.length + done[1]) - done[0]);
  const fresh = []; for (let id = 0; id < idx.n.length && fresh.length < quota; id++) if (!card(id)) fresh.push(id);
  let lesson = -1; if (done[3] < pref('perGram', 1)) lesson = idx.gs.findIndex((_, i) => !gcard(i));
  return { reviews, fresh, lesson, done, minutes: Math.max(1, Math.round((reviews.length * 9 + fresh.length * 35 + (lesson >= 0 ? 240 : 0)) / 60)) };
}
export const nextLesson = () => idx.gs.findIndex((_, i) => !gcard(i));
export function coverage(t) { let k = 0, n = t.o; for (let i = 0; i < t.w.length; i += 2) { n += t.w[i + 1]; if (knows(t.w[i])) k += t.w[i + 1]; } return n ? k / n : 0; }
export const isRead = id => store.get('read', id)?.[0] === 1;
export function nextText() { const open = texts.filter(t => !isRead(t.id) && t.k !== 'italian'); return open.find(t => coverage(t) >= 0.75) || open[0] || null; }
// a stage taken as known after a test: its words come back spread over the next two months
export function markStage(s) {
  const now = Date.now(); let k = 0;
  const mk = i => [6, srs.dayStart(now, 8 + (i * 7) % 60), Math.floor(now / 1000), 1, 0, now];
  for (let id = idx.start[s - 1]; id < idx.start[s]; id++) if (!knows(id)) { setCard(id, mk(k++)); }
  idx.gs.forEach((g, i) => { if (g === s && !started(gcard(i))) setG(i, mk(k++)); });
  return k;
}
// wrong answers that look plausible: same part of speech, near in frequency, no shared meaning
export function decoys(w, n) {
  const kind = w.l.split(',')[0], toks = new Set(w.g.toLowerCase().split(/[^a-z]+/).filter(x => x.length > 2)), out = [], seen = new Set([w.g]);
  const pool = []; for (let d = 1; d < idx.n.length && pool.length < n * 8; d++) for (const id of [w.id - d, w.id + d]) { const x = words[id]; if (x && x.l.split(',')[0] === kind) pool.push(x); }
  if (pool.length < n) for (const x of words) if (x.id !== w.id) pool.push(x);
  for (let k = pool.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [pool[k], pool[j]] = [pool[j], pool[k]]; }
  for (const x of pool) { if (seen.has(x.g) || x.g.toLowerCase().split(/[^a-z]+/).some(t => toks.has(t))) continue; seen.add(x.g); out.push(x); if (out.length === n) break; }
  return out;
}
