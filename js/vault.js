// The painted vault: five bays, one for each stage. Every gold star stands for a share of that stage's words.
import { ROMAN } from './ui.js';
const STAR = 'M0-9 1.9-4.6 6.4-6.4 4.6-1.9 9 0 4.6 1.9 6.4 6.4 1.9 4.6 0 9-1.9 4.6-6.4 6.4-4.6 1.9-9 0-4.6-1.9-6.4-6.4-1.9-4.6Z';
const spots = [];
for (let r = 0; r < 12; r++) for (let c = 0; c < (r % 2 ? 4 : 5); c++) spots.push([r % 2 ? 21 + c * 19.4 : 11 + c * 19.5, 104 + r * 21]);
// lit in a scattered order, the same every time
const order = spots.map((_, i) => i).sort((a, b) => ((a * 37 + 11) % 54) - ((b * 37 + 11) % 54));
export const STARS = spots.length;
export function vault(per, size, names) {
  const known = per.reduce((a, b) => a + b, 0);
  let s = '';
  for (let k = 0; k < 5; k++) {
    const x = 9 + k * 108.5, share = per[k + 1] / size[k], lit = share >= 1 ? STARS : Math.min(STARS - 1, Math.ceil(share * STARS)), gold = new Set(order.slice(0, lit));
    let rib = ''; for (let y = 58; y < 356; y += 12) rib += `<path class="${(y / 12 | 0) % 2 ? 'r1' : 'r2'}" d="M-4.5 ${y}l4.5-6 4.5 6-4.5 6z"/>`;
    s += `<g transform="translate(${x})"><path class="sky" d="M2 358V52a48 48 0 0 1 96 0v306z"/>${spots.map(([a, b], i) => `<path class="${gold.has(i) ? 'lit' : 'dim'}" d="${STAR}" transform="translate(${a} ${b}) scale(${gold.has(i) ? 0.92 : 0.7})"/>`).join('')}
      <circle class="med${share >= 1 ? ' full' : ''}" cx="50" cy="52" r="27"/><circle class="ring" cx="50" cy="52" r="32"/><text x="50" y="62">${ROMAN[k + 1]}</text>
      <path class="edge" d="M2 358V52a48 48 0 0 1 96 0v306"/>${k < 4 ? `<g transform="translate(104.2)">${rib}</g>` : ''}</g>`;
  }
  return `<svg class="vault" viewBox="4 0 552 362" role="img" aria-label="A blue vault with five bays of stars. ${known ? `${known} words learned have turned stars gold.` : 'The stars turn gold as you learn words.'}">${s}<path class="edge" d="M6 358h546"/></svg>`;
}
