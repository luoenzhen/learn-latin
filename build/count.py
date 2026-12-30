"""Counts again how often each course word stands in the Bible and in Dante, after the notes in data/b or data/passages.json have changed.
Run from the root of the repository, last of the data scripts. Names do not count as words to be learned."""
import json, glob, collections
DW = ('Mon', 'DVE', 'Epi', 'Egl', 'Que')
def name(l): return l[2] < 0 and (l[1] == 'name' or l[1].startswith('name: '))
def put(f, d): json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
def main():
    I = json.load(open('data/index.json')); W = [json.load(open(f'data/w{s}.json')) for s in range(1, 6)]
    stage = {r[0]: s for s, w in enumerate(W, 1) for r in w}; N = [collections.Counter(), collections.Counter()]; tot = [0, 0]; old = [dict(I)[k] for k in ('tot', 'cum')]
    def ready(units):  # the stage after which nine running words in ten are known
        c = collections.Counter()
        for l, a, vs in units:
            for v in vs:
                for q in v[3]:
                    if q >= 0: x = l[a[q][0]]; c[0 if name(x) else stage.get(x[2], 6)] += 1
        t = sum(c.values()); k = c[0]
        for s in range(1, 6):
            k += c[s]
            if k / t >= .9: return s
        return 0
    B = {f[7:-5]: json.load(open(f)) for f in glob.glob('data/b/*.json')}
    for b, d in B.items():
        i = b in DW
        for _, vs in d['ch']:
            for v in vs:
                for q in v[3]:
                    if q >= 0:
                        l = d['l'][d['a'][q][0]]
                        if not name(l): tot[i] += 1; N[i][l[2]] += 1
    for w in W:
        for r in w: r[6], r[7] = N[0][r[0]], N[1][r[0]]
    cum = []; x = y = 0
    for w in W: x += sum(r[6] for r in w); y += sum(r[7] for r in w); cum.append([round(x / tot[0], 4), round(y / tot[1], 4)])
    I['tot'] = tot; I['cum'] = cum; n = len(I['n']); I['n'] = [N[0][i] for i in range(n)]; I['dn'] = [N[1][i] for i in range(n)]
    for r in I['b']: d = B[r[0]]; s = ready([(d['l'], d['a'], [v for _, vs in d['ch'] for v in vs])]); r[3] != s and print(r[0], 'stage', r[3], '>', s); r[3] = s
    for r in I['d']: d = B[r[0]]; r[4] = ready([(d['l'], d['a'], [v for _, vs in d['ch'] for v in vs])])
    T = json.load(open('data/texts.json')); P = json.load(open('data/passages.json'))
    for t in T:
        p = P[t['id']]
        if 'l' not in p: continue
        K = collections.Counter(); o = 0
        for L in p['L']:
            for q in L[3]:
                if q < 0: o += 1; continue
                l = p['l'][p['a'][q][0]]
                if name(l): continue
                if l[2] < 0: o += 1
                else: K[l[2]] += 1
        t['w'] = [x for z in K.items() for x in z]; t['o'] = o
    print('before', old, 'now', [tot, cum])
    put('data/index.json', I); put('data/texts.json', T)
    for s, w in enumerate(W, 1): put(f'data/w{s}.json', w)
if __name__ == '__main__': main()
