import sys;sys.path.insert(0,'/tmp/b')
from lib import *
# morpheus
M=collections.defaultdict(list)
for l in open(S+'mac/latin_macronizer/macrons.txt',encoding='utf8'):
    f,t,le,a=l.rstrip('\n').split('\t');M[norm(f)].append((t,le,a))
T=collections.defaultdict(collections.Counter)
n=0
for fn in glob.glob(S+'proiel/*.conllu')+glob.glob(S+'udante/*.conllu'):
    for m,ts in sents(fn):
        for c in ts:
            if '-' in c[0] or '.' in c[0] or c[3]=='PUNCT':continue
            T[norm(c[1])][(ud2tag(c[3],feats(c[5]),c[9]),c[2],'P' if 'proiel' in fn else 'D')]+=1;n+=1
print(n,len(T),len(M))
pickle.dump((dict(M),dict(T)),open('/tmp/b/lex.pkl','wb'))
# vulgate tokens
import os
V={}
for p in glob.glob(S+'vulc/latin/*.lat'):
    raw=open(p,'rb').read()
    try:x=raw.decode('utf8')
    except:x=raw.decode('cp1252')
    V[os.path.basename(p)[:-4]]=x
C=collections.Counter()
for b,x in V.items():
    for l in x.splitlines():
        m=re.match(r'(\d+):(\d+)\s+(.*)',l)
        if not m:print('odd',b,l[:60]);continue
        for w in re.findall(r'[^\W\d_]+',m[3]):C[norm(w)]+=1
print(sum(C.values()),len(C))
def known(w):return w in M or w in T
miss=collections.Counter()
for w,k in C.items():
    if known(w):continue
    if w.endswith('que') and known(w[:-3]) or w.endswith('ne') and known(w[:-2]) or w.endswith('ue') and known(w[:-2]) or w.endswith('cum') and known(w[:-3]):continue
    miss[w]=k
print('missing',sum(miss.values()),len(miss));print(miss.most_common(150))
D=collections.Counter()
for fn in glob.glob(S+'udante/*.conllu'):
    for m,ts in sents(fn):
        for c in ts:
            if c[3]!='PUNCT':D[c[1]]+=1
print([w for w in D if 'ae' in w][:20],[w for w in D if w.startswith('quae') or w=='que'],[l for f in ['terra','loquor','iesus'] for l in M.get(f)])
print(collections.Counter(re.sub(r'[a-z]','',l) for v in M.values() for _,l,_ in v).most_common(12))
print([ (m.get('sent_id'),m.get('citation_hierarchy')) for fn in glob.glob(S+'udante/*.conllu') for i,(m,t) in enumerate(sents(fn)) if i%70==0])
