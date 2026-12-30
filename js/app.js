import * as store from './store.js';
import * as srs from './srs.js';
import * as audio from './audio.js';
import * as d from './data.js';
import * as study from './study.js';
import * as gram from './grammar.js';
import * as exam from './exam.js';
import * as read from './read.js';
import { vault } from './vault.js';
import * as pwa from './pwa.js';
import { $, $$, main, esc, md, head, plain, shuffle, playBtn, wordBtn, count, pct, ROMAN, toast, dlg, openDialog, sound } from './ui.js';
import { openWord, status, when } from './entry.js';
const sizes = () => [1, 2, 3, 4, 5].map(s => d.idx.start[s] - d.idx.start[s - 1]);

// ---- today
function today() {
  shownPlan = planKey();
  const p = d.plan(), t = d.tally(), newcomer = !t.n && !t.g, pic = vault(t.per, sizes()), todo = p.reviews.length + p.fresh.length + (p.lesson >= 0 ? 1 : 0), run = d.streak();
  const bits = [p.reviews.length && count(p.reviews.length, 'review'), p.lesson >= 0 && 'one grammar lesson', p.fresh.length && count(p.fresh.length, 'new word')].filter(Boolean);
  const said = bits.length > 1 ? bits.slice(0, -1).join(', ') + ' and ' + bits.at(-1) : bits[0] || '';
  const nt = d.nextText(), nl = d.nextLesson(), nd = d.nextDue();
  const head = newcomer ? `<h1>Read the Latin Bible and Dante, starting from nothing</h1><p class="lead">A few new words and one short lesson a day. Every word you learn turns part of this vault gold, and any word in any text opens a note when you tap it.</p>
    <div class="row"><button class="btn big" id="go">Start the first lesson</button><a class="btn quiet" href="#test-place">I know some Latin</a></div>`
    : todo ? `<h1>${p.done[0] + p.done[1] + p.done[3] ? 'More for today' : 'Today'}</h1><p class="lead">${said[0].toUpperCase() + said.slice(1)}, about ${count(p.minutes, 'minute')}.</p><div class="row"><button class="btn big" id="go">Start</button>${p.reviews.length && todo > p.reviews.length ? '<button class="btn quiet" id="revs">Reviews only</button>' : ''}</div>`
      : `<h1>Done for today</h1><p class="lead">${nd < Infinity ? `The next review is ${when(nd)}.` : ''} Reading is the best use of any time left.</p><div class="row">${nt ? `<a class="btn big" href="#t-${nt.id}">Read “${esc(nt.t)}”</a>` : ''}<button class="btn quiet" id="more">Learn 5 more words</button></div>`;
  main.innerHTML = `<section class="hero"><div>${head}${newcomer ? '' : `<p class="now">You have learned <b>${count(t.n, 'word')}</b>. ${t.n === 1 ? 'It makes' : 'They make'} up <b>${pct(t.bible)}</b> of the running words in the Latin Bible and <b>${pct(t.dante)}</b> in Dante’s Latin.${run > 1 ? ` You have studied ${run} days in a row.` : ''}</p>`}</div>${pic}</section>
  <section class="next"><h2>Next up</h2><ul class="texts">
    ${!store.get('prefs', 'snd') ? '<li><a href="#sounds"><b>How it sounds</b><span>Church pronunciation in ten minutes. A good place to begin.</span></a></li>' : ''}
    ${nl >= 0 ? `<li><a href="#g-${nl + 1}"><b>${esc(d.grammar[nl].t)}</b><span>Grammar lesson ${nl + 1}. ${md(d.grammar[nl].u)}</span></a></li>` : ''}
    ${nt ? `<li><a href="#t-${nt.id}"><b>${esc(nt.t)}</b><span>${md(nt.d)}</span></a><em>${pct(d.coverage(nt))} known</em></li>` : ''}</ul></section>
  <section class="road"><h2>The way there</h2><p>Names are left out of these figures. They count every other word on the page, each time it appears.</p><div class="scroll"><table><thead><tr><th scope="col">Stage</th><th scope="col">Words</th><th scope="col">Lessons</th><th scope="col">Bible you then know</th><th scope="col">Dante you then know</th></tr></thead><tbody>${[1, 2, 3, 4, 5].map(s => `<tr><th scope="row"><a href="#words" data-stage="${s}"><span class="num">${ROMAN[s]}</span>${gram.STAGES[s]}</a></th><td>${t.per[s] ? `${t.per[s]} of ` : ''}${sizes()[s - 1]}</td><td>${d.idx.gs.filter(x => x === s).length}</td><td>${pct(d.idx.cum[s - 1][0])}</td><td>${pct(d.idx.cum[s - 1][1])}</td></tr>`).join('')}</tbody></table></div></section>`;
  const go = q => { queue = q; if (location.hash === '#lesson') route(); else location.hash = '#lesson'; };
  const b = $('#go'); if (b) b.onclick = () => go(p);
  const r = $('#revs'); if (r) r.onclick = () => go({ reviews: p.reviews, fresh: [], lesson: -1 });
  const m = $('#more'); if (m) m.onclick = () => { const f = []; for (let id = 0; id < d.idx.n.length && f.length < 5; id++) if (!d.card(id)) f.push(id); if (f.length) go({ reviews: [], fresh: f, lesson: -1 }); else toast('You have started every word of the course.'); };
  $$('[data-stage]').forEach(a => { a.onclick = () => { filt = { ...filt, stage: a.dataset.stage, q: '', st: '' }; }; });
}
let queue = null;

// ---- sounds
async function sounds(still) {
  const s = await d.sounds(); if (!still()) return;
  const row = i => `<tr><td>${playBtn('snd', i, s[i][0])}</td><th scope="row" lang="la">${esc(s[i][0])}</th><td>${esc(s[i][1])}</td><td>${esc(s[i][2])}</td></tr>`;
  const t = l => `<div class="scroll"><table class="snd"><thead><tr><th><span class="vh">Listen</span></th><th scope="col">Word</th><th scope="col">Meaning</th><th scope="col">Rule</th></tr></thead><tbody>${l.map(row).join('')}</tbody></table></div>`;
  main.innerHTML = `<h1>Sounds</h1><p class="lead">Latin is read almost as it is written. This course uses church pronunciation, the one heard in chant and close to how Dante would have spoken it.</p>
  <h2>Consonants to learn</h2>${t(s.map((_, i) => i).slice(0, 18))}<h2>Vowels</h2><p>There are five, always clear and never swallowed.</p>${t(s.map((_, i) => i).slice(18))}
  <h2>Where the stress falls</h2><p>In a word of two syllables, on the first: <i lang="la">déus, páter</i>. In longer words, look at the last syllable but one. If its vowel is long or two consonants follow it, the stress is there: <i lang="la">laudáre, magíster</i>. If not, it moves back one: <i lang="la">dóminus, fília</i>.</p>
  <p>The line over a vowel, as in <i lang="la">laudāre</i>, marks a long one. Dictionary forms here carry it so that you can place the stress. Printed Bibles leave it out, and so do the texts in this course.</p>
  <h2>In a classics course</h2><p>Universities often teach the sounds of Cicero’s time instead: c is always “k”, v is “w”, and ae is “eye”. The spelling and the grammar are the same, so nothing you learn here is lost.</p>
  <h2>Try your ear</h2><div id="ear"></div>`;
  store.put('prefs', 'snd', [1, Date.now()]);
  const ear = () => { const four = shuffle(s.map((_, i) => i)).slice(0, 4), a = four[Math.floor(Math.random() * 4)];
    $('#ear').innerHTML = `<div class="big ear">${playBtn('snd', a, 'the word')}<p>Which word is this?</p></div><div class="opts">${four.map(i => `<button data-k="${i}" lang="la">${esc(s[i][0])}</button>`).join('')}</div><div class="after"></div>`;
    $('#ear .opts').onclick = e => { const b = e.target.closest('button'); if (!b || b.disabled) return; $$('#ear .opts button').forEach(x => { x.disabled = true; if (+x.dataset.k === a) x.classList.add('right'); }); if (+b.dataset.k !== a) b.classList.add('wrong'); $('#ear .after').innerHTML = `<p>${esc(s[a][2])}</p><button class="btn">Another one</button>`; $('#ear .after button').onclick = () => { ear(); $('#ear .play').click(); }; }; };
  ear();
}

// ---- words
// the unchanging part of each dictionary form: fac-, fec-, fact-
const stems = w => /noun|verb$|adjective/.test(w.l) ? plain(w.h).split(/,\s*/).map(x => x.split(' ')[0].replace(/(?:are|ere|ire|ari|iri|eri|ium|ius|um|us|is|es|ae|em|or|os|a|o|i|e)$/, '')).filter(x => x.length > 2) : [];
const fold = s => s.replace(/[ao]e/g, 'e').replace(/ph/g, 'f').replace(/h/g, '').replace(/y/g, 'i').replace(/ti(?=[aeiou])/g, 'ci').replace(/(.)\1/g, '$1');
let filt = { stage: '1', q: '', st: '', kind: '' }, shownWords = 60, keys = null;
function wordsPage() {
  const t = d.tally();
  main.innerHTML = `<h1>Words</h1><p class="lead">${count(d.words.length, 'word')}, chosen by how often they appear in the Vulgate and in Dante. You have learned ${t.n}.</p>
  <form class="filters"><label class="find">Find <input type="search" id="wq" value="${esc(filt.q)}" placeholder="Latin or English, any form" autocapitalize="off" autocomplete="off" spellcheck="false"></label>
  <label>Stage <select id="ws"><option value="">All</option>${[1, 2, 3, 4, 5].map(s => `<option value="${s}">${ROMAN[s]}. ${gram.STAGES[s]}</option>`).join('')}</select></label>
  <label>Type <select id="wk"><option value="">All</option>${['noun', 'verb', 'adjective', 'adverb', 'pronoun', 'preposition', 'conjunction', 'number'].map(k => `<option>${k}</option>`).join('')}</select></label>
  <label>Progress <select id="wt"><option value="">All</option><option value="no">Not started</option><option value="on">In review</option><option value="hard">Often forgotten</option><option value="ok">Known</option></select></label></form>
  <p id="wn" class="meta" role="status"></p><ul class="words" id="wl"></ul><button class="btn quiet" id="wm">Show more</button>${d.own().length ? `<h2>Words you added while reading</h2><ul class="words">${d.own().map(o => `<li><div><b lang="la">${esc(o.h)}</b><span>${esc(o.g)}</span></div><em>${status(o.c)}</em><button class="btn quiet small" data-rm="${esc(o.key)}">Remove</button></li>`).join('')}</ul>` : ''}`;
  $('#ws').value = filt.stage; $('#wk').value = filt.kind; $('#wt').value = filt.st;
  keys ||= d.words.map(w => [plain(w.h), plain([...(w.f || []), ...(w.x || '').split('*').filter((_, i) => i % 2)].join(' ')), w.g.toLowerCase(), stems(w)]);
  const bent = (w, q) => keys[w.id][3].some(x => q.startsWith(x) && q.length - x.length < 7);
  const draw = () => {
    const q = plain(filt.q), qe = filt.q.trim().toLowerCase(), re = qe && new RegExp('(^|[^a-z])' + qe.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    let l = d.words.filter(w => {
      if (filt.kind && !w.l.startsWith(filt.kind)) return false;
      if (!q && filt.stage && w.s !== +filt.stage) return false;
      const c = d.card(w.id); if (filt.st && !{ no: !d.started(c), on: srs.isActive(c), ok: !!c && c[0] >= srs.DONE, hard: !!c && c[4] >= 2 }[filt.st]) return false;
      return !q || keys[w.id][0].split(/[ ,;()/]+/).some(x => x.startsWith(q)) || (' ' + keys[w.id][1]).includes(' ' + q) || re.test(keys[w.id][2]);
    });
    if (q.length > 2 && !l.length) { const fq = fold(q); l = d.words.filter(w => fold(keys[w.id][0] + ' ' + keys[w.id][1]).split(/[ ,;()/]+/).includes(fq)); } // coelum, celum, charitas
    if (q.length > 3 && !l.length) l = d.words.filter(w => bent(w, q)).sort((a, b) => fit(b, q) - fit(a, q)).slice(0, 12); // a form no table holds, such as fecerunt
    if (q) l.sort((a, b) => rank(a, q, qe) - rank(b, q, qe) || a.id - b.id);
    $('#wn').textContent = l.length ? `${count(l.length, 'word')}${q ? ' in all stages' : ''}` : 'Nothing found. Rarer words can still be looked up by tapping them in the library.';
    $('#wl').innerHTML = l.slice(0, shownWords).map(w => { const c = d.card(w.id); return `<li>${wordBtn(w.id, head(w))}<button class="open" data-id="${w.id}"><b lang="la">${esc(w.h)}</b><span>${esc(w.g)}</span></button><i class="dots" data-s="${c && c[0] >= 0 ? c[0] : ''}" title="${status(c)}"><svg viewBox="-10 -10 20 20" aria-hidden="true"><path d="M0-9 1.9-4.6 6.4-6.4 4.6-1.9 9 0 4.6 1.9 6.4 6.4 1.9 4.6 0 9-1.9 4.6-6.4 6.4-4.6 1.9-9 0-4.6-1.9-6.4-6.4-1.9-4.6Z"/></svg><span class="vh">${status(c)}</span></i></li>`; }).join('');
    $('#wm').hidden = l.length <= shownWords;
  };
  const fit = (w, q) => Math.max(...keys[w.id][3].map(x => q.startsWith(x) ? x.length : 0));
  const rank = (w, q, qe) => { const h = keys[w.id][0].split(/[ ,;()/]+/); return h[0] === q ? 0 : keys[w.id][2].split(/[,;(]/).some(x => x.trim() === qe) ? 1 : h.includes(q) || keys[w.id][1].split(' ').includes(q) ? 2 : 3; };
  $('.filters').onsubmit = e => e.preventDefault();
  $('#wq').oninput = e => { filt.q = e.target.value; shownWords = 60; draw(); };
  for (const [id, k] of [['ws', 'stage'], ['wk', 'kind'], ['wt', 'st']]) $('#' + id).onchange = e => { filt[k] = e.target.value; shownWords = 60; draw(); };
  $('#wm').onclick = () => { shownWords += 100; draw(); };
  main.onclick = e => { const o = e.target.closest('.open'); if (o) return openWord(+o.dataset.id, draw); const r = e.target.closest('[data-rm]'); if (r) { const x = d.own().find(y => y.key === r.dataset.rm); d.setOwn(x, [-1, 0, 0, 0, 0, Date.now()]); r.closest('li').remove(); } };
  draw();
}

// ---- progress
function progress() {
  const t = d.tally(), now = Date.now(), m = d.dayMap(), last30 = [...Array(30)].reduce((a, _, i) => { const r = m.get(srs.dayAt(now, -i)); return r ? a.map((x, k) => x + r[k]) : a; }, [0, 0, 0, 0, 0]);
  const ahead = Array(14).fill(0), add = c => { if (srs.isActive(c)) { const k = Math.max(0, Math.round((srs.dayStart(Math.max(now, c[1] * 1000)) - srs.dayStart(now)) / 86400)); if (k < 14) ahead[k]++; } };
  for (let id = 0; id < d.words.length; id++) add(d.card(id)); d.idx.gs.forEach((_, i) => add(d.gcard(i))); d.own().forEach(o => add(o.c));
  const top = Math.max(1, ...ahead), names = i => i === 0 ? 'Today' : new Date(now + i * 864e5).toLocaleDateString('en', { weekday: 'short' });
  const weeks = 16, wd = (new Date(srs.dayStart(now) * 1000).getDay() + 6) % 7, cells = []; for (let i = weeks * 7 - 1 - (6 - wd); i >= 0; i--) { const k = srs.dayAt(now, -i), r = m.get(k), n = r ? r[0] + r[1] + r[3] * 5 : 0; cells.push(`<i class="l${n ? n < 15 ? 1 : n < 50 ? 2 : 3 : 0}" title="${k}: ${r ? `${r[0]} new, ${r[1]} reviews` : 'no study'}"></i>`); }
  const read_ = d.texts.filter(x => d.isRead(x.id)).length, test = k => { const r = store.get('tests', k); return r?.[1] ? r : null; };
  main.innerHTML = `<h1>Progress</h1><section class="hero small"><div><p class="lead">You have learned <b>${count(t.n, 'word')}</b> and <b>${count(t.g, 'grammar lesson')}</b>, and read <b>${count(read_, 'passage')}</b>.</p>
  <dl class="facts"><div><dt>Of the Latin Bible</dt><dd>${pct(t.bible)}</dd></div><div><dt>Of Dante’s Latin</dt><dd>${pct(t.dante)}</dd></div><div><dt>Days in a row</dt><dd>${d.streak()}</dd></div><div><dt>Remembered, last 30 days</dt><dd>${last30[1] ? pct(last30[2] / last30[1]) : 'No reviews yet'}</dd></div></dl></div>${vault(t.per, sizes())}</section>
  <h2>Stages and tests</h2><p>A test has twenty questions, new each time. Sixteen right answers pass.</p><ul class="tests">${[1, 2, 3, 4, 5].map(s => { const r = test('s' + s); return `<li><span class="num">${ROMAN[s]}</span><div><b>${gram.STAGES[s]}</b><span>${t.per[s]} of ${sizes()[s - 1]} words</span><progress max="${sizes()[s - 1]}" value="${t.per[s]}" aria-label="Stage ${ROMAN[s]}"></progress></div><em class="${r?.[0] >= 16 ? 'ok' : ''}">${r ? `Best ${r[0]} of 20` : ''}</em><a class="btn quiet small" href="#test-${s}">Take the test</a></li>`; }).join('')}</ul><p><a class="arrow" href="#test-place">Placement test: find out where to start</a></p>
  <h2>Reviews in the next two weeks</h2><ol class="bars">${ahead.map((n, i) => `<li><b>${n || ''}</b><i style="height:${n ? Math.max(3, n / top * 100) : 0}%"></i><span>${names(i)}</span></li>`).join('')}</ol>
  <h2>Days you studied</h2><div class="cal" role="img" aria-label="${m.size} days of study so far">${cells.join('')}</div>
  <h2>How well the words sit</h2><p>Each right answer moves a word one step on. After the last step it counts as known.</p><ol class="steps">${t.box.map((n, i) => `<li><span>${i === 9 ? 'Known' : srs.LABEL[i]}</span><i style="width:${t.n ? n / Math.max(...t.box) * 100 : 0}%"></i><b>${n}</b></li>`).join('')}</ol>`;
}

// ---- preferences
function prefs() {
  const sel = (id, label, list, val, hint = '') => `<label class="pref"><span><b>${label}</b>${hint ? `<small>${hint}</small>` : ''}</span><select id="${id}">${list.map(([v, t]) => `<option value="${v}"${+v === +val ? ' selected' : ''}>${t}</option>`).join('')}</select></label>`;
  main.innerHTML = `<h1>Preferences</h1>
  ${sel('perDay', 'New words a day', [[0, 'None'], [5, '5'], [10, '10'], [15, '15'], [20, '20'], [30, '30']], d.pref('perDay', 10), `At this pace the course takes ${pace()}.`)}
  ${sel('perGram', 'Grammar lessons a day', [[0, 'None'], [1, '1'], [2, '2'], [3, '3']], d.pref('perGram', 1))}
  ${sel('speed', 'Speed of the voice', [[0.7, 'Slow'], [0.85, 'A little slower'], [1, 'Normal'], [1.15, 'Faster']], d.pref('speed', 1))}
  ${sel('auto', 'Play words by themselves', [[1, 'Yes'], [0, 'No']], d.pref('auto', 1))}
  ${sel('type', 'Ask me to type words I know well', [[1, 'Yes'], [0, 'No']], d.pref('type', 1))}
  <h2>Your progress</h2><p id="where"></p><div class="row"><button class="btn quiet" id="exp">Save a backup</button><label class="btn quiet">Restore a backup<input type="file" id="imp" accept=".json,application/json" class="vh"></label><button class="btn quiet danger" id="reset">Start over</button></div>
  <div id="device"></div>
  <h2>About</h2><p><a class="arrow" href="#sources">Where the texts, translations and voice come from</a></p>`;
  $$('.pref select').forEach(s => { s.onchange = () => { d.setPref(s.id, +s.value); if (s.id === 'speed') { audio.opts.speed = +s.value; sound(() => audio.word(13)); } if (s.id === 'perDay') $('.pref small').textContent = `At this pace the course takes ${pace()}.`; }; });
  syncText(); pwa.prefs();
  $('#exp').onclick = async () => {
    const data = store.exportAll(), name = `latin-from-zero-${srs.dayKey(Date.now())}.json`;
    if (window.claude?.use) { try { const dl = await claude.use('downloads'); if (dl) { await dl.save({ filename: name, data }); return; } } catch { return toast('The backup was not saved.'); } }
    else { // a plain website: an ordinary download, or the share sheet in an installed app on a phone, where downloads can go nowhere
      const file = new File([data], name, { type: 'application/json' });
      if (pwa.installed() && matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return; } catch (e) { if (e.name === 'AbortError') return; } }
      const link = document.createElement('a'); link.href = URL.createObjectURL(new Blob([data], { type: 'application/json' })); link.download = name;
      link.click(); setTimeout(() => URL.revokeObjectURL(link.href), 10000); return;
    }
    openDialog(`<h2>Backup</h2><p>Copy this text and keep it in a file ending in .json.</p><textarea readonly rows="8" aria-label="Backup text">${esc(data)}</textarea><div class="row"><button class="btn" id="cp">Copy</button><button class="btn quiet" data-close>Close</button></div>`, 'Backup');
    dlg.onclick = null; $('#cp').onclick = async () => { try { await navigator.clipboard.writeText(data); toast('Copied.'); } catch { $('textarea', dlg).select(); toast('Press copy on your keyboard.'); } };
  };
  $('#imp').onchange = async e => { try { const n = store.importAll(await e.target.files[0].text()); applyPrefs(); toast(`Restored ${count(n, 'entry', 'entries')}.`); } catch { toast('That file is not a backup of this course. Nothing changed.'); } e.target.value = ''; };
  $('#reset').onclick = () => {
    openDialog('<h2>Start over?</h2><p>This clears every word, lesson, reading and test on all your devices. Save a backup first if you may want it back.</p><div class="row"><button class="btn danger" id="yes">Clear everything</button><button class="btn quiet" data-close>Keep my progress</button></div>', 'Start over');
    dlg.onclick = null; $('#yes').onclick = () => {
      const now = Date.now();
      for (const doc of store.docIds()) { if (doc === 'prefs') continue; for (const k of Object.keys(store.all(doc))) { if (/^[wg]\d+$/.test(doc)) store.put(doc, k, [-1, 0, 0, 0, 0, now]); else if (doc === 'own') { const r = store.get(doc, k); store.put(doc, k, [-1, 0, 0, 0, 0, r[5], r[6], now]); } else if (doc === 'days') store.put(doc, k, [0, 0, 0, 0, 0, now]); else store.put(doc, k, [0, 0, now]); } }
      store.put('prefs', 'resetAt', [now, now]); dlg.close(); toast('Cleared. You are back at the beginning.'); location.hash = '#today';
    };
  };
}
function pace() { const n = d.pref('perDay', 10), left = d.words.filter(w => !d.started(d.card(w.id))).length; if (!left) return 'no more time: every word is started'; if (!n) return 'as long as you like'; const days = Math.ceil(left / n); return days < 60 ? `about ${days} more days` : `about ${Math.round(days / 30.4)} more months`; }
function applyPrefs() { audio.opts.speed = d.pref('speed', 1); }

function sources() {
  main.innerHTML = `<article class="lesson"><h1>Sources</h1><p class="lead">What this course is built from, and how far to trust it.</p>
  <h2>Texts</h2><p>The Bible is the Clementine Vulgate from the <a href="https://vulsearch.sourceforge.net/" target="_blank" rel="noopener">Clementine Text Project</a>. The English is the Douay-Rheims version in Bishop Challoner’s revision, taken from <a href="https://www.gutenberg.org/ebooks/8300" target="_blank" rel="noopener">Project Gutenberg</a>. Both are in the public domain. The English was made in the eighteenth century from an older printing of the Vulgate, so now and then a verse does not match the Latin word for word.</p><p>Dante’s Latin works come from <a href="https://github.com/UniversalDependencies/UD_Latin-UDante" target="_blank" rel="noopener">UDante</a>, and part of the New Testament analysis from <a href="https://github.com/UniversalDependencies/UD_Latin-PROIEL" target="_blank" rel="noopener">PROIEL</a>. Both are shared under <a href="https://creativecommons.org/licenses/by-nc-sa/3.0/" target="_blank" rel="noopener">CC BY-NC-SA 3.0</a>: free to share and change with credit, not for sale, and under the same terms.</p>
  <h2>Word notes</h2><p>In Dante and in much of the New Testament, scholars parsed each word by hand, and the note says so. Elsewhere a program trained on their work chose the parsing. On sample pages it found the right dictionary word about 99 times in 100 and the right form about 94 times in 100, though those pages were of the same kind it learned from, so expect somewhat more slips in the Old Testament.</p><p>Meanings of rarer words come from Whitaker’s Words. Claude corrected about 1,900 that did not fit the Bible and wrote those that were missing. Vowel lengths come from the data of <a href="https://github.com/Alatius/latin-macronizer" target="_blank" rel="noopener">latin-macronizer</a> (GPL 3).</p>
  <h2>Lessons and translations</h2><p>The grammar lessons, the easy readings, the meanings of the course words and the translations of Dante, example sentences included, were written by Claude for this course. No Latin teacher has checked them.</p>
  <h2>Voice</h2><p>The recordings are made with a synthetic Italian voice, Paola from the <a href="https://github.com/rhasspy/piper" target="_blank" rel="noopener">Piper</a> project, following the rules of church pronunciation. The whole Vulgate and Dante’s complete works are read by your device’s Italian voice instead, if it has one.</p></article>`;
}

// ---- sync, routes
function syncText() {
  const s = store.sync, t = s.blocked ? 'Not being saved' : { local: '', connecting: '', saving: 'Saving', synced: 'Saved', error: 'Saved on this device' }[s.state]; $('#sync').textContent = t || '';
  const w = $('#where'); if (w) w.textContent = s.blocked ? 'This browser does not let the page store anything, so progress is lost when you close it. Save a backup before you go.' : s.state === 'synced' || s.state === 'saving' ? 'Your progress is saved to your account and follows you to your other devices. Only you can see it.' : `Your progress is saved in this ${pwa.installed() ? 'app' : 'browser'}.` + (s.state === 'error' ? ' It could not reach your account just now and will try again.' : window.claude?.use ? '' : ' To move it to another device, save a backup here and restore it there.');
}
let turn = 0, busy = false;
const TITLES = { today: 'Today', sounds: 'Sounds', words: 'Words', grammar: 'Grammar', read: 'Read', bible: 'The Vulgate', dante: 'Dante', progress: 'Progress', prefs: 'Preferences', sources: 'Sources', lesson: 'Study', test: 'Test' };
async function route() {
  const h = location.hash.slice(1) || 'today', [a, b, ...c] = h.split('-'), me = ++turn, still = () => me === turn;
  if (h === 'main' || !d.idx) return;
  study.leave(); read.silence(); read.closeGloss(); if (dlg.open) dlg.close(); dlg.onclick = null; main.onclick = null; busy = a === 'lesson' || a === 'test';
  document.body.dataset.page = a;
  const top = { g: 'grammar', t: 'read', b: 'read', bible: 'read', dante: 'read', test: 'progress', lesson: 'today' }[a] || a;
  $$('#nav a, .gear').forEach(x => { if (x.hash === '#' + top) x.setAttribute('aria-current', 'page'); else x.removeAttribute('aria-current'); });
  scrollTo(0, 0);
  try {
    if (a === 'sounds') await sounds(still); else if (a === 'words') wordsPage(); else if (a === 'grammar') gram.list(); else if (a === 'g') gram.page(+b);
    else if (a === 'read') read.list(); else if (a === 't') await read.text(b, still); else if (a === 'bible') read.bible(); else if (a === 'dante') read.dante(); else if (a === 'b') await read.book(b, c.length ? c.join('-') : undefined, still);
    else if (a === 'progress') progress(); else if (a === 'prefs') prefs(); else if (a === 'sources') sources(); else if (a === 'test') b === 'place' ? exam.place() : exam.stage(+b);
    else if (a === 'lesson') { const p = queue || d.plan(); queue = null; if (p.reviews.length + p.fresh.length + (p.lesson >= 0 ? 1 : 0)) study.begin(p); else { busy = false; location.replace('#today'); } }
    else today();
  } catch (e) { if (!still()) return; console.error(e); main.innerHTML = '<p class="loading">This page could not be loaded. Check your connection.</p><button class="btn">Try again</button>'; $('button', main).onclick = route; }
  document.title = (TITLES[a] ? TITLES[a] + ', ' : '') + 'Latin from zero';
}
addEventListener('hashchange', route);
$('#skip').onclick = e => { e.preventDefault(); main.focus(); };
store.onChange(why => {
  if (why === 'blocked') toast('This browser does not let the page save your progress. Use a backup in Preferences.');
  if (why === 'sync' || why === 'blocked') syncText();
  if (why === 'remote' && d.idx) { applyPrefs(); if (!busy && ['today', 'progress'].includes(document.body.dataset.page) && !dlg.open) route(); }
});
// a page left open overnight, or until a review falls due, brings itself up to date
let shownPlan = '';
const planKey = () => { const p = d.plan(); return [srs.dayKey(Date.now()), p.reviews.length, p.fresh.length, p.lesson, when(d.nextDue())].join(); };
function refresh() { if (!d.idx || busy || document.hidden || dlg.open || document.body.dataset.page !== 'today' || planKey() === shownPlan) return; today(); }
setInterval(refresh, 20000); document.addEventListener('visibilitychange', refresh);
function ahead() { // recordings for the next lesson, text and words
  const p = d.plan(), nt = d.nextText(), nl = d.nextLesson(), of = id => 'w' + Math.floor(id / 100);
  const list = [...p.fresh.map(of), ...p.reviews.filter(r => r.t === 'w').map(r => of(r.id)), nl >= 0 && 'g' + Math.floor(nl / 10), nt && 't-' + nt.id].filter(Boolean);
  pwa.ahead([...new Set(list)]);
}
async function open() {
  try { await d.boot(); } catch (e) { console.error(e); main.innerHTML = '<p class="loading">The course could not be loaded. Check your connection.</p><button class="btn">Try again</button>'; $('button', main).onclick = open; return; }
  applyPrefs(); route(); store.connect(); pwa.start(() => !busy && !dlg.open && !['t', 'b', 'g'].includes(document.body.dataset.page)); setTimeout(ahead, 5000);
}
open();
