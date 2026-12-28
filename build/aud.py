import pickle,collections,re,unicodedata
W=pickle.load(open('/tmp/b/w7.pkl','rb'));W=W['words'] if isinstance(W,dict) and 'words' in W else W
if not isinstance(W[0],dict):W=W[0]
V=collections.defaultdict(set)
for l in open('/tmp/src/mac/latin_macronizer/macrons.txt',encoding='utf8'):
    p=l.split()
    if len(p)>=4:V[p[0].lower()].add(p[3].replace('_^','').replace('^','').replace('_','̄') if '_' in p[3] else p[3].replace('^',''))
bare=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c)).lower()
o=[]
for i,w in enumerate(W):
    h=w['h'].split(',')[0];v={unicodedata.normalize('NFC',x) for x in V.get(bare(h),())}
    if len(v)>1:o.append(f"{h}={w['g'].split(',')[0].split(';')[0][:22]}")
print(len(o));print(' | '.join(o))
