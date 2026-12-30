// Lets the site open and work without a connection. build/sw.py writes the list of files with a hash of each,
// so a new version fetches only what has changed. Books and recordings are kept once they have been opened,
// or all together from Preferences.
const FILES = {"audio/g0.mp3":["201f39b0c5c0",204274],"audio/g1.mp3":["0b4ce85d0335",243070],"audio/g2.mp3":["2bcd4d9c2b9e",241108],"audio/g3.mp3":["5da3b4829513",269583],"audio/g4.mp3":["bdbb98268221",234578],"audio/g5.mp3":["7f0fce52b62c",205842],"audio/g6.mp3":["a95d69cc4b19",14498],"audio/snd.mp3":["77aa25840b7e",85417],"audio/t-a1.mp3":["d6e57c96c179",95868],"audio/t-a10.mp3":["7c3cce2ffac7",195265],"audio/t-a2.mp3":["070a91325b35",102659],"audio/t-a3.mp3":["ed3a41b8ead0",108145],"audio/t-a4.mp3":["05d155d604ac",142495],"audio/t-a5.mp3":["e280cda37fb2",146415],"audio/t-a6.mp3":["ab85d27f2ba3",193566],"audio/t-a7.mp3":["a4817b7d1f45",148505],"audio/t-a8.mp3":["71b32fa19704",162219],"audio/t-a9.mp3":["327ee727318b",201796],"audio/t-d1.mp3":["5385d61748be",52767],"audio/t-d10.mp3":["3c514ad0f1c1",195526],"audio/t-d11.mp3":["0ff5d7220f48",291266],"audio/t-d12.mp3":["8b99b764c62e",158302],"audio/t-d13.mp3":["f1240330090d",120946],"audio/t-d14.mp3":["521e74b14046",211200],"audio/t-d2.mp3":["3d919624074c",375378],"audio/t-d3.mp3":["698a7d52b3f0",231314],"audio/t-d4.mp3":["834310f6d691",174759],"audio/t-d5.mp3":["b1a88d2dd576",277942],"audio/t-d6.mp3":["c92335dfb978",191216],"audio/t-d7.mp3":["705e58af4d4f",306024],"audio/t-d8.mp3":["acdc916796ed",246595],"audio/t-d9.mp3":["78c36d4b1b18",193958],"audio/t-i1.mp3":["830f38d58cf1",96130],"audio/t-v1.mp3":["a34419460bb9",357745],"audio/t-v10.mp3":["46310eb1f197",647966],"audio/t-v11.mp3":["655fe0f38b4e",393010],"audio/t-v12.mp3":["01c0ac46dee6",594415],"audio/t-v13.mp3":["0f1f0b0bcbe8",209633],"audio/t-v14.mp3":["49f302b31090",279640],"audio/t-v15.mp3":["49dbf94b27e0",192260],"audio/t-v16.mp3":["f027f4b450d9",163265],"audio/t-v17.mp3":["b07917bcc2ff",140539],"audio/t-v18.mp3":["fd735525136f",263441],"audio/t-v19.mp3":["8c078335290e",182858],"audio/t-v2.mp3":["e4a0f64e643c",282514],"audio/t-v20.mp3":["7f9660615219",260701],"audio/t-v21.mp3":["09364afa655e",146938],"audio/t-v22.mp3":["b59265b75f5f",355523],"audio/t-v23.mp3":["99b69a713a95",248033],"audio/t-v24.mp3":["4cb1cfff3192",247117],"audio/t-v25.mp3":["c81aac9e3eeb",318040],"audio/t-v3.mp3":["2660fb9efc01",513173],"audio/t-v4.mp3":["7036fd0e9e4a",292178],"audio/t-v5.mp3":["a2f3903519fa",235622],"audio/t-v6.mp3":["e2697b718703",396537],"audio/t-v7.mp3":["7be04153bdb4",486007],"audio/t-v8.mp3":["13492a61cb90",495150],"audio/t-v9.mp3":["bb3b52305bf9",396144],"audio/w0.mp3":["ceb755bfe889",527272],"audio/w1.mp3":["b2b4b355d9b5",602767],"audio/w10.mp3":["907e15dcaab5",719273],"audio/w11.mp3":["2695eed01b1c",699019],"audio/w12.mp3":["f428dd7f2cfd",746309],"audio/w13.mp3":["e48b35b0756a",707514],"audio/w14.mp3":["6d65ae6b347e",718487],"audio/w15.mp3":["3393ea4b32cd",742388],"audio/w16.mp3":["25aec5a4e5e9",741733],"audio/w17.mp3":["2cd53b0392ac",726192],"audio/w18.mp3":["f46fef6b8f5c",727503],"audio/w19.mp3":["1a104eb78070",775693],"audio/w2.mp3":["27f899694a80",651478],"audio/w20.mp3":["c42e461c618d",774516],"audio/w21.mp3":["77dfec68ce35",131655],"audio/w3.mp3":["e3486d574568",632415],"audio/w4.mp3":["dd08e216a095",679428],"audio/w5.mp3":["75c873e9d408",713127],"audio/w6.mp3":["3ffbcd07d15e",676429],"audio/w7.mp3":["bd988c7c8d8d",705031],"audio/w8.mp3":["c7f1c0a5fda0",710907],"audio/w9.mp3":["c0b8f63b8322",709863],"css/app.css":["8683c80a3ce4",22996],"data/audio.json":["d1ac812992eb",14868],"data/b/1Cor.json":["0fbd45cdb5b5",213906],"data/b/1Jo.json":["625d8595d80a",52776],"data/b/1Mcc.json":["3f2e7c4538c0",470493],"data/b/1Par.json":["c432b8482591",436983],"data/b/1Ptr.json":["c1f2a42e34bb",77944],"data/b/1Rg.json":["07f940b7b4d8",497324],"data/b/1Thes.json":["70aa8c7f26aa",54740],"data/b/1Tim.json":["7992052f7114",75843],"data/b/2Cor.json":["be1e50e5829c",152376],"data/b/2Jo.json":["050999ab6524",10871],"data/b/2Mcc.json":["3de54179963c",406380],"data/b/2Par.json":["240a2205a56b",520889],"data/b/2Ptr.json":["b1bbd42b8701",54224],"data/b/2Rg.json":["82bba0515cfe",425351],"data/b/2Thes.json":["b2147a6a60f6",33294],"data/b/2Tim.json":["15a273d988b5",58614],"data/b/3Jo.json":["1c8224664d36",12108],"data/b/3Rg.json":["f0cc315538dd",480973],"data/b/4Rg.json":["583dd91d6dea",442651],"data/b/Abd.json":["dd32b4a3fd6c",20879],"data/b/Act.json":["0c8b9f522104",523335],"data/b/Agg.json":["5768d092d475",31660],"data/b/Am.json":["c9b6aefcca78",107502],"data/b/Apc.json":["352238561fc4",252177],"data/b/Bar.json":["4a0dd8836ecd",132848],"data/b/Col.json":["dede5f1cc723",64357],"data/b/Ct.json":["01a105f46f45",78159],"data/b/DVE.json":["dbea3e578393",341791],"data/b/Dn.json":["72c715017c94",336704],"data/b/Dt.json":["f203ca3c79fa",532679],"data/b/Ecl.json":["08c4fc991114",144992],"data/b/Egl.json":["1527b3f0e253",102584],"data/b/Eph.json":["c89179bcc3a0",88888],"data/b/Epi.json":["34b9ba534bba",351197],"data/b/Esr.json":["e0dec1a064f9",171888],"data/b/Est.json":["4ad965ef8036",221234],"data/b/Ex.json":["b68bc86b4a17",588087],"data/b/Ez.json":["0d3e9ee9641e",713224],"data/b/Gal.json":["8469b10fa941",86049],"data/b/Gn.json":["f566b2d5b210",707960],"data/b/Hab.json":["c50e97b743eb",50700],"data/b/Hbr.json":["f6260009b6f6",185020],"data/b/Is.json":["f375c8eeaa93",730590],"data/b/Jac.json":["c2cb41d2756a",75576],"data/b/Jdc.json":["3320f951097c",394650],"data/b/Jdt.json":["9355693ac64f",237900],"data/b/Jo.json":["7e6055f9a1e7",354573],"data/b/Job.json":["f361b9c87133",430723],"data/b/Joel.json":["0e74bb588ec7",60240],"data/b/Jon.json":["7925901038a2",37918],"data/b/Jos.json":["5f0ca968606b",365430],"data/b/Jr.json":["7011a236cbec",776328],"data/b/Jud.json":["b46218d2d9d3",26268],"data/b/Lam.json":["1646663df977",103722],"data/b/Lc.json":["f460dd93b218",526657],"data/b/Lv.json":["2b0a92e41b58",414078],"data/b/Mal.json":["a4ddd07cda30",50093],"data/b/Mc.json":["7427379b7f0c",325237],"data/b/Mch.json":["b7629ee260cb",88388],"data/b/Mon.json":["1dc2dbf453df",457841],"data/b/Mt.json":["efdf856f6568",477401],"data/b/Nah.json":["75c6c4a931b0",45813],"data/b/Neh.json":["d7b5dcd6b3b9",239192],"data/b/Nm.json":["ee189008939a",568591],"data/b/Os.json":["949199d8344e",133967],"data/b/Phlm.json":["e0331bccdd3f",16115],"data/b/Phlp.json":["0916f18da3e7",65841],"data/b/Pr.json":["de428b8f53a3",369057],"data/b/Ps.json":["ced25fe7adae",818557],"data/b/Que.json":["01b0bba041be",116526],"data/b/Rom.json":["29c5e3040bd7",223251],"data/b/Rt.json":["39a182b42fb5",72472],"data/b/Sap.json":["ad3f69e5926a",281853],"data/b/Sir.json":["680e877ef925",663105],"data/b/Soph.json":["ce44a109e3a9",49129],"data/b/Tit.json":["2ce6bb5f1acd",36380],"data/b/Tob.json":["ff692e864d4a",178353],"data/b/Zach.json":["a01b7aa5b668",145727],"data/grammar.json":["f8cac2e1eb91",81229],"data/index.json":["1d67f07bc652",14634],"data/passages.json":["58def4a5c18d",405242],"data/sounds.json":["442a75cbaaf0",1109],"data/texts.json":["9a9e7599106e",26687],"data/w1.json":["9c84c5c5b755",93255],"data/w2.json":["5767c7701bde",137896],"data/w3.json":["a6fa0cc53d55",165029],"data/w4.json":["fff29db09ec3",203956],"data/w5.json":["cd27de259e70",177892],"icon.svg":["b15c0e90885c",612],"icons/apple-touch-icon.png":["aebc90dafb0c",4281],"icons/apple-touch-icon.svg":["4d85e41cd10d",611],"icons/icon-192.png":["431a0bcb3d81",6702],"icons/icon-512.png":["c7a08023ad9e",22054],"icons/icon.svg":["9f782d85c223",613],"icons/maskable-192.png":["6852fddeb424",4210],"icons/maskable-512.png":["33a40629b9d1",13711],"icons/maskable.svg":["36140cdf725a",608],"index.html":["de697398b869",2434],"js/app.js":["0a832ac00114",27618],"js/audio.js":["801a0805a8c4",8258],"js/data.js":["9b314fbe10c1",7034],"js/entry.js":["0193332929fb",3490],"js/exam.js":["0522e8564d55",4854],"js/grammar.js":["9cb21a3b3564",3973],"js/pwa.js":["b755f6a53cf5",5387],"js/read.js":["afe85ff4b545",16453],"js/srs.js":["fb7a7eb2e126",2364],"js/store.js":["25b904d9d2cc",6295],"js/stretch.js":["93e92f7463ca",1821],"js/study.js":["a4289f27599f",11911],"js/ui.js":["0f645f022f56",3998],"js/vault.js":["4e3e53d14147",1893],"manifest.json":["958f7b5793d3",820]};
const CACHE = 'latin-files', FONTS = 'latin-fonts', HERE = new URL('./', self.location).href;
const CORE = Object.keys(FILES).filter(f => !/^(audio\/|data\/b\/)/.test(f) || f === 'audio/snd.mp3');
const key = f => HERE + f + '?h=' + FILES[f][0];
const hex = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 6).map(x => x.toString(16).padStart(2, '0')).join('');

const busy = new Map(); // one download of a file at a time
function keep(f) {
  if (!busy.has(f)) busy.set(f, (async () => {
    const store = await caches.open(CACHE), had = await store.match(key(f)); if (had) return had;
    const r = await fetch(key(f), { cache: 'no-cache' }); if (!r.ok) throw new Error(f + ' ' + r.status);
    const body = await r.arrayBuffer();
    // just after an update the server may still send the older file
    if (await hex(body) !== FILES[f][0]) throw new Error(f + ' is not the version expected');
    const kept = new Response(body, { headers: { 'Content-Type': r.headers.get('Content-Type') || '', 'Content-Length': body.byteLength } });
    try { await store.put(key(f), kept.clone()); } catch { /* the device is full */ }
    return kept;
  })().finally(() => busy.delete(f)));
  return busy.get(f).then(r => r.clone());
}
async function fonts(url) {
  const store = await caches.open(FONTS), had = await store.match(url); if (had) return had;
  const r = await fetch(url, { mode: 'cors', credentials: 'omit' }); if (r.ok) await store.put(url, r.clone()).catch(() => {}); return r;
}
async function allFonts() { // the page's typefaces, Latin letters only
  const page = await (await keep('index.html')).text(), href = page.match(/https:\/\/fonts\.googleapis\.com[^"]+/)[0].replace(/&amp;/g, '&');
  const css = await (await fonts(href)).text();
  await Promise.all([...css.matchAll(/\/\* latin(?:-ext)? \*\/[^}]*?url\((https:[^)]+)\)/g)].map(m => fonts(m[1])));
}

self.addEventListener('install', e => e.waitUntil((async () => {
  for (let i = 0; i < CORE.length; i += 6) await Promise.all(CORE.slice(i, i + 6).map(keep));
  await allFonts().catch(() => {}); // the device's own typefaces stand in
})()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  const store = await caches.open(CACHE), now = new Set(Object.keys(FILES).map(key));
  await Promise.all((await store.keys()).filter(r => !now.has(r.url)).map(r => store.delete(r)));
  await self.clients.claim();
})()));

const cut = (r, range) => r.arrayBuffer().then(b => { // part of a kept recording
  const m = /^bytes=(\d+)-(\d*)$/.exec(range), from = m ? +m[1] : 0, to = m && m[2] ? Math.min(+m[2], b.byteLength - 1) : b.byteLength - 1;
  if (!m || from > to) return new Response(null, { status: 416 });
  return new Response(b.slice(from, to + 1), { status: 206, headers: { 'Content-Type': 'audio/mpeg', 'Content-Range': `bytes ${from}-${to}/${b.byteLength}`, 'Content-Length': to - from + 1 } });
});
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET') return;
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) { e.respondWith(fonts(q.url).catch(() => Response.error())); return; }
  if (!u.href.startsWith(HERE)) return;
  const f = u.pathname.slice(new URL(HERE).pathname.length) || 'index.html'; if (!FILES[f]) return;
  const range = q.headers.get('range');
  if (!range) { e.respondWith(keep(f).catch(() => fetch(q))); return; }
  // a word is wanted at once, so it is fetched by itself while the rest of its file is put away for later
  e.respondWith((async () => {
    const had = await (await caches.open(CACHE)).match(key(f)); if (had) return cut(had, range);
    const later = keep(f).catch(() => {}); try { e.waitUntil(later); } catch { /* it goes on while the worker lives */ } return fetch(q);
  })());
});
self.addEventListener('message', e => {
  if (e.data === 'update') self.skipWaiting();
  if (e.data === 'missing') e.waitUntil((async () => { // what is not on this device yet: [file, bytes]
    const have = new Set((await (await caches.open(CACHE)).keys()).map(r => r.url));
    e.ports[0].postMessage(Object.keys(FILES).filter(f => !have.has(key(f))).map(f => [f, FILES[f][1]]));
  })());
});
