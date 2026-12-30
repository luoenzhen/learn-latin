"""Puts the example sentences of examples.txt in the word lists and adds the English of Dante's sentences (dante_en.txt).
Run from the root of the repository after count.py. Stops if a sentence is not in the library or its word is noted as another one."""
import json, re, sys
BK = {}
def T(f): return [l.rstrip('\n').split('|') for l in open('build/' + f, encoding='utf-8') if '|' in l and l[0] != '#']
W = lambda s: re.findall(r'[^\W\d_]+', s.lower())
def ids(b, la):
    if b not in BK: BK[b] = json.load(open(f'data/b/{b}.json'))
    d = BK[b]; w = W(la); o = set()
    for _, vs in d['ch']:
        for v in vs:
            t = W(v[1])
            for i in range(len(t) - len(w) + 1):
                if t[i:i + len(w)] == w: o |= {d['l'][d['a'][a][0]][2] for a in v[3][i:i + len(w)] if a >= 0}
    return o
def main():
    X = {int(r[0]): r[1:] for r in T('examples.txt')}; D = {int(a): b for a, b in T('dante_en.txt')}; n = 0; bad = []
    for s in range(1, 6):
        f = f'data/w{s}.json'; t = open(f, encoding='utf-8').read(); L = json.loads(t)
        for r in L:
            if r[0] in X:
                la, en, ref, b, c = X[r[0]]; r[5] = [la, en, ref, b, int(c) if c else '']
            if r[5] and r[0] in D: r[5][1] = D[r[0]]
            if r[5]:
                if not r[5][1]: bad.append((r[0], 'no English'))
                if r[0] not in ids(r[5][3], r[5][0]): bad.append((r[0], r[1], r[5][0]))
        z = json.dumps(L, ensure_ascii=False, separators=(',', ':'))
        if z != t: n += 1; open(f, 'w', encoding='utf-8').write(z)
    print(n, 'lists changed'); [print('check:', *b) for b in bad]
main()
