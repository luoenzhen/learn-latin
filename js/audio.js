// Recordings are bundled: audio/<pack>.mp3 holds many clips end to end, data/audio.json their byte lengths.
// Texts of the library that were not recorded are read by the device's Italian voice, when it has one.
import { stretch } from './stretch.js';
export const opts = { speed: 1 };
let ctx = null, lens = null, ready = null;
const packs = new Map(), clips = new Map();
let voice = null;
const synth = window.speechSynthesis;
function pick() {
  const v = (synth?.getVoices?.() || []).filter(v => /^it/i.test(v.lang));
  voice = v.find(v => /natural|premium|enhanced|google|alice|federica/i.test(v.name)) || v[0] || null;
}
if (synth) { pick(); synth.addEventListener?.('voiceschanged', () => { pick(); dispatchEvent(new Event('voice')); }); }
export const hasVoice = () => !!voice;

const load = (url, kind) => fetch(url, fresh).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r[kind](); });
export const loadIndex = () => ready ||= load('data/audio.json', 'json').then(x => (lens = x)).catch(e => { ready = null; throw e; });
// after an update of the course a browser may still hold an older list or an older pack: then the sizes disagree and both are fetched anew
let fresh = {};
const size = name => lens[name].reduce((a, b) => a + b, 0), check = (name, n) => { if (n !== size(name)) throw new Error('stale'); };
const span = (list, i) => { let at = 0; for (let k = 0; k < i; k++) at += list[k]; return [at, list[i]]; };
function pack(name) {
  if (!packs.has(name)) {
    packs.set(name, load(`audio/${name}.mp3`, 'arrayBuffer').then(b => { check(name, b.byteLength); return b; }).catch(e => { packs.delete(name); throw e; }));
    if (packs.size > 24) packs.delete(packs.keys().next().value);
  }
  return packs.get(name);
}
// a word is a few KB of a much larger file, so only its own bytes are asked for
async function part(name, from, bytes) {
  const r = await fetch(`audio/${name}.mp3`, { ...fresh, headers: { Range: `bytes=${from}-${from + bytes - 1}` } });
  const range = r.headers.get('content-range') || '';
  if (r.status === 206 && range.startsWith(`bytes ${from}-`)) { const total = +range.split('/')[1]; if (total) check(name, total); const b = await r.arrayBuffer(); if (b.byteLength === bytes) return b; }
  else if (r.status === 200) { const b = await r.arrayBuffer(); check(name, b.byteLength); packs.set(name, Promise.resolve(b)); return b.slice(from, from + bytes); }
  return (await pack(name)).slice(from, from + bytes);
}
async function clip(name, i) {
  const [from, bytes] = span(lens[name], i);
  if (packs.has(name) || !/^[wg]\d/.test(name)) return (await pack(name)).slice(from, from + bytes);
  const key = name + ':' + from;
  if (!clips.has(key)) {
    clips.set(key, part(name, from, bytes).catch(e => { clips.delete(key); throw e; }));
    if (clips.size > 80) clips.delete(clips.keys().next().value);
  }
  return (await clips.get(key)).slice(0); // decoding empties the buffer it is given
}
async function again(e, name, i) {
  if (e.message !== 'stale') throw e;
  fresh = { cache: 'reload' }; ready = null; packs.clear(); clips.clear();
  try { await loadIndex(); return await clip(name, i); } finally { fresh = {}; }
}
// Sound goes through a media element: Web Audio alone is silent on an iPhone whose side switch is on mute.
let el = null, freed = false, webOnly = false, url = '', node = null, ticket = 0, finish = () => {}, ended = Promise.resolve(false);
function wav(x, sr, gain) {
  const v = new DataView(new ArrayBuffer(44 + x.length * 2)), t = (at, s) => { for (let i = 0; i < 4; i++) v.setUint8(at + i, s.charCodeAt(i)); };
  t(0, 'RIFF'); v.setUint32(4, 36 + x.length * 2, true); t(8, 'WAVE'); t(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, sr, true); v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); t(36, 'data'); v.setUint32(40, x.length * 2, true);
  for (let i = 0; i < x.length; i++) v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, x[i] * gain)) * 32767, true);
  return URL.createObjectURL(new Blob([v.buffer], { type: 'audio/wav' }));
}
export function unlock() { // called on every tap: phones only allow sound that a tap has started
  ctx ||= new (window.AudioContext || window.webkitAudioContext)();
  if (ctx.state !== 'running') ctx.resume()?.catch?.(() => {});
  try { if (navigator.audioSession && navigator.audioSession.type !== 'playback') navigator.audioSession.type = 'playback'; } catch { /* older Safari */ }
  if (freed || webOnly || (el && !el.paused)) return;
  if (!el) { el = new Audio(); el.setAttribute('playsinline', ''); el.preload = 'auto'; }
  el.src = url = wav(new Float32Array(1200), 24000, 1); // a moment of silence lets this element play later, after a download
  el.play().then(() => { freed = true; }).catch(() => {});
}
const decode = bytes => new Promise((ok, no) => { ctx.decodeAudioData(bytes, ok, no)?.catch?.(() => {}); });
async function throughElement(x, sr, gain, t) { // true = playing, false = overtaken, null = this browser refused
  if (webOnly || !el) return null;
  const old = url, done = new Promise(r => { finish = r; }), mine = finish; ended = done;
  el.onended = () => mine(t === ticket);
  el.src = url = wav(x, sr, gain); if (old) URL.revokeObjectURL(old);
  try { await el.play(); freed = true; return t === ticket; } catch (e) {
    if (t !== ticket) { mine(false); return false; }
    if (e.name === 'NotSupportedError') webOnly = true;
    return null;
  }
}
export function stop() { ++ticket; synth?.cancel(); finish(false); if (el && freed) el.pause(); try { node?.stop(); } catch { /* already ended */ } }
let last = { key: '', buf: null };
// Plays one clip. `through` waits for its end: true, or false if something else cut it off.
export async function play(name, i, through) {
  const t = ++ticket;
  unlock();
  await loadIndex();
  if (t !== ticket) return false;
  if (!lens[name]?.[i]) throw new Error('no recording');
  const key = [name, i, opts.speed].join();
  let buf = last.key === key ? last.buf : null;
  if (!buf) {
    const raw = await decode(await clip(name, i).catch(e => again(e, name, i)));
    if (t !== ticket) return false;
    buf = await stretch(ctx, raw, opts.speed); last = { key, buf };
  }
  if (t !== ticket) return false;
  try { node?.stop(); } catch { /* already ended */ }
  synth?.cancel(); finish(false);
  const x = buf.getChannelData(0); let peak = 0;
  for (let k = 0; k < x.length; k += 3) peak = Math.max(peak, Math.abs(x[k]));
  const loud = Math.min(4, 0.8 / (peak || 1));
  const out = await throughElement(x, buf.sampleRate, loud, t);
  if (out === null) {
    node = ctx.createBufferSource(); const gain = ctx.createGain(); gain.gain.value = loud; node.buffer = buf; node.connect(gain).connect(ctx.destination); node.start();
    const me = node; ended = new Promise(r => { me.onended = () => r(t === ticket); });
  } else if (!out) return false;
  return through ? ended : true;
}
export const word = id => play('w' + Math.floor(id / 100), id % 100);
export const line = (id, i) => play('t-' + id, i, true);
export async function preload(id) {
  try { await loadIndex(); const n = 'w' + Math.floor(id / 100); clip(n, id % 100).catch(() => {}); } catch { /* it will be fetched when played */ }
}
// Church Latin spelled so that an Italian voice reads it well enough. In some words, mostly names, a and e are two sounds
const APART = /^(isra|micha|rapha|misa|nathana|isma|haza|asae|jezra|suba|joe|noe|gelboe|introe|poe(?=[mst])|aer(?=$|em$|a$))/i;
export const italian = text => text.replace(/\s*\/\s*/g, ', ').replace(/\p{L}+/gu, w => (APART.test(w) ? w : w.replace(/[ao]e/g, 'e').replace(/^[AO]e/, 'E').replace(/^[AO]E/, 'E')))
  .replace(/j/g, 'i').replace(/J/g, 'I').replace(/([^stx\s])ti(?=[aeiou])/g, '$1zi').replace(/ph/g, 'f').replace(/Ph/g, 'F').replace(/([mn])ihi/gi, '$1ichi').replace(/x/g, 'cs').replace(/y/g, 'i');
export function speak(text) {
  if (!voice) return Promise.resolve(false);
  stop();
  const t = ticket, u = new SpeechSynthesisUtterance(italian(text));
  u.voice = voice; u.lang = 'it-IT'; u.rate = 0.85 * opts.speed;
  return new Promise(r => { u.onend = () => r(t === ticket); u.onerror = () => r(false); synth.speak(u); });
}
