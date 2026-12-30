"""Joins library words that stand under two headings (adpendo and appendō, basis from two sources) into the better one, and corrects meanings (glosses.txt).
Run from the root of the repository after rare.py and before tags.py. -n prints the changes only."""
import json, re, glob, sys, collections
DW = ('Mon', 'DVE', 'Epi', 'Egl', 'Que')
PRE = (('adp','app'),('adf','aff'),('adc','acc'),('adqu','acqu'),('adl','all'),('adt','att'),('ads','ass'),('adgr','aggr'),('inm','imm'),('inp','imp'),('inb','imb'),('inl','ill'),('inr','irr'),('conl','coll'),('conp','comp'),('conb','comb'),('conm','comm'),('conr','corr'),('obp','opp'),('subm','summ'),('subf','suff'),('exs','ex'))
bare = lambda s: s.translate(str.maketrans('āēīōūȳĀĒĪŌŪ', 'aeiouyAEIOU'))
first = lambda h: re.split('[ ,]', h)[0]
def key(h):
    h = bare(first(h)).lower()
    for a, b in PRE:
        if h.startswith(a): return b + h[len(a):]
    return h
# different words that are written alike
KEEP = set('certo malus os liber furor praedico colo expolio suspicio serus rudis verus mando fundo ligo colligo susurro communio vulgo tuto tutor formido caligo praedo femur satio sero levis edo grossus pelagus perpetuo tridens artus vocalis eo mos adversum contemptus castus limus appello seco est consolido far hai tus fretus minor adsum assum salio crassus rufus clemens plus thau cor'.split())
def cls(h, T):
    p = [x.strip() for x in h.split(',')]
    if len(p) > 1:
        q = p[1]
        if q.endswith(('āre', 'ārī')): return 'v1'
        if q.endswith(('ēre', 'ērī')): return 'v2'
        if q.endswith(('īre', 'īrī')): return 'v4'
        if q.endswith('ere') and p[0][-1] in 'ōo' or q.endswith('ī') and p[0].endswith('or') and 'sum' in h: return 'v3'
    t = T.most_common(1)[0][0]
    if t == 'v' and p[0][-1:] in 'ōo' or p[0].endswith('or') and t == 'v': return 'v?'
    if t in 'na': return t
    return t
def good(k):  # the better heading: of the course, then with all its parts, then with the shorter meaning
    h, g, n = k; p = h.split(',')
    return (n >= 0, any(x.strip().endswith(('re', 'rī')) for x in p) or len(p) > 1, h[0].islower(), bare(first(h)).lower() == key(h), len(p), bool(re.search('[āēīōūȳ]', h)), not re.search('[/|;:]', g), -len(g))
def main():
    dry = '-n' in sys.argv; B = {f: json.load(open(f)) for f in sorted(glob.glob('data/b/*.json'))}
    N = collections.Counter(); TG = collections.defaultdict(collections.Counter)
    for d in B.values():
        for _, vs in d['ch']:
            for v in vs:
                for a in v[3]:
                    if a >= 0: k = tuple(d['l'][d['a'][a][0]]); N[k] += 1; TG[k][d['a'][a][1][:1]] += 1
    G = collections.defaultdict(list)
    for k in N:
        if not k[1].startswith(('name', 'a word in')) and not re.match('[^,(]+ [^(]', k[0].split(',')[0]): G[key(k[0])].append(k)
    to = {}
    for g, L in G.items():
        if len(L) < 2 or g in KEEP: continue
        C = collections.defaultdict(list)
        for k in L: C[cls(k[0], TG[k])].append(k)
        V = [c for c in C if re.match(r'v\d', c)]
        for c in list(C):
            if c == 'v?' and len(V) == 1 or c in 'd-e' and len(C) == 2 and len(C[c]) == 1 and C[c][0][0].endswith('ō') and V: C[V[0]] += C.pop(c)
        if 'n' in C and 'a' in C and len({k[1] for k in C['n'] + C['a']}) < len(C['n'] + C['a']) and max(good(k) for k in C['a']) [0:2] >= (0, 1): C['a'] += C.pop('n')
        if len(C) == 2 and not V:
            for c in list(C):
                if c in '-e' and len(C) == 2: o = next(x for x in C if x != c); C[o] += C.pop(c)
        for c, K in C.items():
            if len({k[2] for k in K if k[2] >= 0}) > 1: continue
            b = max(K, key=good)
            for k in K:
                if k != b: to[k] = b
    X = {}; TB = lambda f: [l.rstrip('\n').split('|') for l in open('build/' + f, encoding='utf-8') if '|' in l and l[0] != '#']
    for r in TB('glosses.txt'):
        if r[0] in X and X[r[0]] != r[1:]: print('check: twice in glosses.txt:', r[0])
        X[r[0]] = r[1:]
    W = {}
    for s in range(5, 0, -1):
        for r in json.load(open(f'data/w{s}.json')): W[r[1].split(',')[0], (r[1] + ', ').split(',')[1].strip()] = (r[1], r[3], r[0])
    NH = {r[0]: r[1:] for r in TB('nameheads.txt')}; hit = collections.defaultdict(set)
    def right(y):  # the meaning and heading as glosses.txt has them, by the full heading or by its first part(s)
        h, g, n = y
        if n >= 0: return y
        if h in NH and (g.startswith('name') or h == NH[h][0]) or h in NH and h not in X and first(h) not in X:
            z = NH[h]; e = z[1] if len(z) > 1 and z[1] else g[6:] if g.startswith('name: ') else ''; hit['*' + h].add(h)
            return z[0], 'name: ' + e if e else 'name', -1
        if g.startswith(('name', 'a word in')): return y
        p = h.split(',')
        for i in range(len(p), 0, -1):
            k = ','.join(p[:i])
            if k in X:
                hit[k].add(h); z = X[k]; h2 = z[1] if len(z) > 1 and z[1] else h
                w = W.get((h2.split(',')[0], (h2 + ', ').split(',')[1].strip())) if h2 != h else None
                return w or (right((h2, z[0], -1)) if h2 != h else (h, z[0], -1))
        g2 = re.sub(r'^[|\s]+', '', g); g2 = re.sub(r'(^|[;,/] ?)[A-Z]:\s*', r'\1', g2); g2 = re.sub(r'\bw/ ?', 'with ', g2.replace('w/out', 'without')); g2 = re.sub(r'\bsb\b\.?', 'somebody', g2)
        return h, g2.strip(), -1
    if dry:
        for k, b in sorted(to.items(), key=lambda x: -N[x[0]]): print(N[k], k[0], f'"{k[1][:22]}"', '>', b[0], f'"{b[1][:22]}"', b[2] if b[2] >= 0 else '')
    n = 0; D = collections.Counter()
    for f, d in B.items():
        for i, x in enumerate(d['l']):
            y = to.get(tuple(x), tuple(x))
            y = right(y)
            if y != tuple(x): d['l'][i] = list(y); n += 1; D[tuple(x), y] += 1
        if not dry: json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    n2 = 0; seen = set(); N2 = collections.defaultdict(list)
    for r in TB('names2.txt'): N2[r[0], r[1]].append(r[2:])
    for f, d in B.items():
        if f[7:-5] in DW: continue
        for c, vs in d['ch']:
            for v in vs:
                for i, (m, a) in enumerate(zip(re.finditer(r'[^\W\d_]+', v[1]), v[3])):
                    if a < 0 or not m.group()[0].isupper(): continue
                    li, t, g = d['a'][a]; x = d['l'][li]
                    for lat, en, where in N2.get((m.group(), first(x[0])), ()) if not x[1].startswith('name') else ():
                        if where not in ('', '!') and where != f'{f[7:-5]} {c}:{v[0]}' or not where and (not m.start() or re.search(r'[.?!:»”"]\W*$|/\W*$', v[1][:m.start()])): continue
                        e = next((l for l in d['l'] if l[1].startswith('name') and bare(first(l[0])) == bare(lat)), None) or [lat, 'name: ' + en if en != bare(lat) else 'name', -1]
                        if e not in d['l']: d['l'].append(e)
                        k = [d['l'].index(e), t if t[0] == 'n' else 'n', g]
                        if k not in d['a']: d['a'].append(k)
                        v[3][i] = d['a'].index(k); n2 += 1; seen.add((m.group(), first(x[0])))
                        if '-m' in sys.argv: print(m.group(), x[0], f'{f[7:-5]} {c}:{v[0]}', '|', v[1][max(0, m.start() - 25):m.end() + 15], '>', e)
        if not dry: json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(n2, 'words are names', [k for k in N2 if k not in seen] if '-u' in sys.argv else '')
    if '-d' in sys.argv: print('\n'.join(f'{a[0]}~{a[1]}~{b[0]}~{b[1]}~{b[2]}' for a, b in D))
    print(len(to), 'headings joined,', n, 'entries changed; not in the library:', len([x for x in X if x not in hit]))
    if '-u' in sys.argv: print([x for x in X if x not in hit], [x for x in NH if '*' + x not in hit])
    for k, v in hit.items():
        if len(v) > 1: print('check:', k, 'stands for', sorted(v))
if __name__ == '__main__': main()
