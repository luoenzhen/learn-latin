import sys;sys.path.insert(0,'/tmp/b')
from lib import *
from s2 import *
V=pickle.load(open('/tmp/b/vul.pkl','rb'))
PROP=collections.Counter()
for fn in glob.glob(S+'proiel/*.conllu')+glob.glob(S+'udante/*.conllu'):
    for m,ts in sents(fn):
        for c in ts:
            PROP[lk(c[2])]+= 1 if c[3]=='PROPN' else -1
capM=collections.defaultdict(lambda:[0,0])
for v in M.values():
    for t,l,a in v:capM[lk(l)][l[0].isupper()]+=1
def pc(p):return p if p in'nva' else 'x'
F=collections.Counter();FN=collections.Counter();capc=collections.Counter()
NTB='Mt Mc Lc Jo Act Rom 1Cor 2Cor Gal Eph Phlp Col 1Thes 2Thes 1Tim 2Tim Tit Phlm Hbr Jac 1Ptr 2Ptr 1Jo 2Jo 3Jo Jud Apc'.split()
for b,B in V.items():
    for ch in B.values():
        for _,tk,tl in ch.values():
            st0=True
            for w,x in zip(tk,tl):
                if not x: st0=st0 or w in'.:?!';continue
                k=(x[0][1],pc(x[0][0][0]));F[k]+=1
                if b in NTB:FN[k]+=1
                if not st0 and w[0].isupper():capc[k]+=1
                elif st0:capc[k]+=.0;PROP['s '+k[0]]+=1
                st0=False
D=collections.Counter()
for fn in glob.glob(S+'udante/*.conllu'):
    for m,ts in sents(fn):
        for c in ts:
            if c[0].isdigit() and c[3] not in('PUNCT','PROPN','X'):D[lk(c[2]),pc(ud2tag(c[3],feats(c[5]),c[9])[0])]+=1
# unify pos per lemma: if a lemma has several classes keep those with >=15% of its total
def isname(k):
    n=F[k]-0
    return capc[k]>.6*max(1,n-PROP['s '+k[0]]*0) and k[0] not in('deus','dominus','sabbatum') or (PROP[k[0]]>0) or (capM[k[0]][1]>0 and capM[k[0]][0]==0)
def merge(F):
    L=collections.defaultdict(dict)
    for (l,p),n in F.items():L[l][p]=n
    out={}
    for l,d in L.items():
        tot=sum(d.values());b=max(d,key=d.get);keep=[p for p in d if d[p]>=.2*tot and d[p]>=12] or [b]
        if b not in keep:keep.append(b)
        for p in keep:out[l,p]=d[p]
        out[l,b]+=tot-sum(d[p] for p in keep)
    return out
comb=collections.Counter()
for k,n in F.items():comb[k]+=n+3*FN[k]
FF=merge(comb);DD=merge(D)
names={k for k in FF if isname(k)}
rank=[k for k,_ in sorted(FF.items(),key=lambda x:-x[1]) if k not in names and k[0]!='?']
top=rank[:1700];ts=set(k[0] for k in top)
dr=[k for k,n in sorted(DD.items(),key=lambda x:-x[1]) if k[0] not in ts and not (PROP[k[0]]>0) and n>=4]
if __name__=='__main__':
    print('names',sorted(names,key=lambda k:-FF[k])[:60]);print(len(rank),len(dr))
    print(' '.join(f'{l}' if p=='x' else f'{l}.{p}' for l,p in top))
    print('DANTE',' '.join(f'{l}' if p=='x' else f'{l}.{p}' for l,p in dr[:480]))
    pickle.dump((top,dr,FF,DD,names,F,D),open('/tmp/b/rank.pkl','wb'))
