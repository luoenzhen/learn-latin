"""Gives the course passages the same word notes as the library has for those verses. Run from the root of the repository last of the note scripts. -n prints the changes only."""
import json, re, sys
WORD = r'[^\W\d_]+'
def main():
    dry = '-n' in sys.argv; P = json.load(open('data/passages.json')); n = 0; miss = []
    for k, t in P.items():
        if 'l' not in t or t['k'] == 'italian' or not t.get('b'): continue
        d = json.load(open(f"data/b/{t['b'][0]}.json")); V = {}
        for _, vs in d['ch']:
            for v in vs: V.setdefault(v[1], v)
        A = []; a2 = {}
        for v in t['L']:
            u = V.get(v[1]); old = [t['a'][a] if a >= 0 else None for a in v[3]]
            if not u or len(u[3]) != len(old): miss.append(f'{k} {v[0]}'); new = [o and [t['l'][o[0]], *o[1:]] for o in old]
            else: new = [[d['l'][d['a'][a][0]], *d['a'][a][1:]] if a >= 0 else None for a in u[3]]
            r = []
            for w, o, e in zip(re.findall(WORD, v[1]), old, new):
                x = o and [t['l'][o[0]], *o[1:]]
                if x and e and x[2] > e[2]: e = [e[0], *x[1:]]  # a note made by a person stays
                if x != e:
                    n += 1
                    if dry: print(k, v[0], w, x, '>', e)
                if e is None: r.append(-1); continue
                q = json.dumps(e, ensure_ascii=False)
                if q not in a2: a2[q] = len(A); A.append(e)
                r.append(a2[q])
            v[3] = r
        L = []; l2 = {}
        for e in A:
            q = tuple(e[0])
            if q not in l2: l2[q] = len(L); L.append(e[0])
            e[0] = l2[q]
        t['l'] = L; t['a'] = A
    if not dry: json.dump(P, open('data/passages.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(n, 'notes of the passages changed; verses not found in the library:', miss)
if __name__ == '__main__': main()
