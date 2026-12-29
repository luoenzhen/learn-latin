// The full entry of a word, in a dialog.
import * as d from './data.js';
import * as srs from './srs.js';
import { esc, note, head, wordBtn, openDialog, dlg, toast, count, ROMAN, $ } from './ui.js';
const CASES = ['Nominative', 'Genitive', 'Dative', 'Accusative', 'Ablative'];
const PLACES = ['Present', '', '', '', '', '', 'Imperfect, 3rd person', 'Future, 3rd person', 'Perfect, 3rd person', 'Present subjunctive, 3rd person', 'Present participle', 'Perfect participle'];
export function forms(w) {
  const f = w.f; if (!f) return '';
  const cell = x => `<td lang="la">${esc(x || '–')}</td>`;
  if (f.length === 10) return `<table class="forms"><thead><tr><th scope="col">Case</th><th scope="col">Singular</th><th scope="col">Plural</th></tr></thead><tbody>${CASES.map((c, i) => `<tr><th scope="row">${c}</th>${cell(f[i * 2])}${cell(f[i * 2 + 1])}</tr>`).join('')}</tbody></table>`;
  return `<table class="forms"><thead><tr><th scope="col">Present</th><th scope="col">Singular</th><th scope="col">Plural</th></tr></thead><tbody>${['1st person', '2nd person', '3rd person'].map((c, i) => `<tr><th scope="row">${c}</th>${cell(f[i])}${cell(f[i + 3])}</tr>`).join('')}</tbody></table>
  <table class="forms"><tbody>${f.slice(6).map((x, i) => `<tr><th scope="row">${PLACES[i + 6]}</th>${cell(x)}</tr>`).join('')}</tbody></table>`;
}
const bare = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/j/g, 'i');
export function example(w, link = true) {
  if (!w.e) return '';
  const [la, en, ref, bk, ch] = w.e, stems = new Set([...w.h.split(/[,;()/\s]+/), ...(w.f || [])].map(bare).filter(x => x.length > 1));
  const roots = [head(w), ...(w.x || '').split('*').filter((_, i) => i % 2)].map(x => bare(x).slice(0, Math.max(3, bare(x).length - 2))).filter(x => x.length > 3);
  const line = la.replace(/\s*\/\s*/g, ' ').split(/([\p{L}]+)/u).map(t => /\p{L}/u.test(t) && (stems.has(bare(t)) || (w.l !== 'preposition' && roots.some(x => bare(t).startsWith(x)))) ? `<mark>${esc(t)}</mark>` : esc(t)).join('');
  return `<figure class="ex"><blockquote lang="la">${line}</blockquote>${en ? `<p>${esc(en)}</p>` : ''}<figcaption>${link ? `<a href="#b-${esc(bk)}${ch ? '-' + ch : ''}" data-close>${esc(ref)}</a>` : esc(ref)}</figcaption></figure>`;
}
export const status = c => !c || c[0] < 0 ? 'Not started' : c[0] >= srs.DONE ? 'Known' : `Step ${c[0] + 1} of 9, next review ${when(c[1])}`;
export function when(s) {
  const now = Date.now(), diff = s - now / 1000;
  if (diff <= 0) return 'now';
  if (diff < 3600) return `in ${count(Math.ceil(diff / 60), 'minute')}`;
  const days = Math.round((srs.dayStart(s * 1000) - srs.dayStart(now)) / 86400);
  return days <= 0 ? 'later today' : days === 1 ? 'tomorrow' : `in ${days} days`;
}
export function openWord(id, after) {
  const w = d.words[id];
  const draw = () => {
    const c = d.card(id);
    openDialog(`<header class="entry"><div><h2 lang="la">${esc(w.h)}</h2><p class="kind">${esc(w.l)}</p></div>${wordBtn(id, head(w))}</header>
    <p class="gloss">${esc(w.g)}</p>${note(w)}
    ${example(w)}${forms(w)}
    <p class="meta">Stage ${ROMAN[w.s]}. ${count(w.n, 'time')} in the Bible, ${count(w.d, 'time')} in Dante. ${status(c)}.</p>
    <div class="row">${!d.started(c) ? '<button class="btn" data-do="add">Add to my reviews</button><button class="btn quiet" data-do="know">I know this word</button>' : c[0] < srs.DONE ? '<button class="btn quiet" data-do="know">I know this word</button>' : '<button class="btn quiet" data-do="add">Learn it again</button>'}<button class="btn quiet" data-close>Close</button></div>`, w.h);
  };
  draw();
  dlg.onclick = e => {
    const a = e.target.closest('[data-do]')?.dataset.do; if (!a) return;
    const now = Date.now();
    if (a === 'add') { d.setCard(id, srs.learn(now)); toast('Added. The first review comes in 10 minutes.'); }
    else d.setCard(id, [srs.DONE, 0, Math.floor(now / 1000), d.card(id)?.[3] || 0, d.card(id)?.[4] || 0, now]);
    draw(); after?.();
  };
}
