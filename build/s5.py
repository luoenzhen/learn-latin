import sys;sys.path.insert(0,'/tmp/b')
from lib import *
from s2 import *
M,T=pickle.load(open('/tmp/b/lex.pkl','rb'))
def mac(a): # morpheus -> unicode macrons
    a=a.replace('^','')
    a=re.sub(r'([aeiouyAEIOUY])_',lambda m:{'a':'ā','e':'ē','i':'ī','o':'ō','u':'ū','y':'ȳ','A':'Ā','E':'Ē','I':'Ī','O':'Ō','U':'Ū','Y':'Ȳ'}[m[1]],a)
    return a.replace('_','')
P=collections.defaultdict(lambda:collections.defaultdict(list)) # lemma -> tag -> [forms]
CAP={}
for w,L in M.items():
    for t,l,a in L:
        k=lk(l)
        P[k,l][t].append((mac(a),l))
byk=collections.defaultdict(list)
for (k,l) in P:byk[k].append(l)
# whitaker
GR='ABCDEFIMNX'
W=collections.defaultdict(list)
def clean(g):
    g=re.sub(r'\([^)]*\)|\[[^\]]*\]|=>.*?;','',g)
    s=[x.strip(' ;:') for x in g.split(';')];s=[x for x in s if x]
    out='';
    for x in s:
        x=re.sub(r'\s+',' ',x).replace(' ,',',')
        if len(out)+len(x)>70 and out:break
        out=(out+'; '+x) if out else x[:90]
        if out.count(';')>=2:break
    return out
for l in open(S+'ww/DICTLINE.GEN',encoding='latin1'):
    s=[l[i:i+19].strip() for i in(0,19,38,57)];r=l[76:].split();p=r[0]
    fr=l[100:109].split();fq=fr[3] if len(fr)>3 else 'X';g=clean(l[110:].strip())
    hs=[]
    if p=='N':
        d,v=r[1],r[2]
        hs={'1':[s[0]+'a',s[0]+'e',s[0]+'as',s[0]+'es'],'2':[s[0]+'us',s[0]+'um',s[0],s[0]+'on',s[0]+'os'],'3':[s[0]],'4':[s[0]+'us',s[0]+'u'],'5':[s[0]+'es'],'9':[s[0]]}[d];pc_='n';gen=r[3]
        if d in '12':gg={'M':[s[0]+'us',s[0],s[0]+'as',s[0]+'es',s[0]+'a'],'F':[s[0]+'a',s[0]+'us',s[0]+'e'],'N':[s[0]+'um',s[0]+'on']}.get(gen);hs=gg or hs
        if s[1]=='zzz' or s[0]=='zzz':hs=[(s[1] if s[0]=='zzz' else s[0])+x for x in(['a'] if d=='1' else ['us','um','i','a'] if d=='2' else ['es'])]
        if len(fr)and False:pass
        if d in'12':hs+=[s[0]+'i',s[0]+'ae',s[0]+'a'] if ' P ' in l[90:100] or '(pl.)' in l else []
    elif p=='V':
        c=r[1];hs=[s[0]+x for x in({'1':['o','or'],'2':['eo','eor'],'3':['o','or','io','ior'],'6':['eo','o'],'7':['o','io'],'5':['um'],'8':['o','io']}.get(c,['o']))]+[s[2]+'i' if s[0]=='zzz' else s[0]+'it'];pc_='v'
    elif p=='ADJ':hs=[s[0]+'us',s[0]+'is',s[0],s[0]+'os'];pc_='a'
    elif p=='NUM':hs=[s[0]+'us',s[0],s[0]+'i',s[0]+'o'];pc_='x'
    else:hs=[s[0]];pc_='x'
    for h in set(hs):W[norm(h),pc_].append((GR.index(fq) if fq in GR else 9,g))
for k in W:W[k].sort(key=lambda x:x[0])
def wg(l,p):
    for q in([p]+[x for x in'nvax' if x!=p]):
        for a,b in [('','')]+ALT[:36]+[(b,a) for a,b in [('adn','ann'),('conm','comm'),('inm','imm'),('inp','imp')]]:
            x=re.sub(a,b,l) if a else l
            if (x,q) in W and (a=='' or x!=l):return W[x,q][0][1]
        if p in'nva' and q==p:continue
    return ''
if __name__=='__main__':
    for k in ['paenitet','annuntio','terra','rex']:print(k,byk.get(k),wg(k,'v'),wg(k,'n'))
    for t,f in list(P['terra','terra'].items()):print(t,f)
    for t,f in []:
        if t in('v1spia---','v--pna---','v1sria---','v-srppnn-','v-srppmn-','v3sria---'):print(t,f)
    G={}
    exec(open('/tmp/b/gload.py').read())
    no=[k for k in G if not byk.get(k.split('.')[0])]
    print(len(no),no)
