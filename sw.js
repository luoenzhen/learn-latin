// Lets the site open and work without a connection. build/sw.py writes the list of files with a hash of each,
// so a new version fetches only what has changed. Books and recordings are kept once they have been opened,
// or all together from Preferences.
const FILES = {"audio/g0.mp3":["201f39b0c5c0",204274],"audio/g1.mp3":["0b4ce85d0335",243070],"audio/g2.mp3":["2bcd4d9c2b9e",241108],"audio/g3.mp3":["5da3b4829513",269583],"audio/g4.mp3":["bdbb98268221",234578],"audio/g5.mp3":["7f0fce52b62c",205842],"audio/g6.mp3":["a95d69cc4b19",14498],"audio/snd.mp3":["77aa25840b7e",85417],"audio/t-a1.mp3":["d6e57c96c179",95868],"audio/t-a10.mp3":["7c3cce2ffac7",195265],"audio/t-a2.mp3":["070a91325b35",102659],"audio/t-a3.mp3":["ed3a41b8ead0",108145],"audio/t-a4.mp3":["05d155d604ac",142495],"audio/t-a5.mp3":["e280cda37fb2",146415],"audio/t-a6.mp3":["ab85d27f2ba3",193566],"audio/t-a7.mp3":["a4817b7d1f45",148505],"audio/t-a8.mp3":["71b32fa19704",162219],"audio/t-a9.mp3":["327ee727318b",201796],"audio/t-d1.mp3":["5385d61748be",52767],"audio/t-d10.mp3":["3c514ad0f1c1",195526],"audio/t-d11.mp3":["0ff5d7220f48",291266],"audio/t-d12.mp3":["8b99b764c62e",158302],"audio/t-d13.mp3":["f1240330090d",120946],"audio/t-d14.mp3":["521e74b14046",211200],"audio/t-d2.mp3":["3d919624074c",375378],"audio/t-d3.mp3":["698a7d52b3f0",231314],"audio/t-d4.mp3":["834310f6d691",174759],"audio/t-d5.mp3":["b1a88d2dd576",277942],"audio/t-d6.mp3":["c92335dfb978",191216],"audio/t-d7.mp3":["705e58af4d4f",306024],"audio/t-d8.mp3":["acdc916796ed",246595],"audio/t-d9.mp3":["78c36d4b1b18",193958],"audio/t-i1.mp3":["830f38d58cf1",96130],"audio/t-v1.mp3":["a34419460bb9",357745],"audio/t-v10.mp3":["46310eb1f197",647966],"audio/t-v11.mp3":["655fe0f38b4e",393010],"audio/t-v12.mp3":["01c0ac46dee6",594415],"audio/t-v13.mp3":["0f1f0b0bcbe8",209633],"audio/t-v14.mp3":["49f302b31090",279640],"audio/t-v15.mp3":["49dbf94b27e0",192260],"audio/t-v16.mp3":["f027f4b450d9",163265],"audio/t-v17.mp3":["b07917bcc2ff",140539],"audio/t-v18.mp3":["fd735525136f",263441],"audio/t-v19.mp3":["8c078335290e",182858],"audio/t-v2.mp3":["e4a0f64e643c",282514],"audio/t-v20.mp3":["7f9660615219",260701],"audio/t-v21.mp3":["09364afa655e",146938],"audio/t-v22.mp3":["b59265b75f5f",355523],"audio/t-v23.mp3":["99b69a713a95",248033],"audio/t-v24.mp3":["4cb1cfff3192",247117],"audio/t-v25.mp3":["c81aac9e3eeb",318040],"audio/t-v3.mp3":["2660fb9efc01",513173],"audio/t-v4.mp3":["7036fd0e9e4a",292178],"audio/t-v5.mp3":["a2f3903519fa",235622],"audio/t-v6.mp3":["e2697b718703",396537],"audio/t-v7.mp3":["7be04153bdb4",486007],"audio/t-v8.mp3":["13492a61cb90",495150],"audio/t-v9.mp3":["bb3b52305bf9",396144],"audio/w0.mp3":["ceb755bfe889",527272],"audio/w1.mp3":["b2b4b355d9b5",602767],"audio/w10.mp3":["907e15dcaab5",719273],"audio/w11.mp3":["2695eed01b1c",699019],"audio/w12.mp3":["f428dd7f2cfd",746309],"audio/w13.mp3":["e48b35b0756a",707514],"audio/w14.mp3":["6d65ae6b347e",718487],"audio/w15.mp3":["3393ea4b32cd",742388],"audio/w16.mp3":["25aec5a4e5e9",741733],"audio/w17.mp3":["2cd53b0392ac",726192],"audio/w18.mp3":["f46fef6b8f5c",727503],"audio/w19.mp3":["1a104eb78070",775693],"audio/w2.mp3":["27f899694a80",651478],"audio/w20.mp3":["c42e461c618d",774516],"audio/w21.mp3":["77dfec68ce35",131655],"audio/w3.mp3":["e3486d574568",632415],"audio/w4.mp3":["dd08e216a095",679428],"audio/w5.mp3":["75c873e9d408",713127],"audio/w6.mp3":["3ffbcd07d15e",676429],"audio/w7.mp3":["bd988c7c8d8d",705031],"audio/w8.mp3":["c7f1c0a5fda0",710907],"audio/w9.mp3":["c0b8f63b8322",709863],"css/app.css":["245f2d39efa2",22593],"data/audio.json":["d1ac812992eb",14868],"data/b/1Cor.json":["607393950c3f",216512],"data/b/1Jo.json":["c4190508ba1e",53033],"data/b/1Mcc.json":["d159af2df1bc",478435],"data/b/1Par.json":["f9f4d8c03fa7",435493],"data/b/1Ptr.json":["f2b94018131d",79432],"data/b/1Rg.json":["f493362f66de",508042],"data/b/1Thes.json":["746c99d0b620",55210],"data/b/1Tim.json":["9b614593b170",77263],"data/b/2Cor.json":["53a3ad2b6401",154346],"data/b/2Jo.json":["afdb03db8bf5",10881],"data/b/2Mcc.json":["80e238042d95",418799],"data/b/2Par.json":["7f3bb38ae657",531001],"data/b/2Ptr.json":["c07567839f04",55752],"data/b/2Rg.json":["343b5c3f4557",431860],"data/b/2Thes.json":["025a1018d554",33525],"data/b/2Tim.json":["390f6e244082",59637],"data/b/3Jo.json":["b25c2c69713d",12402],"data/b/3Rg.json":["b1dfa83de421",488047],"data/b/4Rg.json":["918b515bc18b",447475],"data/b/Abd.json":["ab9ffabf6d23",21405],"data/b/Act.json":["a309d0e8c6e0",528442],"data/b/Agg.json":["683104be0d26",32175],"data/b/Am.json":["2c1a204fe266",110955],"data/b/Apc.json":["9e87295a4e70",254907],"data/b/Bar.json":["b4eafabda5c6",135721],"data/b/Col.json":["ccfd3f13b4d0",65438],"data/b/Ct.json":["bf437880b2b4",80542],"data/b/DVE.json":["28ad928aeb48",329440],"data/b/Dn.json":["6238b83df22d",344965],"data/b/Dt.json":["c5385c208a7e",548511],"data/b/Ecl.json":["3e7d78c911ed",149228],"data/b/Egl.json":["a1bbd56682dc",104861],"data/b/Eph.json":["59b367fad38a",90189],"data/b/Epi.json":["df2a440d4345",356538],"data/b/Esr.json":["cd0735729ea3",171216],"data/b/Est.json":["b0dfd0ebd165",225667],"data/b/Ex.json":["111afa9d6226",602500],"data/b/Ez.json":["d0c2d36fe682",734901],"data/b/Gal.json":["6919e1686c6a",86867],"data/b/Gn.json":["c82d627b96b3",717487],"data/b/Hab.json":["be6b66967b2a",52327],"data/b/Hbr.json":["876d4ea28a8d",189063],"data/b/Is.json":["c5d10b6e703a",760028],"data/b/Jac.json":["d0b5b816e56e",76878],"data/b/Jdc.json":["8fe8fcb15d90",402042],"data/b/Jdt.json":["39f3da846e22",243113],"data/b/Jo.json":["084719513dc7",356091],"data/b/Job.json":["eedcebb0160a",447388],"data/b/Joel.json":["dcf244de6a79",62310],"data/b/Jon.json":["ba03f392edfc",38258],"data/b/Jos.json":["4576da9e1221",367505],"data/b/Jr.json":["0a9d76530f82",795163],"data/b/Jud.json":["be66d28de9c5",26438],"data/b/Lam.json":["583f5e2b1150",105685],"data/b/Lc.json":["5a5f28b766f8",532896],"data/b/Lv.json":["1a91128beed6",428131],"data/b/Mal.json":["d21c1727635e",51111],"data/b/Mc.json":["8d89c5207b1a",329295],"data/b/Mch.json":["62e885e8e5b8",90942],"data/b/Mon.json":["66fc632f6b8c",459151],"data/b/Mt.json":["3ca5f7459f31",484216],"data/b/Nah.json":["a042b7533101",47860],"data/b/Neh.json":["ebb53aced55d",239150],"data/b/Nm.json":["f210b31ee775",578050],"data/b/Os.json":["1da9adcd2f5d",137824],"data/b/Phlm.json":["5bb74d051b0b",16228],"data/b/Phlp.json":["fe944b59c013",66736],"data/b/Pr.json":["ec85739e0aba",382104],"data/b/Ps.json":["5ed47457df18",839480],"data/b/Que.json":["f54657c81cfa",116361],"data/b/Rom.json":["a3ef3e36bf81",225608],"data/b/Rt.json":["e9db90cab84a",73345],"data/b/Sap.json":["3a5e797a8fee",288717],"data/b/Sir.json":["8f21a13be134",683834],"data/b/Soph.json":["fa94972663a5",50229],"data/b/Tit.json":["0ecf3548362e",37172],"data/b/Tob.json":["b1078c9ef358",181660],"data/b/Zach.json":["818da5021fe4",148671],"data/grammar.json":["f8cac2e1eb91",81229],"data/index.json":["6de9034bd16d",14609],"data/passages.json":["e52bd210e410",406631],"data/sounds.json":["442a75cbaaf0",1109],"data/texts.json":["a446d6081994",26597],"data/w1.json":["1a0a7a99bf76",89453],"data/w2.json":["6603654c0039",135738],"data/w3.json":["6e79cf38fdfe",160636],"data/w4.json":["916e9a4e69f0",194994],"data/w5.json":["643f345cce89",138038],"icon.svg":["b15c0e90885c",612],"icons/apple-touch-icon.png":["aebc90dafb0c",4281],"icons/apple-touch-icon.svg":["4d85e41cd10d",611],"icons/icon-192.png":["431a0bcb3d81",6702],"icons/icon-512.png":["c7a08023ad9e",22054],"icons/icon.svg":["9f782d85c223",613],"icons/maskable-192.png":["6852fddeb424",4210],"icons/maskable-512.png":["33a40629b9d1",13711],"icons/maskable.svg":["36140cdf725a",608],"index.html":["de697398b869",2434],"js/app.js":["f9f9a61ae653",27068],"js/audio.js":["801a0805a8c4",8258],"js/data.js":["9b314fbe10c1",7034],"js/entry.js":["041b9e773aa3",3996],"js/exam.js":["0522e8564d55",4854],"js/grammar.js":["9cb21a3b3564",3973],"js/pwa.js":["f524bab24026",4205],"js/read.js":["30dbde6290a5",16119],"js/srs.js":["fb7a7eb2e126",2364],"js/store.js":["25b904d9d2cc",6295],"js/stretch.js":["93e92f7463ca",1821],"js/study.js":["562e7c6b932e",11604],"js/ui.js":["9b011fa344bc",3906],"js/vault.js":["4e3e53d14147",1893],"manifest.json":["958f7b5793d3",820]};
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
    e.waitUntil(keep(f).catch(() => {})); return fetch(q);
  })());
});
self.addEventListener('message', e => {
  if (e.data === 'update') self.skipWaiting();
  if (e.data === 'missing') e.waitUntil((async () => { // what is not on this device yet: [file, bytes]
    const have = new Set((await (await caches.open(CACHE)).keys()).map(r => r.url));
    e.ports[0].postMessage(Object.keys(FILES).filter(f => !have.has(key(f))).map(f => [f, FILES[f][1]]));
  })());
});
