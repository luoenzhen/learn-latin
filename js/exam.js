// Tests are drawn fresh each time from the words and questions of a stage.
import * as d from './data.js';
import * as store from './store.js';
import { $, $$, main, esc, md, shuffle, count, ROMAN, toast } from './ui.js';
import { STAGES } from './grammar.js';
const take = (a, n) => shuffle(a).slice(0, n);
function wordQ(w, back) { const list = shuffle([w, ...d.decoys(w, 3)]); return { ask: back ? esc(w.g) : `<i lang="la">${esc(w.h.split(',')[0])}</i>`, cue: back ? 'Which is the Latin word?' : 'What does it mean?', opts: list.map(x => back ? `<i lang="la">${esc(x.h.split(',')[0])}</i>` : esc(x.g)), a: list.indexOf(w) }; }
function gramQ(i) { const g = d.grammar[i], q = g.q[Math.floor(Math.random() * g.q.length)], o = shuffle([0, 1, 2]); return { cue: g.t, ask: md(q[0]), opts: o.map(k => md(q[1][k])), a: o.indexOf(q[2]), why: q[3] }; }
function draw(s, nw, ng) {
  const ws = take(d.words.filter(w => w.s === s), nw).map((w, i) => ({ ...wordQ(w, i % 3 === 2), s })), gs = take(d.idx.gs.map((x, i) => x === s ? i : -1).filter(i => i >= 0), ng).map(i => ({ ...gramQ(i), s }));
  return [...ws, ...gs];
}
function run(title, qs, total, onAnswer, done) {
  let i = 0;
  const show = () => {
    const q = qs[i];
    main.innerHTML = `<section class="study"><header><progress max="${total()}" value="${i}" aria-label="Test progress"></progress><span>Question ${i + 1}</span><a class="btn quiet small" href="#progress">Stop</a></header><div class="cardbox"><p class="cue">${esc(q.cue)}</p><div class="big"><h1 class="ask">${q.ask}</h1></div><div class="opts">${q.opts.map((o, k) => `<button data-k="${k}">${o}</button>`).join('')}</div><button class="link" data-k="-1">I don’t know</button></div></section>`;
    scrollTo(0, 0);
    main.querySelector('.cardbox').onclick = e => { const b = e.target.closest('[data-k]'); if (!b) return; q.got = +b.dataset.k; q.ok = q.got === q.a; onAnswer?.(q); i++; if (i < qs.length) show(); else done(); };
  };
  show();
}
const review = qs => { const bad = qs.filter(q => !q.ok); return bad.length ? `<h2>What to look at again</h2><ul class="missed">${bad.map(q => `<li><b>${q.ask}</b><span>${q.opts[q.a]}</span></li>`).join('')}</ul>` : ''; };
export function stage(s) {
  if (!(s >= 1 && s <= 5)) return place();
  const qs = shuffle(draw(s, 14, 6));
  run('', qs, () => 20, null, () => {
    const n = qs.filter(q => q.ok).length, pass = n >= 16;
    store.put('tests', 's' + s, [Math.max(n, store.get('tests', 's' + s)?.[0] || 0), 20, Date.now()]);
    const left = d.words.filter(w => w.s === s && !d.knows(w.id)).length;
    main.innerHTML = `<section class="study done"><h1>${n} of 20</h1><p class="lead">${pass ? `You passed stage ${ROMAN[s]}, ${STAGES[s]}.` : `Sixteen right answers pass stage ${ROMAN[s]}. Keep going with the reviews and try again.`}</p>
    ${pass && left ? `<p>${count(left, 'word')} of this stage are not in your reviews yet. You can take them as known: they come back a few at a time over the next two months.</p>` : ''}
    <div class="row">${pass && left ? '<button class="btn" id="mark">Take the stage as known</button>' : ''}<a class="btn quiet" href="#progress">Back to progress</a></div>${review(qs)}</section>`;
    const m = $('#mark'); if (m) m.onclick = () => { d.markStage(s); toast(`Stage ${ROMAN[s]} is marked as known.`); location.hash = '#today'; };
  });
}
export function place() {
  const qs = draw(1, 4, 2); let s = 1;
  run('', qs, () => 30, q => { // six questions a stage; it ends at the first stage with fewer than five right
    const mine = qs.filter(x => x.s === s);
    if (mine.every(x => 'ok' in x) && s < 5 && mine.filter(x => x.ok).length >= 5) qs.push(...draw(++s, 4, 2));
  }, () => {
    const ok = [1, 2, 3, 4, 5].map(k => qs.filter(q => q.s === k && q.ok).length >= 5); let start = ok.indexOf(false) + 1 || 6;
    store.put('tests', 'place', [Math.min(start, 5), 5, Date.now()]);
    main.innerHTML = `<section class="study done"><h1>${start > 5 ? 'You can read already' : `Start at stage ${ROMAN[start]}`}</h1><p class="lead">${start === 1 ? 'Begin with the first lesson. The words you already know will go quickly.' : `You were at home in ${start > 5 ? 'all five stages' : start === 2 ? 'stage I' : `stages I to ${ROMAN[start - 1]}`}.`}</p>
    ${start > 1 ? '<p>If you skip ahead, the earlier words count as known and come back a few at a time over the next two months, so gaps still show up.</p>' : ''}
    <div class="row">${start > 1 ? `<button class="btn" id="skipto">Skip to ${start > 5 ? 'the library' : 'stage ' + ROMAN[start]}</button><a class="btn quiet" href="#today">Start from the beginning</a>` : '<a class="btn" href="#today">Go to today</a>'}</div>${review(qs)}</section>`;
    const b = $('#skipto'); if (b) b.onclick = () => { for (let k = 1; k < start; k++) d.markStage(k); location.hash = start > 5 ? '#read' : '#today'; };
  });
}
