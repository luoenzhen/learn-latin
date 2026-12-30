import * as audio from './audio.js';
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const main = $('#main');
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
// **bold** and *Latin* in the lessons
export const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\*(.+?)\*/g, '<i lang="la">$1</i>');
export const note = w => w.x ? `<p class="note">${md(w.x)}</p>` : '';
export const head = w => w.h.split(/[,(;/]/)[0].trim(); // the word itself, without its other dictionary forms
export const plain = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/j/g, 'i').replace(/v/g, 'u').replace(/æ/g, 'ae').replace(/œ/g, 'oe').trim();
export const count = (n, one, many = one + 's') => `${n.toLocaleString('en')} ${n === 1 ? one : many}`;
export const pct = x => Math.round(x * 100) + '%';
export const ROMAN = ['', 'I', 'II', 'III', 'IV', 'V'];
export function shuffle(a) { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.6L12 18.6V5.4L7.6 9.5z"/><path d="M15 9a4 4 0 0 1 0 6M17.6 6.4a8 8 0 0 1 0 11.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
export const playBtn = (pack, i, label) => `<button class="play" data-pack="${esc(pack)}" data-i="${i}" aria-label="Listen to ${esc(label)}">${PLAY}</button>`;
export const wordBtn = (id, label) => playBtn('w' + Math.floor(id / 100), id % 100, label);
let gone = 0;
export function toast(t) { const e = $('#toast'); e.textContent = t; e.hidden = false; clearTimeout(gone); gone = setTimeout(() => { e.hidden = true; }, 4200); }
export async function sound(f) {
  try { return await f(); } catch { toast(navigator.onLine ? 'The recording could not be loaded. Check your connection and tap again.' : 'You are offline, and this recording is not saved on this device yet.'); return false; }
}
document.addEventListener('click', e => {
  audio.unlock();
  const b = e.target.closest('.play[data-pack]');
  if (b) sound(() => audio.play(b.dataset.pack, +b.dataset.i));
});
export const dlg = $('#dlg');
dlg.addEventListener('click', e => { if (e.target === dlg || e.target.closest('[data-close]')) dlg.close(); });
export function openDialog(html, label) { dlg.innerHTML = `<div class="sheet">${html}</div>`; dlg.setAttribute('aria-label', label); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; }

// The tag of a word in a text: part of speech, person, number, tense, mood, voice, gender, case, degree
const T = [
  { n: 'noun', v: 'verb', a: 'adjective', p: 'pronoun', d: 'adverb', r: 'preposition', c: 'conjunction', m: 'number', e: 'exclamation' },
  { 1: '1st person', 2: '2nd person', 3: '3rd person' }, { s: 'singular', p: 'plural' },
  { p: 'present', i: 'imperfect', f: 'future', r: 'perfect', l: 'pluperfect', t: 'future perfect' },
  { i: 'indicative', s: 'subjunctive', m: 'imperative', n: 'infinitive', p: 'participle', d: 'gerund', g: 'gerundive', u: 'supine' },
  { a: 'active', p: 'passive' }, { m: 'masculine', f: 'feminine', n: 'neuter' },
  { n: 'nominative', g: 'genitive', d: 'dative', a: 'accusative', b: 'ablative', v: 'vocative', l: 'locative' }, { c: 'comparative', s: 'superlative' }];
export function parse(tag) {
  const [pos, per, num, tense, mood, voice, gen, cas, deg] = T.map((m, i) => m[tag[i]] || '');
  if (tag[0] === 'v' && mood) {
    const form = /participle|gerund/.test(mood) ? [mood === 'participle' ? tense : '', mood === 'participle' ? voice : '', mood, cas, gen, num] : [per, num, tense, mood, voice];
    return 'verb, ' + form.filter(Boolean).join(' ');
  }
  const rest = [deg, cas, gen, num].filter(Boolean).join(' ');
  return rest ? `${pos}, ${rest}` : pos;
}
