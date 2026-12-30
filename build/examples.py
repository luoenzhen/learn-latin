"""Puts the example sentences of examples.txt in the word lists. Every course word has one, read against its meaning by hand.
The form of the word stands between stars in the Latin and in the English, and the page marks both.
Run from the root of the repository after count.py and tidy.py. It stops nothing but prints "check" where
 the sentence is not in the library, the library gives the marked form to another word, or a mark is missing."""
import json, re
BK = {}
W = lambda s: re.findall(r'[^\W\d_]+', s.lower())
def book(b):
    if b not in BK: BK[b] = json.load(open(f'data/b/{b}.json'))
    return BK[b]
def find(b, ch, la):
    """the words the library gives to the marked form, and the English of the verse"""
    d = book(b); w = W(la.replace('*', '')); at = len(W(la.split('*')[0])); o = []
    for c, vs in d['ch']:
        if ch and str(c).replace('.', '-') != ch: continue
        for v in vs:
            t = W(v[1])
            for i in range(len(t) - len(w) + 1):
                if t[i:i + len(w)] == w and v[3][i + at] >= 0: o.append((d['l'][d['a'][v[3][i + at]][0]][2], v[2] if len(v) > 2 else ''))
    return o
def main():
    X = {}; n = own = 0; bad = []
    for l in open('build/examples.txt', encoding='utf-8'):
        if l[0] != '#': r = l.rstrip('\n').split('|'); X[int(r[0])] = r[1:]
    for s in range(1, 6):
        f = f'data/w{s}.json'; t = open(f, encoding='utf-8').read(); L = json.loads(t)
        for r in L:
            if r[0] not in X: bad.append((r[0], r[1], 'no example')); continue
            la, en, ref, b, c = X[r[0]]; r[5] = [la, en, ref, b, int(c) if c.isdigit() else c]; q = find(b, c, la)
            if la.count('*') != 2 or en.count('*') < 2 or en.count('*') % 2: bad.append((r[0], r[1], 'marks', la, en))
            if not q: bad.append((r[0], r[1], 'not in the library', la))
            elif r[0] not in [x for x, _ in q]: bad.append((r[0], r[1], 'another word', la))
            elif ':' in ref and not any(en.replace('*', '') in e for _, e in q): own += 1; print('own English:', r[0], ref, en, '|', q[0][1])
        z = json.dumps(L, ensure_ascii=False, separators=(',', ':'))
        if z != t: n += 1; open(f, 'w', encoding='utf-8').write(z)
    print(len(X), 'examples,', n, 'lists changed,', own, 'Bible examples with English of their own'); [print('check:', *b) for b in bad]
main()
