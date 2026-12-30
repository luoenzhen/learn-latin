"""Removes printing slips from the English Bible: a doubled word, a full stop inside a sentence, a stray comma, Hebrew letter names in Psalm 118.
Run from the root of the repository after english.py; running it twice changes nothing more."""
import json, re
LET = 'BETH|GIMEL|DALETH|HE|VAU|ZAIN|HETH|TETH|JOD|CAPH|LAMED|MEM|NUN|SAMECH|AIN|PHE|SADE|COPH|RES|SIN|TAU'
KEEP = {('Est', 2, 9), ('Jo', 21, 23), ('Rom', 14, 6), ('2Cor', 5, 4), ('Mt', 27, 63)}  # the word is rightly there twice
FIX = {('Lv', 6, 22): ('it shall he wholly', 'it shall be wholly'), ('Mc', 16, 16): ('shall he condemned', 'shall be condemned'), ('Job', 7, 20): ('and am I am become', 'and I am become'),
 ('Zach', 6, 12): ('a shall build', 'and shall build'), ('Lc', 10, 39): ('who, who', 'who'), ('Lc', 12, 43): ('whom, whom', 'whom'), ('Lc', 13, 33): ('to-morrow morrow', 'to-morrow'), ('Jo', 10, 33): ('being a, man', 'being a man'),
 ('Mt', 18, 24): ('one as brought', 'one was brought'), ('Ps', 24, 20): ('Deep thou my soul', 'Keep thou my soul'), ('Jo', 5, 41): ('I receive not glory not from men', 'I receive glory not from men'),
 ('Ps', 118, 165): ('stumbling. block', 'stumbling block'), ('Ps', 84, 14): ('and ,shall', 'and shall'), ('Jr', 13, 10): ('girdle ,which', 'girdle, which'), ('Jr', 36, 8): ('prophet ,had', 'prophet had')}
def tidy(b, c, v, e):
    if (b, c, v) in FIX: e = e.replace(*FIX[b, c, v])
    if b == 'Ps' and c == 118: e = re.sub(rf' ({LET})\.?$', '', e)
    if (b, c, v) not in KEEP: e = re.sub(r'\b(\w+) \1\b', r'\1', e)
    return re.sub(r'(?<=[a-z])\. (?=[a-z])', ', ', e)
if __name__ == '__main__':
    put = lambda f, d: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    n = 0
    for b in json.load(open('data/index.json'))['b']:
        f = f'data/b/{b[0]}.json'; d = json.load(open(f)); k = n
        for c, vs in d['ch']:
            for v in vs:
                e = tidy(b[0], c, v[0], v[2])
                if e != v[2]: n += 1; print(b[0], c, v[0], '|', e if len(e) < 160 else e[:160] + '…'); v[2] = e
        if n > k: put(f, d)
    P = json.load(open('data/passages.json'))
    for t in P.values():
        if t['k'] == 'bible':
            for l in t['L']: l[2] = tidy(t['b'][0], t['b'][1], l[0], l[2])
    put('data/passages.json', P); print(n, 'verses')
