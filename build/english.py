"""Corrects the English Bible: the first source had many scanning errors ("tile" for "the", "Basin" for "Rasin").
Usage, from the root of the repository: python3 build/english.py path/to/verses.json
verses.json comes from github.com/isaacronan/douay-rheims-json (Project Gutenberg, public domain)."""
import json, re, sys, collections, difflib
A = json.load(open(sys.argv[1])); I = json.load(open('data/index.json')); log = len(sys.argv) > 2
X = collections.defaultdict(dict)
for v in A: X[v['booknumber'], v['chapternumber']][v['versenumber']] = re.sub(r'\s+', ' ', v['text']).strip()
WD = re.compile(r"[A-Za-z']+|[^A-Za-z']+")
low = lambda s: re.findall('[a-z]+', s.lower())
F = collections.Counter(w for v in A for w in low(v['text']))
books = [(i + 1, b[0], json.load(open(f'data/b/{b[0]}.json'))) for i, b in enumerate(I['b'])]
G = collections.Counter(w for _, _, d in books for _, vs in d['ch'] for v in vs for w in low(v[2]))
SKIP = {('Mc', 2, 15), ('Jo', 16, 1), ('Lv', 23, 18), ('Rom', 4, 7), ('Ez', 41, 9)}  # the second edition repeats words here
TAKE = {('4Rg', 10, 5), ('Jdc', 7, 18), ('Job', 31, 40), ('Eph', 4, 19), ('1Mcc', 9, 54)}
FIX = {('Jr', 8, 10): ('will I will give', 'I will give'), ('Sir', 20, 2): ('devour', 'deflour'), ('Esr', 10, 29): ('Seal', 'Saal'), ('Gal', 4, 13): ('know, how, how', 'know, how'),
 ('Ps', 15, 10): ('wilt then give', 'wilt thou give'), ('Ps', 34, 8): (' and let the net which he hath hidden catch him: and let', ' and let'), ('Ps', 42, 3): ('Sent forth', 'Send forth')}
n = collections.Counter(); notes = []
def words(t): return sum(x[0].isalpha() for x in t)
def merge(a, b, safe=False):
    """b is the cleaner text; keep a word of a only where b's own word looks like a slip"""
    p, q = WD.findall(a), WD.findall(b); out = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, p, q, autojunk=False).get_opcodes():
        if op == 'replace' and j - i == l - k:
            for x, y in zip(p[i:j], q[k:l]):
                fx, fy = F[x.lower()] + G[x.lower()], F[y.lower()] + G[y.lower()]
                slip = y[0].isalpha() and x[0].isalpha() and F[y.lower()] <= 2 and G[y.lower()] <= 1 and F[x.lower()] >= 20
                if slip: notes.append((a[:40], x, y, 'kept', x))
                out.append(x if slip else y)
        elif op == 'equal': out += q[k:l]
        elif safe or words(p[i:j]) > words(q[k:l]): out += p[i:j]
        else: out += q[k:l]
    return ''.join(out)
for bi, b, d in books:
    for c, vs in d['ch']:
        x = X.get((bi, c), {}); full = b == 'Est' and c > 10
        for v in vs:
            t = x.get(v[0], '')
            if full and t: v[2] = t; n['filled'] += 1; continue
            if not t or not v[2] or v[2] == '^': n['left'] += 1; continue
            ratio = lambda t: difflib.SequenceMatcher(None, low(v[2]), low(t), autojunk=False).ratio()
            r = ratio(t)
            if r < .7: # the two editions sometimes divide the verses differently
                r, t = max((ratio(x[k]), x[k]) for k in x if abs(k - v[0]) <= 2)
            if r > .8 and abs(len(low(v[2])) - len(low(t))) <= max(2, .12 * len(low(t))):
                m = merge(v[2], t)
                if m != v[2]: n['changed'] += 1; v[2] = m
            else:
                n['differs'] += 1
                sm = difflib.SequenceMatcher(None, low(v[2]), low(t), autojunk=False).get_opcodes()
                fuller = sm[-1][0] == 'equal' and all(o in ('equal', 'insert') or (o == 'replace' and j - i == l - k <= 2) for o, i, j, k, l in sm) and (b, c, v[0]) not in SKIP
                if fuller or (b, c, v[0]) in TAKE or (r > .55 and len(low(t)) == len(low(v[2]))): v[2] = t; n['fuller'] += 1; continue
                m = merge(v[2], t, True) if r > .8 else v[2]
                if m != v[2]: v[2] = m; n['repaired'] += 1
                if log and not (t.startswith(v[2]) or abs(len(v[2]) - len(t)) < 12): print('DIFF', b, c, v[0], round(r, 2), '\n   ', v[2], '\n   ', t, '\n   ', v[1])
        V = {v[0]: v for v in vs}
        for (k, cc, i), (x1, x2) in FIX.items():
            if (k, cc) == (b, c):
                if x1 in V[i][2]: V[i][2] = V[i][2].replace(x1, x2)
        if (b, c) == ('Act', 8) and V[8][2].startswith('And many'):
            V[7][2] += ' ' + V[8][2]; m = re.match(r'(There was therefore great joy in that city\.) (.*)', V[9][2]); V[8][2], V[9][2] = m[1], m[2]
        if (b, c) == ('Tob', 7) and V[4][2].startswith('But they said'):
            V[3][2] += ' ' + V[4][2]; m = re.match(r'(And Raguel went .*?), said: (.*)', V[7][2])
            V[4][2], V[5][2], V[6][2], V[7][2] = V[5][2], V[6][2], m[1], 'Said: ' + m[2]
    json.dump(d, open(f'data/b/{b}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# the same verses appear as examples and as passages
E = {(b, c, v[0]): v for _, b, d in books for c, vs in d['ch'] for v in vs}
for k in range(1, 6):
    L = json.load(open(f'data/w{k}.json')); T = {}
    for r in L:
        e = r[5]
        if e and e[4] != '': e[1] = E[e[3], e[4], int(e[2].split(':')[1])][2]
    json.dump(L, open(f'data/w{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
P = json.load(open('data/passages.json'))
for t in P.values():
    if t['k'] == 'bible':
        for l in t['L']: l[2] = E[t['b'][0], t['b'][1], l[0]][2]
json.dump(P, open('data/passages.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(n)
if log:
    for x in notes: print(x)
