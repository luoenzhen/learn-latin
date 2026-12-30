// The site as an installed app: the offline copy (sw.js), new versions, and the "On this device" part of Preferences.
// Not used when the page runs inside Claude.
import { $, toast } from './ui.js';
const able = () => !window.claude && 'serviceWorker' in navigator && window.isSecureContext;
export const installed = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
let offer = null, reg = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); offer = e; prefs(); });
addEventListener('appinstalled', () => { offer = null; prefs(); });

// A new version is taken over while the app is out of sight, has just come back, or was opened and not touched yet, and never in the middle of a session, a text or a download.
export function start(quiet) {
  if (!able()) return;
  const sw = navigator.serviceWorker, idle = () => quiet() && !loading;
  let ours = !!sw.controller, old = false, back = 0, used = false, asked = Date.now();
  const turn = () => { // phones freeze a hidden page at once, so the reload may have to wait until it is seen again
    if (!idle()) return;
    if (old) { if (document.hidden || !used || Date.now() - back < 3000) location.reload(); } else if (ours && (document.hidden || !used)) reg?.waiting?.postMessage('update');
  };
  for (const e of ['pointerdown', 'keydown', 'wheel']) addEventListener(e, () => { used = true; }, { capture: true, passive: true });
  sw.addEventListener('controllerchange', () => { if (ours) { old = true; turn(); } else { ours = true; prefs(); } });
  sw.register('sw.js', { updateViaCache: 'none' }).then(r => {
    reg = r; turn();
    r.addEventListener('updatefound', () => { const w = r.installing; w?.addEventListener('statechange', () => { if (w.state === 'installed') turn(); }); });
  }).catch(() => {}); // blocked: the site still works online
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { back = Date.now(); used = false; } turn(); if (!document.hidden && Date.now() - asked > 3600e3) { asked = Date.now(); reg?.update().catch(() => {}); } });
}
// In the installed app the recordings that today's study needs are put away as soon as there is a connection.
export async function ahead(packs) {
  if (!able() || !installed() || !navigator.onLine || navigator.connection?.saveData) return;
  const left = new Set((await missing() || []).map(x => x[0]));
  for (const f of packs.map(p => `audio/${p}.mp3`).filter(f => left.has(f)).slice(0, 5)) { try { await (await fetch(f)).arrayBuffer(); } catch { return; } }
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
    : ios ? '<p>To install the course as an app, open it in Safari, tap Share (it may be under the ••• button), then Add to Home Screen.</p>'
      : '<p>To install the course as an app, look for Install or Add to Home screen in the browser’s menu.</p>';
  const move = !installed() && ios ? '<p>On iPhone and iPad the installed app keeps its own progress. If you have already studied here, save a backup and restore it in the app.</p>' : '';
  const off = !list ? '' : list.length ? `<p>Lessons, words and reviews work without a connection. Books and recordings do too, once you have opened them.</p><div class="row"><button class="btn quiet" id="dl"${loading ? ' disabled' : ''}>${loading ? loading() : `Save everything for offline use (${mb(list)})`}</button></div>` : '<p>The whole course is saved on this device and works without a connection.</p>';
  box.innerHTML = how || move || off ? `<h2>On this device</h2>${how}${move}${off}` : '';
  const i = $('#inst'); if (i) i.onclick = async () => { const o = offer; offer = null; await o.prompt(); await o.userChoice; prefs(); };
  const b = $('#dl'); if (b && !loading) b.onclick = () => { b.disabled = true; download(list); };
}
