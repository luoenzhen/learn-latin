"""Puts right notes of the Bible that chose the wrong word (homographs.txt: form | wrong headword | right one | tag | places; samehead.txt: two spellings of one headword),
and then those that cannot be true, such as a genitive in -ntis marked as an accusative plural: the tag has to be one that the headword can form.
Run from the root of the repository after rare.py. -n prints the changes only."""
import json, glob, re, sys, collections
sys.path.insert(0, 'build')
import unknown as U
DW = ('Mon', 'DVE', 'Epi', 'Egl', 'Que')
SKIP = set('vesper vās familia alter sōlus ūnus tōtus manna Pascha turbō mel fel vēlōx fidēlis caelum fīcus propitiātōrius uter neuter nūllus ūllus ipse'.split())
def core(t):
    t = (t + '-' * 9)[:9]
    if t[0] == 'v' and t[4] == 'p': return 'part', t[2], t[3], t[7]
    if t[0] == 'v' and t[4] in 'dg': return 'ger', t[7]
    if t[0] == 'v': return 'v', t[1], t[2], t[3], t[4], t[5]
    return 'n', t[2], t[7]
def widen(S, w, h):  # what the paradigms leave out: vocatives, neuters, ablatives in -i, the future perfect, the imperative of deponents
    o = set()
    for t in S:
        c = core(t); o.add(c)
        if c[0] == 'n':
            _, n, k = c
            if k == 'n': o.add(('n', n, 'v'))
            if k in 'na' and (t[6:7] == 'n' or U.bare(h) == U.bare(w)): o |= {('n', n, x) for x in 'nav'}
            if k in 'db': o |= {('n', n, x) for x in 'db'} if n == 'p' or w.endswith(('i', 'o', 'u')) else set()
            if k == 'b' and w.endswith('u'): o |= {('n', n, x) for x in 'nav'}
        elif c[0] == 'v':
            if c[3:5] == ('r', 's'): o.add(('v', c[1], c[2], 't', 'i', 'a'))
            if c[1:] == ('2', 'p', 'p', 'i', 'p'): o.add(('v', '2', 'p', 'p', 'm', 'p'))
            if c[1:] == ('2', 's', 'p', 'm', 'p'): o |= {('v', '2', 's', 'p', 'i', 'p'), ('v', '-', '-', 'p', 'n', 'a'), ('v', '-', '-', 'p', 'n', 'p'), ('v', '2', 's', 'f', 'i', 'p')}
        elif c[0] == 'part':
            if c[3] == 'n': o.add(c[:3] + ('v',))
            if c[3] in 'db': o |= {c[:3] + (x,) for x in 'db'}
            if t[6:7] == 'n' and c[3] in 'nav': o |= {c[:3] + (x,) for x in 'nav'}
    return o
def table(f): return [l.rstrip('\n').split('|') for l in open('build/' + f, encoding='utf-8') if '|' in l and l[0] != '#']
def first(h): return re.split('[ ,]', h)[0]
def words():
    B = {f[7:-5]: json.load(open(f)) for f in sorted(glob.glob('data/b/*.json')) if f[7:-5] not in DW}
    best = {}; course = {}
    for d in B.values():
        for x in d['l']:
            k = first(x[0])
            if x[1].startswith('name'): continue
            if x[2] < 0 and (k not in best or len(x[0]) > len(best[k][0])): best[k] = x
    for s in range(5, 0, -1):
        for r in json.load(open(f'data/w{s}.json')): course[first(r[1])] = [r[1], r[3], r[0]]
    for h, g, *_ in U.EXTRA:
        k = first(h)
        if k not in best or k == 'mūtuō': best[k] = [h, g, -1]
        best[h] = [h, g, -1]
    best.update(course); X = {}; same = dict(table('samehead.txt')); log = collections.Counter(); seen = set()
    for r in table('homographs.txt'):
        form, wrong, right, tag, where = r + [''] * (5 - len(r)); X.setdefault(form, []).append((wrong, right, tag, where.lstrip('-').split(',') if where else [], where[:1] == '-', tuple(r)))
        if right not in best: sys.exit('no entry for ' + right)
    for b, d in B.items():
        L = {tuple(x): i for i, x in enumerate(d['l'])}; A = {tuple(a): i for i, a in enumerate(d['a'])}
        for c, vs in d['ch']:
            for v in vs:
                for i, (w, a) in enumerate(zip(re.findall(r'[^\W\d_]+', v[1]), v[3])):
                    if a < 0: continue
                    li, t, g = d['a'][a]; h, gl, n = d['l'][li]; e = None
                    if n < 0 and gl.startswith('name'): continue
                    if first(h) in same and n < 0: e = best[same[first(h)]]; log[first(h), 'same'] += 1
                    for wrong, right, tag, refs, exc, key in X.get(w.lower(), ()):
                        if not (h.startswith(wrong) if ',' in wrong else first(h) == wrong): continue
                        if (h if ',' in right else first(h)) == right and t == tag or wrong == right and t[0] != 'n' and tag == 'r' and t != 'a-s---nn': continue
                        if refs and (f'{b} {c}:{v[0]}' in refs) == exc: continue
                        e = best[right]; t = tag or 'a' + t[1:3] + '---' + t[6:8] + ('s' if 'issim' in w.lower() else 'c' if w.lower() == 'sanctius' else ''); log[w.lower(), right] += 1; seen.add(key); break
                    if e is None: continue
                    k = tuple(e)
                    if k not in L: L[k] = len(d['l']); d['l'].append(list(e))
                    k = (L[k], t, g)
                    if k not in A: A[k] = len(d['a']); d['a'].append(list(k))
                    v[3][i] = A[k]
        if '-n' not in sys.argv: json.dump(d, open(f'data/b/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(sum(log.values()), 'words changed; unused rules:', [k[:3] for r in X.values() for *_, k in r if k not in seen])
    if '-n' in sys.argv: print(' '.join(f'{a}>{z}:{n}' for (a, z), n in log.most_common()))
def dante():  # the treebank of Dante's works files the adjective sanctus under the verb sancio; the course teaches it as its own word
    n = 0
    e = next([r[1], r[3], r[0]] for s in range(1, 6) for r in json.load(open(f'data/w{s}.json')) if first(r[1]) == 'sānctus')
    for b in DW:
        d = json.load(open(f'data/b/{b}.json')); li = next((i for i, x in enumerate(d['l']) if x == e), -1)
        for a in d['a']:
            if first(d['l'][a[0]][0]) == 'sanciō' and a[1][4:5] == 'p':
                if li < 0: li = len(d['l']); d['l'].append(e)
                a[0] = li; a[1] = 'a' + a[1][1:3] + '---' + a[1][6:]; n += 1
        if n and '-n' not in sys.argv: json.dump(d, open(f'data/b/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(n, 'notes of Dante changed')
def main():
    words(); dante()
    F = {}; log = collections.Counter(); ex = {}
    def forms(h):
        if h not in F:
            F[h] = d = collections.defaultdict(set)
            for w, t in U.forms(h): d[U.key(w)].add(t)
        return F[h]
    for f in sorted(glob.glob('data/b/*.json')):
        b = f[7:-5]
        if b in DW: continue
        d = json.load(open(f)); A = {tuple(a): i for i, a in enumerate(d['a'])}
        for c, vs in d['ch']:
            for v in vs:
                for i, (w, a) in enumerate(zip(re.findall(r'[^\W\d_]+', v[1]), v[3])):
                    if a < 0: continue
                    li, t, g = d['a'][a]; h, gl, n = d['l'][li]; h1 = h.split(',')[0].split(' (')[0]
                    if g or t[:1] not in 'nav' or len(t) < 6 or gl.startswith('name') and n < 0 or h1 in SKIP: continue
                    x = forms(h); S = x.get(U.key(w)) or w.endswith('que') and x.get(U.key(w[:-3])) or set(); S = {s for s in S if s[0] != 'd' and len(s) > 5}
                    if not S or core(t) in widen(S, w, h1): continue
                    if t[0] == 'v' and (core(t)[0] == 'v' and t[4] == 'i' and all(s[4:5] == 'p' for s in S) or t == 'v2spmp' and S == {'v--pna'} or t[3:4] == 'r' and t[4:5] == 'i'): continue
                    if t[0] != 'v' and (all(s[0] == 'v' for s in S) or t[2] == 's' and all(s[2] == 'p' and s[7] == 'g' for s in S)): continue
                    if h1.endswith('eō') and w.endswith('unte'): continue
                    s = max(sorted(S), key=lambda z: (z[0] == t[0], sum(p == q for p, q in zip(z, t))))
                    if s[0] in 'na' and t[0] in 'na': s = t[0] + s[1:6] + (t[6:7] if t[6:7] in 'mfn' and s[2] == t[2] or t[6:7] == 'f' else s[6]) + s[7:]
                    log[h1, w, t, s] += 1; ex[h1, w, t, s] = f'{b} {c}:{v[0]}'
                    k = (li, s, g)
                    if k not in A: A[k] = len(d['a']); d['a'].append(list(k))
                    v[3][i] = A[k]
        if '-n' not in sys.argv: json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(sum(log.values()), 'tags changed')
    if '-n' in sys.argv: print(' | '.join(f'{" ".join(k)} {n} {ex[k]}' for k, n in log.most_common()))
if __name__ == '__main__': main()
