import * as d from './data.js';
import * as srs from './srs.js';
import { $, $$, main, esc, md, playBtn, shuffle, toast, ROMAN } from './ui.js';
import { status } from './entry.js';
export const STAGES = ['', 'First sentences', 'Bible stories', 'The Gospels and histories', 'Psalms, prophets and letters', 'Dante'];
const table = rows => `<div class="scroll"><table class="para"><thead><tr>${rows[0].map(c => `<th scope="col">${md(c)}</th>`).join('')}</tr></thead><tbody>${rows.slice(1).map(r => `<tr>${r.map((c, i) => i ? `<td lang="la">${cell(c)}</td>` : `<th scope="row">${cell(c)}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const cell = c => esc(c).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\*(.+?)\*/g, '<b>$1</b>');
export function clipOf(i, k) { let n = 0; for (let j = i - i % 10; j < i; j++) n += d.grammar[j].e.length; return ['g' + Math.floor(i / 10), n + k]; }
export function lessonBody(i) {
  const g = d.grammar[i];
  return `<h1>${esc(g.t)}</h1><p class="lead">${md(g.u)}</p>${g.b.map(b => typeof b === 'string' ? `<p>${md(b)}</p>` : table(b)).join('')}
  <h2>Examples</h2><ul class="egs">${g.e.map((e, k) => { const [p, n] = clipOf(i, k); return `<li>${playBtn(p, n, e[0])}<div><p lang="la">${esc(e[0])}</p><p>${esc(e[1])}</p>${e[2] ? `<small>${esc(e[2])}</small>` : ''}</div></li>`; }).join('')}</ul>`;
}
export function list() {
  const next = d.nextLesson();
  main.innerHTML = `<h1>Grammar</h1><p class="lead">Sixty-one short lessons, from the first case endings to Dante’s longest sentences. Each has examples to hear and three questions.</p>
  <p><a class="arrow" href="#sounds">How church Latin is pronounced</a></p>
  ${[1, 2, 3, 4, 5].map(s => `<section class="stage"><h2><span class="num">${ROMAN[s]}</span>${STAGES[s]}</h2><ol class="lessons" start="${d.idx.gs.indexOf(s) + 1}">${d.grammar.map((g, i) => g.s === s ? `<li class="${d.started(d.gcard(i)) ? 'had' : ''}${i === next ? ' next' : ''}"><a href="#g-${i + 1}"><b>${esc(g.t)}</b><span>${md(g.u).replace(/<\/?i[^>]*>/g, '')}</span></a>${i === next ? '<em>Next</em>' : d.started(d.gcard(i)) ? '<em class="ok">Learned</em>' : ''}</li>` : '').join('')}</ol></section>`).join('')}`;
}
export function page(n) {
  const i = n - 1, g = d.grammar[i]; if (!g) return list();
  const draw = () => {
    const c = d.gcard(i);
    main.innerHTML = `<article class="lesson"><p class="crumb"><a href="#grammar">Grammar</a>, stage ${ROMAN[g.s]}, lesson ${n}</p>${lessonBody(i)}
    <h2>Check yourself</h2><div id="quiz">${g.q.map((q, k) => `<fieldset data-q="${k}"><legend>${md(q[0])}</legend><div class="opts">${q[1].map((o, j) => `<button data-k="${j}">${md(o)}</button>`).join('')}</div><p class="why" role="status" hidden></p></fieldset>`).join('')}</div>
    <p class="meta">${status(c)}.</p><div class="row">${d.started(c) ? '' : '<button class="btn" data-add>Mark as learned</button>'}${i ? `<a class="btn quiet" href="#g-${n - 1}">Previous lesson</a>` : ''}${d.grammar[n] ? `<a class="btn quiet" href="#g-${n + 1}">Next lesson</a>` : ''}</div></article>`;
    const add = $('[data-add]'); if (add) add.onclick = () => { learn(); draw(); $('.meta').scrollIntoView({ block: 'center' }); };
    let left = g.q.length;
    $('#quiz').onclick = e => {
      const b = e.target.closest('button'); if (!b || b.disabled) return;
      const f = b.closest('fieldset'), q = g.q[f.dataset.q], ok = +b.dataset.k === q[2], why = $('.why', f);
      $$('button', f).forEach((x, k) => { x.disabled = true; if (k === q[2]) x.classList.add('right'); }); if (!ok) b.classList.add('wrong');
      why.innerHTML = `${ok ? 'Right.' : 'Not this time.'} ${md(q[3] || '')}`; why.hidden = false;
      if (!--left && !d.started(d.gcard(i))) { learn(); $('.meta').textContent = status(d.gcard(i)) + '.'; $('[data-add]')?.remove(); }
    };
  };
  const learn = () => { d.setG(i, srs.learn(Date.now())); d.log(3); toast('Lesson learned. It will come back in your reviews.'); };
  draw();
}
