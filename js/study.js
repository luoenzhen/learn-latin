// A study session: reviews that are due, then today's lesson, then new words in small groups.
import * as d from './data.js';
import * as srs from './srs.js';
import * as audio from './audio.js';
import { $, $$, main, esc, md, note, head, plain, shuffle, wordBtn, playBtn, count, sound } from './ui.js';
import { example, when } from './entry.js';
import { lessonBody } from './grammar.js';
let q = [], at = 0, tot = null, shown = 0, live = false, keys = null;
export const active = () => live;
export function leave() { live = false; audio.stop(); if (keys) removeEventListener('keydown', keys); keys = null; }

export function begin(p) {
  q = p.reviews.map(r => ({ ...r, mode: 'review' }));
  if (p.lesson >= 0) q.push({ t: 'g', id: p.lesson, mode: 'lesson' });
  for (let i = 0; i < p.fresh.length; i += 5) {
    const g = p.fresh.slice(i, i + 5);
    q.push(...g.map(id => ({ t: 'w', id, mode: 'new' })), ...shuffle(g).map(id => ({ t: 'w', id, mode: 'first' })));
  }
  at = 0; tot = { new: 0, rev: 0, right: 0, wrong: 0, g: 0 }; live = true; told = false;
  if (!keys) addEventListener('keydown', keys = key);
  step();
}
function key(e) {
  if (!live || e.metaKey || e.ctrlKey || e.altKey || $('#dlg').open || /INPUT|TEXTAREA/.test(e.target.tagName)) return;
  if (/^[1-4]$/.test(e.key)) { const b = $$('.opts button:not(:disabled)')[e.key - 1] || $$('.grades button')[e.key - 1]; if (b) { b.click(); e.preventDefault(); } }
  else if (e.key === ' ' && !e.target.closest('button,a')) { const b = $('.play'); if (b) { b.click(); e.preventDefault(); } }
  else if (e.key === 'Enter' && !e.target.closest('button,a')) { const b = $('[data-next]'); if (b) { b.click(); e.preventDefault(); } }
}
function frame(html, cls = '') {
  const share = Math.round(at / q.length * 100);
  main.innerHTML = `<section class="study ${cls}"><header><progress max="100" value="${share}" aria-label="Session progress">${share}%</progress><span>${at + 1} of ${q.length}</span><a class="btn quiet small" href="#today">Stop</a></header><div class="cardbox">${html}</div></section>`;
  scrollTo(0, 0);
}
const focus = s => $(s)?.focus({ preventScroll: true });
const secs = () => { const s = Math.min(90, Math.round((Date.now() - shown) / 1000)); if (s > 0) d.log(4, s); };
function next() { secs(); at++; step(); }
let told = false; // one message a session is enough when words cannot be played by themselves
const say = id => { if (d.pref('auto', 1)) (told ? f => f().catch(() => {}) : f => sound(f).then(ok => { if (ok === false && !navigator.onLine) told = true; }))(() => audio.word(id)); };

function step() {
  shown = Date.now(); audio.stop();
  if (at >= q.length) return finish();
  const it = q[at], ahead = q[at + 1]; if (ahead?.t === 'w') audio.preload(ahead.id);
  if (it.t === 'g') return it.mode === 'lesson' ? lesson(it) : askGrammar(it, Math.floor(Math.random() * d.grammar[it.id].q.length));
  if (it.t === 'o') return reveal(it);
  if (it.mode === 'new') return present(it);
  const c = d.card(it.id), s = c?.[0] ?? 0;
  if (it.mode === 'first') return choose(it, at % 3 === 2 ? 'hear' : 'la');
  if (s <= 1) return choose(it, 'la');
  if (s === 2) return choose(it, 'hear');
  if (s === 3) return choose(it, 'en');
  return c[3] % 2 && d.pref('type', 1) ? typed(it) : reveal(it);
}
function present(it) {
  const w = d.words[it.id];
  frame(`<p class="cue">New word</p><div class="big"><h1 lang="la">${esc(head(w))}</h1>${wordBtn(w.id, head(w))}</div>
  ${w.h.includes(',') ? `<p class="parts" lang="la">${esc(w.h)}</p>` : ''}<p class="kind">${esc(w.l)}</p><p class="gloss">${esc(w.g)}</p>${note(w)}${example(w, false)}
  <div class="row"><button class="btn" data-next>Next</button><button class="btn quiet" data-know>I already know it</button></div>`);
  $('[data-next]').onclick = next; focus('[data-next]'); say(w.id);
  $('[data-know]').onclick = () => {
    const now = Date.now(); d.setCard(w.id, [srs.DONE - 1, srs.dayStart(now, 60), Math.floor(now / 1000), 1, 0, now]); d.log(0); tot.new++;
    q = q.filter((x, i) => i <= at || x.t !== 'w' || x.id !== w.id); next();
  };
}
function options(list, right, done) {
  const box = $('.opts');
  box.onclick = e => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    const i = +b.dataset.k; $$('button', box).forEach((x, k) => { x.disabled = true; if (k === right) x.classList.add('right'); });
    if (i !== right) b.classList.add('wrong'); done(i === right);
  };
}
function choose(it, kind) {
  const w = d.words[it.id], list = shuffle([w, ...d.decoys(w, 3)]), right = list.indexOf(w), first = head(w);
  const ask = kind === 'la' ? `<p class="cue">What does it mean?</p><div class="big"><h1 lang="la">${esc(first)}</h1>${wordBtn(w.id, first)}</div>`
    : kind === 'hear' ? `<h1 class="vh">Listen. What does it mean?</h1><p class="cue" aria-hidden="true">Listen. What does it mean?</p><div class="big ear">${wordBtn(w.id, 'the word')}</div><button class="link" data-show>I can’t listen now</button>`
      : `<p class="cue">Which is the Latin word?</p><div class="big"><h1>${esc(w.g)}</h1></div>`;
  frame(`${ask}<div class="opts">${list.map((x, i) => `<button data-k="${i}"${kind === 'en' ? ' lang="la"' : ''}>${esc(kind === 'en' ? head(x) : x.g)}</button>`).join('')}</div><div class="after"></div>`);
  if (kind !== 'en') say(w.id);
  const sh = $('[data-show]'); if (sh) sh.onclick = () => { const h = document.createElement('h1'); h.lang = 'la'; h.textContent = first; $('.big').prepend(h); $('h1.vh').remove(); sh.remove(); };
  options(list, right, ok => after(it, ok, kind !== 'la'));
}
function typed(it) {
  const w = d.words[it.id];
  frame(`<p class="cue">Type the Latin word (dictionary form)</p><div class="big"><h1>${esc(w.g)}</h1></div><p class="kind">${esc(w.l)}</p>
  <form class="type"><input name="a" aria-label="Your answer in Latin" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" lang="la" placeholder="No need for long marks"><button class="btn">Check</button></form><button class="link" data-give>I don’t remember</button><div class="after"></div>`);
  const other = /writes|written|shortened/.test(w.x || '') ? w.x.split('*').filter((_, i) => i % 2).map(plain) : [];
  const f = $('.type'); f.a.focus({ preventScroll: true });
  const end = ok => { f.a.disabled = true; f.querySelector('button').remove(); $('[data-give]')?.remove(); f.a.classList.add(ok ? 'right' : 'wrong'); after(it, ok, true); };
  f.onsubmit = e => { e.preventDefault(); if (f.a.value.trim()) { const v = plain(f.a.value); end(v === plain(w.h) || w.h.split(/[,;()/]/).some(x => plain(x) === v) || other.includes(v)); } };
  $('[data-give]').onclick = () => end(false);
}
function reveal(it) { // you judge yourself
  const o = it.t === 'o' ? d.own().find(x => x.key === it.id) : null, w = o || d.words[it.id];
  if (!w) return next();
  frame(`<p class="cue">Say the meaning to yourself, then check</p><div class="big"><h1 lang="la">${esc(head(w))}</h1>${o ? '' : wordBtn(w.id, head(w))}</div><div class="after"><button class="btn" data-next>Show the answer</button></div>`);
  focus('[data-next]'); if (!o) say(w.id);
  $('[data-next]').onclick = () => {
    $('.after').innerHTML = `<div class="answer">${parts(w)}<p class="gloss">${esc(w.g)}</p>${o ? '' : note(w) + example(w, false)}</div>
    <div class="grades"><button class="btn quiet" data-g="forget">Forgot</button><button class="btn quiet" data-g="vague">Unsure</button><button class="btn" data-g="know" data-next>Knew it</button><button class="btn quiet" data-g="easy">Easy</button></div>`;
    focus('[data-next]'); $('.grades').onclick = e => { const g = e.target.closest('button')?.dataset.g; if (g) { grade(it, g); next(); } };
  };
}
function grade(it, g) {
  const now = Date.now(), ok = g === 'know' || g === 'easy';
  if (it.again) return;
  if (it.t === 'o') { const o = d.own().find(x => x.key === it.id); if (o) d.setOwn(o, srs.rate(o.c, g, now)); }
  else if (it.t === 'g') d.setG(it.id, srs.rate(d.gcard(it.id), g, now));
  else d.setCard(it.id, srs.rate(d.card(it.id), g, now));
  d.log(1); tot.rev++; if (g !== 'forget') { d.log(2); tot.right++; } else tot.wrong++;
  if (!ok && g === 'forget') q.push({ ...it, again: true });
}
const parts = w => w.h.includes(',') ? `<p class="parts" lang="la">${esc(w.h)}</p>` : ''; // a word with one form needs no second line
function after(it, ok, kindShown) {
  const w = d.words[it.id], box = $('.after');
  const info = `<div class="answer ${ok ? 'good' : 'bad'}" role="status"><p class="verdict">${ok ? 'Right.' : 'Not this time.'}</p>${kindShown || parts(w) ? `<p class="parts" lang="la">${esc(w.h)}</p>` : ''}<p class="gloss">${esc(w.g)}</p>${note(w)}${example(w, false)}</div>`;
  if (kindShown) say(w.id);
  if (it.mode === 'first' || it.again) {
    if (it.mode === 'first' && !d.started(d.card(w.id))) { d.setCard(w.id, srs.learn(Date.now())); d.log(0); tot.new++; }
    if (!ok) q.splice(Math.min(q.length, at + 4), 0, { ...it, again: true });
    box.innerHTML = info + '<button class="btn" data-next>Next</button>'; $('[data-next]').onclick = next;
  } else if (!ok) {
    grade(it, 'forget'); box.innerHTML = info + '<button class="btn" data-next>Next</button>'; $('[data-next]').onclick = next;
  } else {
    box.innerHTML = info + '<div class="grades"><button class="btn quiet" data-g="vague">Unsure</button><button class="btn" data-g="know" data-next>Knew it</button><button class="btn quiet" data-g="easy">Easy</button></div>';
    $('.grades').onclick = e => { const g = e.target.closest('button')?.dataset.g; if (g) { grade(it, g); next(); } };
  }
  focus('[data-next]'); box.scrollIntoView({ block: 'nearest' });
}
function lesson(it) {
  const g = d.grammar[it.id];
  frame(`${lessonBody(it.id)}<div class="row"><button class="btn" data-next>I’ve read this, test me</button></div>`, 'wide');
  $('[data-next]').onclick = () => { q.splice(at + 1, 0, ...g.q.map((_, i) => ({ t: 'g', id: it.id, mode: 'check', i }))); next(); };
}
export function askGrammar(it, i) {
  if (it.i !== undefined) i = it.i;
  const g = d.grammar[it.id], [ask, opts, ans, why] = g.q[i], order = shuffle(opts.map((_, k) => k));
  frame(`<p class="cue">${esc(g.t)}</p><div class="big"><h1 class="ask">${md(ask)}</h1></div><div class="opts">${order.map((k, n) => `<button data-k="${n}">${md(opts[k])}</button>`).join('')}</div><div class="after"></div>`);
  options(order, order.indexOf(ans), ok => {
    if (it.mode === 'check') { if (i === g.q.length - 1 && !d.gcard(it.id)) { d.setG(it.id, srs.learn(Date.now())); d.log(3); tot.g++; } } else grade(it, ok ? 'know' : 'forget');
    $('.after').innerHTML = `<div class="answer ${ok ? 'good' : 'bad'}" role="status"><p class="verdict">${ok ? 'Right.' : 'Not this time.'}</p>${why ? `<p>${md(why)}</p>` : ''}${it.mode === 'check' ? '' : `<p><a href="#g-${it.id + 1}">Read the lesson again</a></p>`}</div><button class="btn" data-next>Next</button>`;
    $('[data-next]').onclick = next; focus('[data-next]'); $('.after').scrollIntoView({ block: 'nearest' });
  });
}
function finish() {
  leave();
  const t = d.tally(), nd = d.nextDue(), bits = [];
  if (tot.new) bits.push(count(tot.new, 'new word')); if (tot.g) bits.push(count(tot.g, 'lesson')); if (tot.rev) bits.push(`${count(tot.rev, 'review')}, ${tot.right} remembered`);
  main.innerHTML = `<section class="study done"><h1>That’s it for now</h1><p class="lead">${bits.length ? bits.join('. ') + '.' : 'Nothing was due.'} You have learned ${count(t.n, 'word')}, which make up ${d.words.length ? Math.round(t.bible * 100) : 0}% of the running words in the Latin Bible.</p>
  ${nd < Infinity ? `<p>The next review is ${when(nd)}.${tot.new ? ' New words need that first review most, so come back for it if you can.' : ''}</p>` : ''}
  <div class="row"><a class="btn" href="#today">Back to today</a><a class="btn quiet" href="#read">Read something</a></div></section>`;
}
