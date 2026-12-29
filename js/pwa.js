// The site as an installed app: the offline copy (sw.js), new versions, and the "On this device" part of Preferences.
// Not used when the page runs inside Claude.
import { $, toast } from './ui.js';
const able = () => !window.claude && 'serviceWorker' in navigator && window.isSecureContext;
export const installed = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
let offer = null, reg = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); offer = e; prefs(); });
addEventListener('appinstalled', () => { offer = null; prefs(); });

// A new version is taken over while the app is out of sight, and never in the middle of a session or a text.
export function start(quiet) {
  if (!able()) return;
  const swap = () => { if (document.hidden && quiet()) reg?.waiting?.postMessage('update'); };
  let ours = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (ours) { if (document.hidden && quiet()) location.reload(); } else { ours = true; prefs(); } });
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(r => { reg = r; }).catch(() => {}); // blocked: the site still works online
  let asked = Date.now();
  document.addEventListener('visibilitychange', () => { swap(); if (!document.hidden && Date.now() - asked > 3600e3) { asked = Date.now(); reg?.update().catch(() => {}); } });
}

const missing = () => new Promise(done => {
  const sw = navigator.serviceWorker.controller; if (!sw) return done(null);
  const c = new MessageChannel(); c.port1.onmessage = e => done(e.data); sw.postMessage('missing', [c.port2]); setTimeout(() => done(null), 5000);
});
const mb = list => Math.max(1, Math.round(list.reduce((a, x) => a + x[1], 0) / 1e6)) + ' MB';
let loading = null; // what a running download has reached, so that it survives leaving the page
async function download(list) {
  const all = list.length; let done = 0, failed = 0; const queue = [...list];
  loading = () => `Saving, ${Math.round((done + failed) / all * 100)}%`;
  await Promise.all([1, 2, 3, 4].map(async () => { for (let x; (x = queue.shift());) { try { const r = await fetch(x[0]); if (!r.ok) throw 0; await r.arrayBuffer(); done++; } catch { failed++; if (failed > 5) queue.length = 0; } const b = $('#dl'); if (b) b.textContent = loading(); } }));
  loading = null; const left = await missing();
  toast(left?.length ? 'Not everything could be saved. Check your connection and the free space on this device, then try again.' : 'The whole course is saved on this device.');
  prefs();
}
export async function prefs() {
  const box = $('#device'); if (!box || !able()) return;
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const list = await missing(); if (!box.isConnected) return;
  const how = installed() ? '' : offer ? '<p>Install the course to open it from its own icon.</p><div class="row"><button class="btn" id="inst">Install</button></div>'
    : ios ? '<p>To install the course as an app, tap Share in Safari, then Add to Home Screen.</p>'
      : '<p>To install the course as an app, look for Install or Add to Home screen in the browser’s menu.</p>';
  const move = !installed() && ios ? '<p>On iPhone and iPad the installed app keeps its own progress. If you have already studied here, save a backup and restore it in the app.</p>' : '';
  const off = !list ? '' : list.length ? `<p>Lessons, words and reviews work without a connection. Books and recordings do too, once you have opened them.</p><div class="row"><button class="btn quiet" id="dl"${loading ? ' disabled' : ''}>${loading ? loading() : `Save everything for offline use (${mb(list)})`}</button></div>` : '<p>The whole course is saved on this device and works without a connection.</p>';
  box.innerHTML = how || move || off ? `<h2>On this device</h2>${how}${move}${off}` : '';
  const i = $('#inst'); if (i) i.onclick = async () => { const o = offer; offer = null; await o.prompt(); await o.userChoice; prefs(); };
  const b = $('#dl'); if (b && !loading) b.onclick = () => { b.disabled = true; download(list); };
}
