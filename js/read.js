import * as d from './data.js';
import * as store from './store.js';
import * as srs from './srs.js';
import * as audio from './audio.js';
import { $, $$, main, esc, md, plain, parse, wordBtn, count, pct, ROMAN, toast, sound } from './ui.js';
import { openWord, status } from './entry.js';
import { STAGES } from './grammar.js';
const panel = $('#gloss');
export const closeGloss = () => { panel.hidden = true; $('.w.on')?.classList.remove('on'); };
let run = 0; // the reading aloud that is going on
export const silence = () => { run++; audio.stop(); $('.line.now')?.classList.remove('now'); };

export function tabs(on) { return `<nav class="tabs" aria-label="Reading">${[['read', 'Passages'], ['bible', 'Whole Vulgate'], ['dante', 'Dante’s Latin']].map(([h, t]) => `<a href="#${h}"${h === on ? ' aria-current="page"' : ''}>${t}</a>`).join('')}</nav>`; }
export function list() {
  const kinds = { graded: 'Easy Latin', bible: 'Bible', dante: 'Dante', italian: 'Italian' }, next = d.nextText();
  main.innerHTML = `<h1>Read</h1>${tabs('read')}<p class="lead">Fifty chosen passages, easiest first, each with a recording and a translation. Tap any word to see what it is. The figure is the share of its words you have learned.</p>
  ${[1, 2, 3, 4, 5].map(s => `<section class="stage"><h2><span class="num">${ROMAN[s]}</span>${STAGES[s]}</h2><ul class="texts">${d.texts.filter(t => t.s === s).map(t => `<li class="${d.isRead(t.id) ? 'had' : ''}${t === next ? ' next' : ''}"><a href="#t-${t.id}"><b${t.k === 'graded' ? ' lang="la"' : ''}>${esc(t.t)}</b><span>${md(t.d)}</span><small>${kinds[t.k]}${t.ref ? ', ' + esc(t.ref) : ''}, ${count(t.n, 'line')}</small></a><em class="${d.isRead(t.id) ? 'ok' : ''}">${d.isRead(t.id) ? 'Read' : t.k === 'italian' ? '' : pct(d.coverage(t))}</em></li>`).join('')}</ul></section>`).join('')}`;
}

// ---- the reader: lines whose words can be tapped
const pre = (k, v) => { try { if (v === undefined) return localStorage.getItem('latin-' + k); localStorage.setItem('latin-' + k, v); } catch { /* blocked */ } return null; };
let show = pre('en') || 'tap', mark = pre('mark') === '1', chose = pre('mark') !== null;
function lineHtml(src, L, rec) {
  const [n, la, en, codes, extra] = L; let k = 0;
  const txt = src.a ? la.replace(/\s*\/\s*/g, '\n').split(/(\p{L}+)/u).map(t => {
    if (!/^\p{L}/u.test(t)) return esc(t).replace(/\n/g, '<br>');
    const q = codes[k++]; if (q === undefined || q < 0) return `<span class="w" role="button" tabindex="-1" data-q="-1">${esc(t)}</span>`;
    const w = src.l[src.a[q][0]][2];
    return `<span class="w${w >= 0 && !d.knows(w) ? ' new' : ''}" role="button" tabindex="-1" data-q="${q}">${esc(t)}</span>`;
  }).join('') : esc(la);
  const tr = en && en !== '^' ? `<button class="peek">Show English</button><p class="en">${esc(en)}${extra ? `<small>${esc(extra)}</small>` : ''}</p>` : en === '^' ? '<p class="en"><small>Translated together with the verse before.</small></p>' : '';
  return `<div class="line" data-n="${esc(n)}"><button class="no" ${rec ? '' : 'data-dev '}aria-label="Listen to ${esc(n)}">${esc(n)}</button><div><p class="la" lang="${src.k === 'italian' ? 'it' : 'la'}">${txt}</p>${tr}</div></div>`;
}
function tools(all, hasEn, words) {
  if (!chose) mark = d.tally().n >= 150; // with few words learned nearly every word would be underlined
  return `<div class="tools">${all ? '<button class="btn small" id="all">Play all</button>' : ''}${hasEn ? `<div class="seg" role="group" aria-label="English translation">${[['on', 'English'], ['tap', 'On tap'], ['off', 'Latin only']].map(([k, t]) => `<button data-en="${k}" aria-pressed="${show === k}">${t}</button>`).join('')}</div>` : ''}${words ? `<label class="check"><input type="checkbox" id="mark" ${mark ? 'checked' : ''}> Underline words I haven’t learned</label>` : ''}</div>`;
}
function wire(src, lines, id) {
  const box = $('.reader'), set = () => { box.dataset.en = show; box.classList.toggle('marked', mark); }; set();
  $$('[data-en].seg button, .seg [data-en]').forEach(b => { b.onclick = () => { show = b.dataset.en; pre('en', show); $$('.seg [data-en]').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('.line.open').forEach(x => x.classList.remove('open')); set(); }; });
  const m = $('#mark'); if (m) m.onchange = () => { mark = m.checked; chose = true; pre('mark', mark ? '1' : '0'); set(); };
  const ws = $$('.w', box); if (ws[0]) ws[0].tabIndex = 0;
  const playLine = i => { $('.line.now')?.classList.remove('now'); $$('.line', box)[i].classList.add('now'); return id ? sound(() => audio.line(id, i)) : audio.speak(lines[i][1]); };
  const all = $('#all');
  const playAll = async () => {
    const me = ++run; all.textContent = 'Stop'; all.classList.add('on');
    for (let i = 0; i < lines.length && me === run; i++) { const l = $$('.line', box)[i], r = l.getBoundingClientRect(); if (r.top < 90 || r.bottom > innerHeight - 120) l.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); if (!await playLine(i)) break; }
    if (me === run) run++; if (all.isConnected) { all.textContent = 'Play all'; all.classList.remove('on'); $('.line.now')?.classList.remove('now'); }
  };
  if (all) all.onclick = () => { if (all.textContent === 'Stop') { silence(); all.textContent = 'Play all'; all.classList.remove('on'); } else playAll(); };
  const tap = w => { ws.forEach(x => { x.tabIndex = -1; }); w.tabIndex = 0; $('.w.on')?.classList.remove('on'); w.classList.add('on'); gloss(src, +w.dataset.q, w.textContent, box); };
  box.onclick = async e => {
    const w = e.target.closest('.w'); if (w) return tap(w);
    const p = e.target.closest('.peek'); if (p) return p.closest('.line').classList.add('open');
    const n = e.target.closest('.no'); if (!n) return;
    if (!id && !audio.hasVoice()) return toast('This device has no Italian voice, so library pages can’t be read aloud. The fifty passages have recordings.');
    run++; const l = n.closest('.line'), i = $$('.line', box).indexOf(l); await playLine(i); l.classList.remove('now');
  };
  box.onkeydown = e => {
    const w = e.target.closest('.w'); if (!w) return;
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); return tap(w); }
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!step) return;
    const x = ws[ws.indexOf(w) + step]; if (x) { e.preventDefault(); w.tabIndex = -1; x.tabIndex = 0; x.focus(); }
  };
}
const isName = l => l[2] < 0 && (l[1] === 'name' || l[1].startsWith('name: ')); // “name: Moses” gives the name in the English text
function gloss(src, q, form, box) {
  const x = q >= 0 ? src.a[q] : null, l = x && src.l[x[0]];
  const draw = () => {
    if (!l) { panel.innerHTML = `<div class="g"><p class="gw"><b lang="la">${esc(form)}</b></p><p>No analysis for this word. It is usually a foreign word or a quotation.</p><button class="btn quiet small" data-x>Close</button></div>`; panel.hidden = false; return; }
    const [h, g, id] = l, name = isName(l), o = { key: d.ownKey(h), h, g }, mine = id < 0 && store.get('own', o.key), c = id >= 0 ? d.card(id) : mine && mine[0] >= 0 ? mine : null;
    panel.innerHTML = `<div class="g"><p class="gw"><b lang="la">${esc(form)}</b><span>${esc(parse(x[1]))}</span></p>
    <p class="gh"><b lang="la">${esc(h)}</b> ${name ? 'a name' + (g === 'name' ? '' : g.slice(4) === ': ' + h ? '' : '. In English' + esc(g.slice(4))) : esc(g || 'not in the dictionary')}</p>
    <p class="meta">${x[2] ? 'Parsed by scholars.' : 'Parsed automatically, so it can be wrong.'}${id >= 0 ? ` Stage ${ROMAN[d.stageOf(id)]}. ${status(c)}.` : mine ? ` ${status(c)}.` : ''}</p>
    <div class="row">${id >= 0 ? wordBtn(id, h) + '<button class="btn quiet small" data-full>Full entry</button>' : ''}${!c && !name && g && !g.startsWith('a word in Italian') ? '<button class="btn small" data-add>Add to my reviews</button>' : ''}<button class="btn quiet small" data-x>Close</button></div></div>`;
    panel.hidden = false;
    const re = () => { if (id >= 0 && d.knows(id)) $$('.w.new', box).forEach(w => { if (src.l[src.a[w.dataset.q]?.[0]]?.[2] === id) w.classList.remove('new'); }); draw(); };
    const a = $('[data-add]', panel); if (a) a.onclick = () => { const k = srs.learn(Date.now()); if (id >= 0) d.setCard(id, k); else d.setOwn(o, k); toast('Added. The first review comes in 10 minutes.'); re(); };
    const f = $('[data-full]', panel); if (f) f.onclick = () => openWord(id, re);
  };
  draw();
}
panel.addEventListener('click', e => { if (e.target.closest('[data-x]')) { const w = $('.w.on'); closeGloss(); w?.focus({ preventScroll: true }); } });

export async function text(id, still) {
  const t = await d.text(id); if (!still()) return;
  if (!t) { location.replace('#read'); return; }
  const meta = d.texts.find(x => x.id === id), i = d.texts.indexOf(meta), nx = d.texts[i + 1];
  main.innerHTML = `<article class="read"><p class="crumb"><a href="#read">Passages</a>, stage ${ROMAN[t.s]}</p><h1${t.k === 'graded' ? ' lang="la"' : ''}>${esc(t.t)}</h1><p class="lead">${md(t.d)}</p>
  <p class="meta">${t.ref ? (t.b ? `<a href="#b-${t.b[0]}${t.b[1] ? '-' + t.b[1] : ''}">${esc(t.ref)}</a>. ` : esc(t.ref) + '. ') : ''}${t.k === 'italian' ? 'Under each English line are the Latin words behind the Italian.' : `You have learned ${pct(d.coverage(meta))} of its words.`}</p>
  ${tools(true, true, t.k !== 'italian')}<div class="reader">${t.L.map(l => lineHtml(t, l, true)).join('')}</div>
  <h2>Did you follow it?</h2><div id="quiz">${t.q.map((q, k) => `<fieldset data-q="${k}"><legend>${md(q[0])}</legend><div class="opts">${q[1].map((o, j) => `<button data-k="${j}">${md(o)}</button>`).join('')}</div></fieldset>`).join('')}</div>
  <div class="row"><button class="btn" id="fin"${d.isRead(id) ? ' disabled' : ''}>${d.isRead(id) ? 'Read' : 'Mark as read'}</button>${nx ? `<a class="btn quiet" href="#t-${nx.id}">Next: ${esc(nx.t)}</a>` : ''}</div></article>`;
  wire(t, t.L, id);
  $('#fin').onclick = e => { store.put('read', id, [1, Date.now()]); e.target.disabled = true; e.target.textContent = 'Read'; toast('Marked as read.'); };
  $('#quiz').onclick = e => { const b = e.target.closest('button'); if (!b || b.disabled) return; const f = b.closest('fieldset'), q = t.q[f.dataset.q]; $$('button', f).forEach((x, k) => { x.disabled = true; if (k === q[2]) x.classList.add('right'); }); if (+b.dataset.k !== q[2]) b.classList.add('wrong'); };
}

// ---- the library
const DAN = () => d.idx.d.map(([k, t, desc, secs, ready]) => ({ k, t, desc, secs, ready }));
const hash = s => String(s).replace(/\./g, '-');
const ready = r => r ? `Stage ${ROMAN[r]}` : 'Hard';
export function bible() {
  const nt = d.idx.b.findIndex(b => b[0] === 'Mt');
  const grid = l => `<ul class="books">${l.map(b => `<li><a href="#b-${b[0]}"><b>${esc(b[1])}</b><span>${count(b[2], 'chapter')}</span><em>${ready(b[3])}</em></a></li>`).join('')}</ul>`;
  main.innerHTML = `<h1>Read</h1>${tabs('bible')}<p class="lead">All seventy-three books of the Clementine Vulgate with the Douay-Rheims translation beside each verse. The stage is when you will know nine in ten of the running words.</p>
  <form class="jump"><label for="ref">Go to a passage</label><input id="ref" placeholder="John 3:16" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="btn">Open</button></form>
  <h2>New Testament</h2>${grid(d.idx.b.slice(nt))}<h2>Old Testament</h2>${grid(d.idx.b.slice(0, nt))}`;
  $('.jump').onsubmit = e => {
    e.preventDefault(); const m = /^\s*(\d?\s*[\p{L} ]+?)\s*(\d+)?(?:\s*[:.,]\s*(\d+)(?:\s*[-–—]\s*\d+)?)?\s*$/u.exec($('#ref').value), k = s => s.toLowerCase().replace(/\s/g, '');
    const n = m && (ALIAS[k(m[1])] || k(m[1])), b = n && (d.idx.b.find(x => k(x[0]) === n || k(x[1]) === n) || d.idx.b.find(x => k(x[1]).startsWith(n)));
    if (!b) return toast('No book by that name. Try “Genesis 1” or “John 3:16”.');
    const ch = Math.min(+m[2] || 1, b[2]); goto = +m[3] || 0; location.hash = `#b-${b[0]}-${ch}`;
  };
}
let goto = 0;
// other names and short forms people type for the books; the values are the keys in index.json, in lower case
const ALIAS = Object.fromEntries('jn=jo,mk=mc,lk=lc,1jn=1jo,2jn=2jo,3jn=3jo,jas=jac,rv=apc,apocalypse=apc,php=phlp,phm=phlm,canticle=ct,canticles=ct,canticleofcanticles=ct,sg=ct,songofsolomon=ct,ecclesiasticus=sir,qoheleth=ecl,jdg=jdc,jgs=jdc,ezk=ez,isaias=is,jeremias=jr,ezechiel=ez,osee=os,abdias=abd,jonas=jon,micheas=mch,habacuc=hab,sophonias=soph,aggeus=agg,zacharias=zach,malachias=mal,tobias=tob,josue=jos,nehemias=neh,esdras=esr,1esdras=esr,2esdras=neh,1paralipomenon=1par,2paralipomenon=2par,1kgs=3rg,2kgs=4rg,1sm=1rg,2sm=2rg,3kings=3rg,4kings=4rg,1machabees=1mcc,2machabees=2mcc,1mc=1mcc,2mc=2mcc,ti=tit,wis=sap,actsoftheapostles=act,psalmi=ps'.split(',').map(x => x.split('=')));
// the Vulgate counts most psalms one lower than Hebrew and most English Bibles
const hebrew = n => n < 9 || n > 147 ? '' : n === 9 ? 'Psalms 9 and 10' : n < 113 ? `Psalm ${n + 1}` : n === 113 ? 'Psalms 114 and 115' : n < 116 ? 'part of Psalm 116' : n < 146 ? `Psalm ${n + 1}` : 'part of Psalm 147';
export function dante() {
  main.innerHTML = `<h1>Read</h1>${tabs('dante')}<p class="lead">Everything Dante wrote in Latin, with every word analysed. There is no translation here: by stage V you read it with the word notes alone. The Commedia itself is in Italian, and <a href="#t-i1">its opening lines</a> show how close that is.</p>
  <ul class="works">${DAN().map(w => `<li><a href="#b-${w.k}"><b lang="la">${esc(w.t)}</b><span>${esc(w.desc)}</span></a></li>`).join('')}</ul>
  <h2>Passages with a translation</h2><ul class="texts">${d.texts.filter(t => t.k === 'dante').map(t => `<li class="${d.isRead(t.id) ? 'had' : ''}"><a href="#t-${t.id}"><b>${esc(t.t)}</b><span>${md(t.d)}</span></a><em>${pct(d.coverage(t))}</em></li>`).join('')}</ul>`;
}
const chCover = (bk, ch) => { let k = 0, n = 0; for (const v of ch[1]) for (const q of v[3]) { if (q < 0) { n++; continue; } const l = bk.l[bk.a[q][0]]; if (isName(l)) continue; n++; if (l[2] >= 0 && d.knows(l[2])) k++; } return n ? k / n : 0; };
export async function book(id, ch, still) {
  const b = d.idx.b.find(x => x[0] === id), w = DAN().find(x => x.k === id); if (!b && !w) return bible();
  main.innerHTML = '<p class="loading">Opening the book…</p>';
  const bk = await d.book(id); if (!still()) return;
  const title = b ? b[1] : w.t, home = b ? 'bible' : 'dante', part = !b && id === 'Epi' ? 'Letter' : !b && id === 'Egl' ? 'Eclogue' : 'Chapter';
  if (bk.ch.length === 1 && ch === undefined) ch = hash(bk.ch[0][0]);
  if (ch === undefined) {
    main.innerHTML = `<p class="crumb"><a href="#${home}">${b ? 'The whole Vulgate' : 'Dante’s Latin works'}</a></p><h1${b ? '' : ' lang="la"'}>${esc(title)}</h1><p class="lead">${b ? 'Each chapter shows the share of its words you have learned. Names are not counted.' : esc(w.desc) + ' Each part shows the share of its words you have learned.'}</p>
    <ul class="chs">${bk.ch.map(c => { const v = chCover(bk, c); return `<li><a href="#b-${id}-${hash(c[0])}" style="--v:${v.toFixed(2)}"><b>${esc(c[0])}</b><span>${pct(v)}</span></a></li>`; }).join('')}</ul>`;
    return;
  }
  const i = bk.ch.findIndex(c => hash(c[0]) === ch), c = bk.ch[i]; if (!c) { location.replace('#b-' + id); return; }
  const name = b ? (id === 'Ps' ? `Psalm ${c[0]}` : `${title} ${c[0]}`) : bk.ch.length === 1 ? title : `${title}, ${part.toLowerCase()} ${c[0]}`;
  const link = k => bk.ch[k] ? `#b-${id}-${hash(bk.ch[k][0])}` : '';
  main.innerHTML = `<article class="read"><p class="crumb"><a href="#${bk.ch.length > 1 ? 'b-' + id : home}">${esc(title)}</a></p><h1${b ? '' : ' lang="la"'}>${esc(name)}</h1><p class="meta">${id === 'Ps' && hebrew(+c[0]) ? `This is ${hebrew(+c[0])} in most modern Bibles. ` : ''}You have learned ${pct(chCover(bk, c))} of its words.${b ? '' : ' Tap a word for its meaning.'}</p>
  ${tools(audio.hasVoice(), !!b, true)}<div class="reader">${c[1].map(l => lineHtml(bk, l, false)).join('')}</div>
  <div class="row">${link(i - 1) ? `<a class="btn quiet" href="${link(i - 1)}">Previous</a>` : ''}${link(i + 1) ? `<a class="btn" href="${link(i + 1)}">Next: ${esc(bk.ch[i + 1][0])}</a>` : ''}</div></article>`;
  wire(bk, c[1], null);
  if (goto) { const l = $(`.line[data-n="${goto}"]`); goto = 0; if (l) { l.classList.add('here'); setTimeout(() => l.scrollIntoView({ block: 'center' })); } }
}
