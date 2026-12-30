"""Gives a meaning to the rare words of the library, and says which words are names.
Run from the root of the repository after unknown.py: names.txt (Latin name | name in the English text), notnames.txt (ordinary words once taken for names),
extra.txt (Bible words) and dante.txt (words of Dante) hold the entries. Prints what is still without a meaning."""
import json, glob, re, collections, sys
sys.path.insert(0, 'build')
import unknown as U
DW = ('Mon', 'DVE', 'Epi', 'Egl', 'Que')
def table(f): return [l.rstrip('\n').split('|') for l in open('build/' + f, encoding='utf-8') if '|' in l and l[0] != '#']
NAME = dict(table('names.txt')); NOT = {h: (n, g) for h, n, g in table('notnames.txt')}
DANTE = {k.lower(): (h, g) for k, h, g in table('dante.txt')}
plain = lambda s: re.split('[ ,]', s)[0].translate(str.maketrans('āēīōūȳĀĒĪŌŪ', 'aeiouyAEIOU'))
for h, n, *e in table('nameheads.txt'): NAME.setdefault(n, e and e[0] or NAME.get(h) or plain(n))  # the headings that heads.py gives
for f, h, n, e, *_ in table('names2.txt'): NAME.setdefault(n, e)
LETTERS = dict(zip('Aleph Beth Ghimel Daleth He Vau Zain Heth Teth Jod Caph Lamed Mem Nun Samech Ain Phe Sade Coph Res Sin Thau'.split(), range(1, 23)))
FORM = {f[0]: (f[1], f[2] if len(f) > 2 else '') for f in table('forms.txt')}
LAST = {1: 'st', 2: 'nd', 3: 'rd', 21: 'st', 22: 'nd'}
def main():
    B = {f[7:-5]: json.load(open(f)) for f in sorted(glob.glob('data/b/*.json'))}; P = json.load(open('data/passages.json'))
    lex = {}; use = collections.Counter()
    for b, d in B.items():
        if b in DW: continue
        n = collections.Counter(d['a'][a][0] for _, vs in d['ch'] for v in vs for a in v[3] if a >= 0)
        for i, x in enumerate(d['l']):
            if x[1] and not x[1].startswith('name') or x[2] >= 0: lex[x[0]] = [x, lex.get(x[0], [0, 0])[1] + n[i]]
    for s in range(1, 6):
        for r in json.load(open(f'data/w{s}.json')):
            if r[1] not in lex: lex[r[1]] = [[r[1], r[3], r[0]], 50]
    X = {}
    for h, g, *_ in U.EXTRA: X[h] = [h, g, -1]
    for h, (n, g) in NOT.items(): X.setdefault(n, lex[n][0] if n in lex else [n, g, -1])
    for h, e in X.items(): lex[h] = [e if h not in lex else lex[h][0], 1000]
    T = collections.defaultdict(list); byhead = collections.defaultdict(set)
    for h, (x, n) in lex.items():
        if re.match('(diciō|laciō|dēforiō|reus|sē),?', h) and n < 1000: continue
        for w, t in U.forms(h): T[U.key(w)].append((n, h, t)); byhead[h, U.key(w)].add(t)
        if ',' not in h: T[U.key(h)].append((n, h, 'd'))
    done = collections.Counter(); left = collections.Counter(); where = {}
    short = {}
    for h in lex: short.setdefault(h, h); short.setdefault(h.split(',')[0], h)
    for h in X: short[h.split(',')[0]] = h
    def given(w):
        f = FORM.get(w.lower())
        if not f: return None
        if f[0][:1].isupper() and f[0] in NAME: return [f[0], 'name: ' + NAME[f[0]], -1], f[1]
        h = short.get(f[0]) or next((h for h in lex if h.startswith(f[0] + ',')), None)
        if not h: sys.exit('no entry for ' + w + ' ' + f[0])
        return lex[h][0], f[1]
    def pick(w, old):
        for q in (w, w[:-3] if w.endswith('que') else '', w[:-2] if w.endswith(('ne', 've')) else ''):
            c = q and T.get(U.key(q))
            if c: return max(c, key=lambda z: (z[0], z[2] == old, sum(a == b for a, b in zip(z[2], old)), z[2][0] != 'd'))
    units = [(b, d, [(c, v) for c, vs in d['ch'] for v in vs]) for b, d in B.items()] + [(k, t, [('', v) for v in t['L']]) for k, t in P.items() if 'l' in t and t['k'] != 'italian']
    for b, d, rows in units:
        L = {tuple(x): i for i, x in enumerate(d['l'])}; A = {tuple(a): i for i, a in enumerate(d['a'])}; dante = b in DW or bool(re.match(r'd\d', b)); gold = 0
        def entry(e, tag):
            e = tuple(e)
            if e not in L: L[e] = len(d['l']); d['l'].append(list(e))
            k = (L[e], was if gold else tag, gold)
            if k not in A: A[k] = len(d['a']); d['a'].append(list(k))
            return A[k]
        for c, v in rows:
                ws = list(re.finditer(r"[^\W\d_]+", v[1]))
                for i, (m, a) in enumerate(zip(ws, v[3])):
                    if a < 0: continue
                    w = m[0]; (h, g, n), tag, gold = d['l'][d['a'][a][0]], d['a'][a][1], d['a'][a][2]; was = tag
                    if n >= 0 or g and not g.startswith('name'): continue
                    low = w[0].islower(); r = None
                    if not g or low or h not in NAME:
                        z = given(w)
                        if z: v[3][i] = entry(z[0], z[1] or tag); continue
                    if w in LETTERS and b in ('Lam', 'Ps') and (i == 0 or i == 1 and v[0] == 1): k = LETTERS[w]; r = entry([w, f'the {k}{LAST.get(k, "th")} letter of the Hebrew alphabet', -1], 'n-s---nn')
                    elif g and h in NOT and (low or h not in NAME and T.get(U.key(w)) and not dante):
                        n_ = NOT[h][0]; t = byhead[n_, U.key(w)]; r = entry(lex[n_][0], tag if tag in t or not t else max(sorted(t), key=lambda z: sum(p == q for p, q in zip(z, tag))))
                    elif dante:
                        k = h.split(',')[0].strip().lower(); e = DANTE.get(w.lower()) if h.lower() == w.lower() or w.lower() in ('etc',) else None; e = e or DANTE.get(k)
                        if g.startswith('name') and not low and not (k in DANTE and k in ('dispudet', 'testilis')): continue
                        if e: r = entry([h if e[0] == '=' else e[0], e[1], -1], tag)
                        elif not low and not g: r = entry([w, 'name', -1], tag)
                        elif b == 'DVE' and not g: r = entry([w, 'a word in Italian, French or Provençal, quoted here', -1], '')
                    elif not low and (h in NAME or w in NAME): k = h if h in NAME else w; r = entry([k, 'name: ' + NAME[k], -1], tag)
                    else:
                        z = pick(w, tag)
                        if z: r = entry(lex[z[1]][0], z[2]); done[w, z[1], z[2]] += 1
                        elif not low: r = entry([w if U.key(h.split(',')[0])[:3] != U.key(w)[:3] else h, 'name', -1], tag); left['^' + w] += 1; where['^' + w] = (b, c, v[0], h)
                    if r is not None: v[3][i] = r
                    elif not dante or not g: left[w] += 1; where[w] = (b, c, v[0], h)
        used = sorted({a for _, v in rows for a in v[3] if a >= 0}); na = {a: i for i, a in enumerate(used)}
        ul = sorted({d['a'][a][0] for a in used}); nl = {l: i for i, l in enumerate(ul)}
        d['a'] = [[nl[d['a'][a][0]], *d['a'][a][1:]] for a in used]; d['l'] = [d['l'][l] for l in ul]
        for _, v in rows: v[3] = [na[a] if a >= 0 else a for a in v[3]]
        if '-n' not in sys.argv and b in B: json.dump(d, open(f'data/b/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    if '-n' not in sys.argv: json.dump(P, open('data/passages.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('resolved', sum(done.values()), 'left', len(left), sum(left.values()))
    json.dump([[*k, n] for k, n in done.most_common()], open('/tmp/rare.json', 'w'), ensure_ascii=False)
    print(' '.join(f'{w}:{n}{where[w]}' if '-v' in sys.argv else f'{w}:{n}' for w, n in left.most_common()))
if __name__ == '__main__': main()
