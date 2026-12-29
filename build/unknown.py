"""Finds entries for words of the Bible that the first analysis left without a meaning, by building the forms of all known headwords.
Run from the root of the repository, before fix.py."""
import json, glob, re, collections, unicodedata, itertools, os, sys
def bare(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower()
def key(s):
    s = bare(s).replace('j', 'i').replace('v', 'u')
    for a, b in (('haered', 'hered'), ('coena', 'cena'), ('poen', 'paen'), ('exs', 'ex'), ('sepulchr', 'sepulcr'), ('praeli', 'proeli'), ('obedi', 'oboedi'), ('intellig', 'intelleg'), ('neglig', 'negleg'), ('tenta', 'tempta'), ('annunt', 'adnunt'), ('ass', 'ads'), ('aff', 'adf'), ('all', 'adl'), ('app', 'adp'), ('acc', 'adc'), ('imm', 'inm'), ('imp', 'inp'), ('ill', 'inl'), ('irr', 'inr'), ('coll', 'conl'), ('comb', 'conb'), ('comp', 'conp'), ('comm', 'conm'), ('corr', 'conr'), ('subi', 'subii'), ('obst', 'opst'), ('adii', 'adi'), ('abii', 'abi'), ('coni', 'coni'), ('iicie', 'icie')):
        if s.startswith(a): s = b + s[len(a):]; break
    return s.replace('iici', 'ici').replace('iicie', 'icie')
P6 = ['1s', '2s', '3s', '1p', '2p', '3p']
def six(stem, ends, t): return [(stem + e, 'v' + p + t) for p, e in zip(P6, ends.split())]
CASE = 'n g d a b'.split()
def decl(stem, sg, pl, pre, g):
    out = []
    for num, ends in (('s', sg), ('p', pl)):
        for c, e in zip(CASE, ends.split()):
            if e != '.': out.append((stem + e.replace('_', ''), f'{pre}-{num}---{g}{c}'))
    return out
def adj12(s, pre): return decl(s, 'us i o um o', 'i orum is os is', pre, 'm') + decl(s, 'a ae ae am a', 'ae arum is as is', pre, 'f') + decl(s, 'um i o um o', 'a orum is a is', pre, 'n')
def adj3(s, pre, nom=None): return ([(nom, f'{pre}-s---mn')] if nom else []) + decl(s, ('. ' if nom else 'is ') + 'is i em i', 'es ium ibus es ibus', pre, 'm') + [(s + 'e', f'{pre}-s---' + ('mb' if nom else 'na'))] + decl(s, '. . . . .', 'ia ium ibus ia ibus', pre, 'n')
def part(s, head):  # tags follow the ones in the data: v-sppamn
    o = []
    for w, t in adj3(s + 'nt', 'v', s + 'ns'): o.append((w, 'v-' + t[2] + 'ppa' + t[-2:]))
    return o
def verb(h):
    h = re.sub(r'\s*\(.*?\)', '', h); p = [bare(x.strip()) for x in h.split(',')]
    if len(p) < 2 or not re.search(r'(re|ri|i|sse|et)$', p[1]) or not p[0].endswith(('o', 'or')): return []
    a, inf = p[0], p[1]; raw = [x.strip() for x in h.split(',')][1]; dep = a.endswith('or'); o = []
    if a.endswith(('sum', 'fero')) or inf.endswith('sse') or a in ('fio', 'uolo', 'volo', 'nolo'): 
        if a.endswith('fero'):
            s = a[:-1]; o += [(s + e, 'v' + t) for e, t in (('o', '1spia'), ('s', '2spia'), ('t', '3spia'), ('imus', '1ppia'), ('tis', '2ppia'), ('unt', '3ppia'), ('tur', '3spip'), ('untur', '3ppip'), ('re', '--pna'), ('ri', '--pnp'), ('te', '2ppma'))]; c = 3; s2 = s
            pres = s2
        else: return []
    elif a.endswith('eo') and raw.endswith('īre'):
        s = a[:-2]; c = 0
        o += six(s, 'eo is it imus itis eunt', 'pia') + six(s, 'ibam ibas ibat ibamus ibatis ibant', 'iia') + six(s, 'ibo ibis ibit ibimus ibitis ibunt', 'fia') + six(s, 'eam eas eat eamus eatis eant', 'psa') + six(s, 'irem ires iret iremus iretis irent', 'isa') + [(s + 'ire', 'v--pna'), (s + 'i', 'v2spma'), (s + 'ite', 'v2ppma'), (s + 'iens', 'v-sppamn')] + [(w, 'v-' + t[2] + 'ppa' + t[-2:]) for w, t in adj3(s + 'eunt', 'v')]
        o += six(s, 'iam ies iet iemus ietis ient', 'fia')
    else:
        if raw.endswith(('āre', 'ārī')) or a in ('do', 'circumdo'): c = 1; s = inf[:-3]
        elif raw.endswith(('ēre', 'ērī')): c = 2; s = inf[:-3]
        elif raw.endswith(('īre', 'īrī')): c = 4; s = inf[:-3]
        elif a.endswith(('io', 'ior')): c = 5; s = a[:-3] if dep else a[:-2]
        elif inf.endswith(('ere', 'i')): c = 3; s = a[:-2] if dep else a[:-1]
        else: return []
    if c:
        E = {1: ('o as at amus atis ant', 'abam abas abat abamus abatis abant', 'abo abis abit abimus abitis abunt', 'em es et emus etis ent', 'are', 'a', 'ate', 'a', 'and', 'or aris atur amur amini antur', 'abar abaris abatur abamur abamini abantur', 'abor aberis abitur abimur abimini abuntur', 'er eris etur emur emini entur', 'ari'),
             2: ('eo es et emus etis ent', 'ebam ebas ebat ebamus ebatis ebant', 'ebo ebis ebit ebimus ebitis ebunt', 'eam eas eat eamus eatis eant', 'ere', 'e', 'ete', 'e', 'end', 'eor eris etur emur emini entur', 'ebar ebaris ebatur ebamur ebamini ebantur', 'ebor eberis ebitur ebimur ebimini ebuntur', 'ear earis eatur eamur eamini eantur', 'eri'),
             3: ('o is it imus itis unt', 'ebam ebas ebat ebamus ebatis ebant', 'am es et emus etis ent', 'am as at amus atis ant', 'ere', 'e', 'ite', 'e', 'end', 'or eris itur imur imini untur', 'ebar ebaris ebatur ebamur ebamini ebantur', 'ar eris etur emur emini entur', 'ar aris atur amur amini antur', 'i'),
             5: ('io is it imus itis iunt', 'iebam iebas iebat iebamus iebatis iebant', 'iam ies iet iemus ietis ient', 'iam ias iat iamus iatis iant', 'ere', 'e', 'ite', 'ie', 'iend', 'ior eris itur imur imini iuntur', 'iebar iebaris iebatur iebamur iebamini iebantur', 'iar ieris ietur iemur iemini ientur', 'iar iaris iatur iamur iamini iantur', 'i'),
             4: ('io is it imus itis iunt', 'iebam iebas iebat iebamus iebatis iebant', 'iam ies iet iemus ietis ient', 'iam ias iat iamus iatis iant', 'ire', 'i', 'ite', 'ie', 'iend', 'ior iris itur imur imini iuntur', 'iebar iebaris iebatur iebamur iebamini iebantur', 'iar ieris ietur iemur iemini ientur', 'iar iaris iatur iamur iamini iantur', 'iri')}[c]
        imp = s + E[4]
        if a.endswith('fero'): imp = s + 're'
        if not dep:
            if not a.endswith('fero'): o += six(s, E[0], 'pia') + [(imp, 'v--pna'), (s + E[5], 'v2spma'), (s + E[6], 'v2ppma')] + six(s, E[9], 'pip')[:1] + six(s, E[9], 'pip')[1:]
            o += six(s, E[1], 'iia') + six(s, E[2], 'fia') + six(s, E[3], 'psa') + [(imp + x, 'v' + p + 'isa') for p, x in zip(P6, 'm s t mus tis nt'.split())]
            o += [(s + {1: 'ato', 2: 'eto', 3: 'ito', 5: 'ito', 4: 'ito'}[c], 'v2sfma')]
        else: o += six(s, E[9], 'pip') + [(imp, 'v2spmp')]
        o += six(s, E[10], 'iip') + six(s, E[11], 'fip') + six(s, E[12], 'psp') + [(s + E[13], 'v--pnp')] + [(imp + x, 'v' + p + 'isp') for p, x in zip(P6, 'r ris tur mur mini ntur'.split())]
        o += part(s + E[7], h)
        for w, t in adj12(s + E[8], 'v'): o.append((w, 'v-' + t[2] + 'pgp' + t[-2:]))
    pf = p[2] if len(p) > 2 else ''; pp = p[3] if len(p) > 3 else ''
    if pf.endswith(' sum'): pp = pf[:-6] + 'um'; pf = ''
    if pf.endswith('i'):
        for q in {pf[:-1]} | ({pf[:-2]} if pf.endswith(('avi', 'evi', 'ivi')) else set()) | ({pf[:-2] + 'v'} if pf.endswith('ii') else set()):
            sy = q != pf[:-1] and not q.endswith('v')
            if not sy or q[-1] == 'i': o += six(q, 'i isti it imus istis erunt', 'ria') + [(q + 'ere', 'v3pria'), (q + 'isse', 'v--rna')]
            if sy and q[-1] != 'i': o += [(q + 'sti', 'v2sria'), (q + 'stis', 'v2pria'), (q + 'runt', 'v3pria'), (q + 'sse', 'v--rna')]
            e = '' if sy and q[-1] != 'i' else 'e'; b2 = 'i' if e else ''
            o += six(q + e, 'ram ras rat ramus ratis rant', 'lia') + six(q + e, 'rim ris rit rimus ritis rint', 'rsa') + [(q + e + 'ro', 'v1stia')] + six(q + b2, 'ssem sses sset ssemus ssetis ssent', 'lsa')
    if pp.endswith('um'):
        for w, t in adj12(pp[:-2], 'v'): o.append((w, 'v-' + t[2] + 'rpp' + t[-2:]))
        if not pp.endswith('urum'):
            for w, t in adj12(pp[:-2] + 'ur', 'v'): o.append((w, 'v-' + t[2] + 'fpa' + t[-2:]))
        o.append((pp, 'v--u--')) if False else None
    return o
def nominal(h):
    h = re.sub(r'\s*\(.*?\)', '', h); p = [x.strip() for x in h.split(',')]; b = [bare(x) for x in p]; o = []
    if len(p) == 1:
        o = [(b[0], 'd')]
    elif len(p) == 3 and b[1].endswith('a') and b[2].endswith('um'):
        s = b[1][:-1]; o = adj12(s, 'a') + [(b[0], 'a-s---mn')]
        q = s
        o += [(w, t + 's') for w, t in adj12(q + 'issim', 'a')] + [(w, t + 's') for w, t in adj12(b[0] + 'rim', 'a') if b[0].endswith('er')] + [(q + 'e', 'd'), (q + 'ius', 'dc'), (q + 'issime', 'ds')]
        o += [(w, t + 'c') for w, t in decl(q, 'ior ioris iori iorem iore', 'iores iorum ioribus iores ioribus', 'a', 'm') + decl(q, 'ius ioris iori ius iore', 'iora iorum ioribus iora ioribus', 'a', 'n')]
    elif len(p) >= 2 and b[0].endswith('is') and b[1].endswith('e') and not b[1].endswith('ae'):
        s = b[1][:-1]; o = adj3(s, 'a') + [(s + 'iter', 'd'), (s + 'ibus', 'a-p---mb')] + [(w, t + 's') for w, t in adj12(s + 'issim', 'a')]
    elif len(p) == 2:
        n, g = b; r = p[1]
        if g.endswith('arum'): s = g[:-4]; o = decl(s, '. . . . .', 'ae arum is as is', 'n', 'f')
        elif g.endswith('orum'): s = g[:-4]; o = decl(s, '. . . . .', ('a orum is a is' if n.endswith('a') else 'i orum is os is'), 'n', 'n' if n.endswith('a') else 'm')
        elif g.endswith('ium') or g.endswith('um') and n.endswith(('ia', 'es', 'a')): s = re.sub('i?um$', '', g); o = decl(s, '. . . . .', ('ia ium ibus ia ibus' if n.endswith('ia') else 'a um ibus a ibus' if n.endswith('a') else 'es ium ibus es ibus'), 'n', 'n' if n.endswith('a') else 'm')
        elif g.endswith('ae'): o = decl(g[:-2], 'a ae ae am a', 'ae arum is as is', 'n', 'm' if n.endswith('es') else 'f') + ([] if n.endswith('a') else [(n, 'n-s---mn')])
        elif r.endswith('ūs'): o = decl(g[:-2], 'us us ui um u', 'us uum ibus us ibus', 'n', 'm')
        elif g.endswith('ei') and n.endswith('es'): o = decl(g[:-2], 'es ei ei em e', 'es erum ebus es ebus', 'n', 'f')
        elif g.endswith('i'): s = g[:-1]; o = decl(s, 'um i o um o', 'a orum is a is', 'n', 'n') if n.endswith('um') else [(n, 'n-s---mn')] + decl(s, '. i o um o', 'i orum is os is', 'n', 'm') + [(s + 'e', 'n-s---mv')]
        elif g.endswith('is'):
            s = g[:-2]; neu = re.search(r'(men|us|ur|al|ar|e|ma|c|t)$', n) and not re.search(r'(tus|sus)$', n) and n not in ('grus',)
            o = [(n, 'n-s---' + ('n' if neu else 'm') + 'n')] + (decl(s, '. is i . e', 'a um ibus a ibus', 'n', 'n') if neu else decl(s, '. is i em e', 'es um ibus es ibus', 'n', 'm') + [(s + 'ium', 'n-p---mg'), (s + 'im', 'n-s---ma')])
    return o
def forms(h):
    v = verb(h)
    return v if v else nominal(h)
EXTRA = [l.rstrip('\n').split('|') for l in open('build/extra.txt', encoding='utf-8') if '|' in l]
TIDY = {'paul(l)ulum': 'paululum', 'Paul(l)ulum': 'paululum', 'paul(l)isper': 'paulisper', 'paul(l)atim': 'paulātim', 'hiem(p)s': 'hiems, hiemis', 's(e)orsum': 'seorsum', 'Dext(e)ra': 'dextera, dexterae', 'dext(e)ra': 'dextera, dexterae', 'ung(u)o': 'ungō, ungere, ūnxī, ūnctum', 'septiens': 'septiēs', 'faux, faucis': 'faucēs, faucium', 'ex(s)urgo': 'exsurgō, exsurgere, exsurrēxī, exsurrēctum', 'ex(s)ilio': 'exsiliō, exsilīre, exsiluī'}
def main():
    B = {f: json.load(open(f)) for f in glob.glob('data/b/*.json')}
    seen = collections.Counter()
    for d in B.values():
        for x in d['l']:
            h = x[0]
            if h in TIDY: h = TIDY[h]
            h = re.sub(r'jc(?=iō|ere)', 'jic', re.sub(r'\((\w+)\)', r'\1', h) if re.search(r'\w\(', h) else h)
            if h != x[0]: seen[x[0] + ' > ' + h] += 1; x[0] = h
    if '-n' in sys.argv: print(dict(seen))
    lex = {}; use = collections.Counter()
    for f, d in B.items():
        if f[7:-5] in ('Mon', 'DVE', 'Epi', 'Egl', 'Que'): continue
        for vs in (v for _, v in d['ch']):
            for v in vs:
                for a in v[3]:
                    if a >= 0: use[d['a'][a][0], f] += 1
        for i, x in enumerate(d['l']):
            if x[1] and x[1] != 'name': lex[x[0]] = [x, lex.get(x[0], [0, 0])[1] + use[i, f]]
    W = {r[0]: r for s in range(1, 6) for r in json.load(open(f'data/w{s}.json'))}
    for r in W.values():
        if r[1] not in lex: lex[r[1]] = [[r[1], r[3], r[0]], 50]
    for h, g, *_ in EXTRA: lex[h] = [[h, g, -1], 1000]
    T = collections.defaultdict(list)
    for h, (x, n) in lex.items():
        if re.match('(diciō|laciō|dēforiō|reus|sē),?', h) and n < 1000: continue
        for w, t in forms(h): T[key(w)].append((n, h, t))
        if ',' not in h: T[key(h)].append((n, h, 'd'))
    done = collections.Counter(); left = collections.Counter(); where = {}; made = {}
    for f, d in B.items():
        bk = f[7:-5]
        if bk in ('Mon', 'DVE', 'Epi', 'Egl', 'Que'): continue
        L = {x[0]: i for i, x in enumerate(d['l'])}; A = {tuple(a): i for i, a in enumerate(d['a'])}
        for c, vs in d['ch']:
            for v in vs:
                ws = re.findall(r"[^\W\d_]+", v[1])
                for i, (w, a) in enumerate(zip(ws, v[3])):
                    if a < 0: continue
                    x = d['l'][d['a'][a][0]]
                    if x[1] or not w[0].islower(): continue
                    r = None
                    for q in (w, w[:-3] if w.endswith('que') else '', w[:-2] if w.endswith(('ne', 've')) else ''):
                        if q and key(q) in T: r = max(T[key(q)], key=lambda z: (z[0], z[2][0] != 'd')); break
                    if not r: left[w] += 1; where[w] = (bk, c, v[0], x[0]); continue
                    done[w, r[1], r[2]] += 1
                    e = lex[r[1]][0]
                    if e[0] not in L: L[e[0]] = len(d['l']); d['l'].append(list(e))
                    k = (L[e[0]], r[2], 0)
                    if k not in A: A[k] = len(d['a']); d['a'].append(list(k))
                    v[3][i] = A[k]
        if '-n' not in sys.argv: json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('found', sum(done.values()), 'left', sum(left.values()), len(left))
    json.dump([list(map(list, done.items())), [[w, n, where[w]] for w, n in left.most_common()]], open('/tmp/unknown.json', 'w'), ensure_ascii=False)
if __name__ == '__main__': main()
