import sys;sys.path.insert(0,'/tmp/b')
from lib import *
import difflib,os,time
M,T=pickle.load(open('/tmp/b/lex.pkl','rb'))
def lk(l): return re.sub(r'[#\d]','',norm(l))
POSM=dict(p='p')
# transitions from treebanks; state = pos+num+tense?-mood+gender+case
def st(t,form=''):
    p=t[0]
    if p=='r':return 'r:'+form
    if p in'dce':return p
    if p=='v' and t[4] in 'ismn':return 'v'+t[1]+t[2]+t[4]
    if p=='v':return 'V'+t[4]+t[2]+t[6]+t[7]
    return p+t[2]+t[6]+t[7]
def back(s): # coarser
    if s.startswith('r:') : return s
    return s[0]+s[-1] if len(s)>2 else s
bi=collections.Counter();uni=collections.Counter();bb=collections.Counter();ub=collections.Counter();lemf=collections.Counter()
for fn in glob.glob(S+'proiel/*.conllu')+glob.glob(S+'udante/*.conllu'):
    w=3 if 'proiel' in fn else 1
    for m,ts in sents(fn):
        prev='^'
        for c in ts:
            if not c[0].isdigit():continue
            if c[3]=='PUNCT':prev='|' ;uni['|']+=1;ub['|']+=1;continue
            t=ud2tag(c[3],feats(c[5]),c[9]);s=st(t,norm(c[1]))
            bi[prev,s]+=1;uni[prev]+=1;bb[back(prev),back(s)]+=1;ub[back(prev)]+=1;prev=s;lemf[lk(c[2])]+=1
scount=collections.Counter();bcount=collections.Counter()
for (a,b),k in bi.items():scount[b]+=k;bcount[back(b)]+=k
NT=sum(scount.values())
from functools import lru_cache
@lru_cache(None)
def tr(a,b):
    p1=bi[a,b]/uni[a] if uni[a] else 0
    p2=(bb[back(a),back(b)]/ub[back(a)] if ub[back(a)] else 0)*(scount[b]+.1)/(bcount[back(b)]+5)
    return math.log(.6*p1+.35*p2+.05*(scount[b]+.1)/NT)
ALT=[('^ann','adn'),('^aff','adf'),('^all','adl'),('^app','adp'),('^arr','adr'),('^ass','ads'),('^att','adt'),('^acc','adc'),('^acqu','adqu'),('^agg','adg'),('^asp','adsp'),('^asc','adsc'),('^ast','adst'),('^imm','inm'),('^imp','inp'),('^ill','inl'),('^irr','inr'),('^coll','conl'),('^corr','conr'),('^comm','conm'),('^comp','conp'),('^ex([tpqc])',r'exs\1'),('^exs','ex'),('^subm','summ'),('^opp','obp'),('^off','obf'),('caerem','caerim'),('ngesim','nsesim'),('gesim','cesim'),('tent','tempt'),('mn','mpn'),('^h',''),('^','h'),('ch','c'),('e','ae'),('oe','e'),('ti','ci'),('ci','ti'),('cti','xi'),('y','i'),('i','y'),('umqu','unqu'),('mqu','nqu'),('ph','f'),('michi','mihi'),('nichil','nihil'),('^epi','epi')]
UD=collections.defaultdict(list)
@lru_cache(None)
def cand(w):
    out={}
    for (t,l,c),k in T.get(w,{}).items():
        key=(t,lk(l));out[key]=out.get(key,0)+k
    for t,l,a in M.get(w,()):
        key=(t[0]+t[1:],lk(l))
        if t[0] in 'vna' or not out: 
            base=.15 if t[8]=='-' else .05
            if t[7]=='v':base*=.15
            if t[4]=='m':base*=.4
            out[key]=out.get(key,0)+base*(1+math.log1p(lemf[key[1]]))*(1 if not l[:1].isupper() else .3)
    return out
@lru_cache(None)
def an(w):
    """-> (cands, enclitic)"""
    c=cand(w)
    if c:return c,''
    for e in('que','ue','ne','cum'):
        if w.endswith(e) and len(w)>len(e)+1:
            c=cand(w[:-len(e)])
            if c:return c,e
    for a in('ipsum','ipso','ipsos','ipsis','ipsam','ipsa','ipsas','met','metipsum','metipsos','metipso'):
        if w.endswith(a) and w[:-len(a)] in('se','te','me','id','nos','uos','semet','temet','sibi','ego'):return cand(w[:-len(a)]) or {('p--------','sui'):1},''
    for a,b in ALT:
        x=re.sub(a,b,w)
        if x!=w:
            c=cand(x)
            if not c and x.endswith('que'):c=cand(x[:-3])
            if c:return c,''
    return {},''
def tag(words,gold=None):
    """words: list of norm forms or None for punctuation"""
    beam={'^':(0,None)};hist=[]
    for i,w in enumerate(words):
        if w is None:
            b=max(beam.items(),key=lambda x:x[1][0]);nb={'|':(b[1][0],(b[0],None))}
        else:
            if gold and gold[i]:c={gold[i]:1}
            else:
                c,_=an(w)
                if not c:c={('n--------','?'):1}
            tot=sum(c.values());nb={}
            for (t,l),k in c.items():
                s=st(t,w);e=math.log(k/tot)-.35*math.log((scount[s]+1)/NT)
                best=max((v[0]+tr(p,s),p) for p,v in beam.items())
                sc=best[0]+e
                if s not in nb or nb[s][0]<sc:nb[s]=(sc,(best[1],(t,l)))
        hist.append(nb);beam=nb
    s=max(beam,key=lambda x:beam[x][0]);out=[]
    for nb in reversed(hist):
        p,tl=nb[s][1];out.append(tl);s=p
    return out[::-1]
TOK=re.compile(r"[^\W\d_]+|[^\w\s]")
if __name__=='__main__':
    ref={}
    for fn in glob.glob(S+'proiel/*.conllu'):
        for m,ts in sents(fn):
            for c in ts:
                r=re.search(r'Ref=(\w+)_(\d+)\.(\d+)',c[9])
                if r and c[3]!='PUNCT':ref.setdefault((r[1],int(r[2]),int(r[3])),[]).append((norm(c[1]),(ud2tag(c[3],feats(c[5])),lk(c[2]))))
    print(collections.Counter(k[0] for k in ref))
    MAP=dict(Mt='MATT',Mc='MARK',Lc='LUKE',Jo='JOHN',Act='ACTS',Rom='ROM',Gal='GAL',Eph='EPH',Phlp='PHIL',Col='COL',Apc='REV',Tit='TIT',Phlm='PHILEM',Hbr='HEB',Jac='JAMES',Jud='JUDE');MAP.update({'1Cor':'1COR','2Cor':'2COR','1Thes':'1THESS','2Thes':'2THESS','1Tim':'1TIM','2Tim':'2TIM'})
    names=set(k[0] for k in ref);print({b for b in MAP.values() if b not in names})
    V={}
    t0=time.time();acc=[0,0,0]
    for p in sorted(glob.glob(S+'vulc/latin/*.lat')):
        b=os.path.basename(p)[:-4];raw=open(p,'rb').read()
        try:x=raw.decode('utf8')
        except:x=raw.decode('cp1252')
        B={}
        for l in x.splitlines():
            m=re.match(r'(\d+):(\d+)\s+(.*)',l)
            if not m:continue
            txt=m[3].replace('\\',' ');toks=TOK.findall(txt)
            ws=[norm(t) if t[0].isalpha() else (None if t in '.,:;?!' else 0) for t in toks]
            idx=[i for i,w in enumerate(ws) if w!=0];ws=[ws[i] for i in idx]
            gold=[None]*len(ws);R=ref.get((MAP.get(b),int(m[1]),int(m[2])))
            if R:
                a=[w or '' for w in ws];sm=difflib.SequenceMatcher(None,a,[r[0] for r in R],autojunk=False)
                for i,j,n in sm.get_matching_blocks():
                    for k in range(n):gold[i+k]=R[j+k][1]
                if (int(m[2])%10==0):
                    t2=tag(ws)
                    for g,t in zip(gold,t2):
                        if g and t:acc[0]+=1;acc[1]+=g[1]==t[1];acc[2]+=g[0][1:8]==t[0][1:8]
            B.setdefault(int(m[1]),{})[int(m[2])]=(txt,[toks[i] for i in idx],[(tl,bool(g)) if tl else None for tl,g in zip(tag(ws,gold),gold)])
        V[b]=B
    print('time',time.time()-t0,'acc lemma/morph on NT (seen forms)',acc[1]/acc[0],acc[2]/acc[0])
    pickle.dump(V,open('/tmp/b/vul.pkl','wb'))
    F=collections.Counter();
    g=0;n=0
    for B in V.values():
        for ch in B.values():
            for _,tk,tl in ch.values():
                for x in tl:
                    if x:F[x[0][1],x[0][0][0]]+=1;n+=1;g+=x[1]
    print(n,'gold',g,F.most_common(150));print('unk',F['?','n'])
    print([ (a,b) for a,b in zip(V['Gn'][1][2][1],V['Gn'][1][2][2])])
    print([ (a,b and b[0]) for a,b in zip(V['Ps'][22][2][1],V['Ps'][22][2][2])])
