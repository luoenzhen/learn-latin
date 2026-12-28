import sys;sys.path.insert(0,'/tmp/b')
import s7
from s7 import *
from s2 import tag
C=json.load(open('/tmp/b/content.json'))
B={b:json.load(open(OUT+f'data/b/{b}.json')) for b in {t['r'][0] for t in C['t'] if t['k']=='bible'}}
BD={b:json.load(open(OUT+f'data/b/{b}.json')) for b in('Mon','DVE','Epi','Egl','Que')}
def remap(src,lines):
    l=[];a=[];lm={};am={}
    out=[]
    for n,la,en,co in lines:
        r=[]
        for q in co:
            if q<0:r.append(-1);continue
            if q not in am:
                x=src['a'][q]
                if x[0] not in lm:lm[x[0]]=len(l);l.append(src['l'][x[0]])
                am[q]=len(a);a.append([lm[x[0]],x[1],x[2]])
            r.append(am[q])
        out.append([n,la,en,r])
    return dict(l=l,a=a,L=out)
T=[]
def clean(s):return s.replace(' ;',';').replace(' :',':').replace(' ?','?').replace(' !','!')
for t in C['t']:
    o={k:t[k] for k in('id','s','k','t','d','q')}
    if t['k']=='graded':
        tb=Tab();L=[]
        for n,(la,en,_) in enumerate(t['L']):
            la=clean(la);tk=re.findall(r"[^\W\d_]+|[.,:;?!]",la);ws=[norm(x) if x[0].isalpha() else None for x in tk]
            co=[tb.add(x[1],x[0],0,w) for w,x in zip(tk,tag(ws)) if x]
            L.append([n+1,la,en,co])
        o.update(l=tb.l,a=tb.a,L=L)
    elif t['k']=='bible':
        b,c,a,z=t['r'];ch=dict((x[0],x[1]) for x in B[b]['ch'])[c]
        o.update(remap(B[b],[v for v in ch if a<=v[0]<=z]));o['ref']=f"{dict(zip(O,EN))[b].replace('-',' ')} {c}:{a}–{z}";o['b']=[b,c]
    elif t['k']=='dante':
        L=[]
        for i,tr in zip(t['ids'],t['tr']):
            s,co,_,p=s7.dsent[i];L.append([p,s,tr,co])
        o.update(remap(BD[t['w']],L));o['ref']=t['ref'];o['b']=[t['w'],'']
    else:o['L']=[[n+1,a,b,[],c] for n,(a,b,c) in enumerate(t['L'])]
    T.append(o)
json.dump(T,open(OUT+'data/texts.json','w'),ensure_ascii=False,separators=(',',':'))
# grammar: resolve verse refs for links
LAB=dict(zip(O,EN))
for g in C['g']:
    for e in g['e']:
        e[0]=clean(e[0]);m=re.match(r'(\S+) (\d+):(\d+)(.*)',e[2])
        if m and m[1] in LAB:e[2]=f"{LAB[m[1]].replace('-',' ')} {m[2]}:{m[3]}{m[4]}"
    g['b']=[clean(x) if isinstance(x,str) else x for x in g['b']]
json.dump(C['g'],open(OUT+'data/grammar.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(C['snd'],open(OUT+'data/sounds.json','w'),ensure_ascii=False,separators=(',',':'))
wt=sum(F.values());dt=sum(D.values())
nmc=sum(b[3][0] for b in books)
W=[[],[],[],[],[]]
WN={'Mon':'Monarchia','DVE':'De vulgari eloquentia','Epi':'Letters','Egl':'Eclogues','Que':'Questio'}
cn=collections.Counter()
for b in list(B.keys())[:0]:pass
# running-word counts per word id, from the finished files
import glob as G_
ncount=collections.Counter();dcount=collections.Counter();tn=td=0
for fn in G_.glob(OUT+'data/b/*.json'):
    bk=json.load(open(fn));isd=fn.split('/')[-1][:-5] in WN;K=collections.Counter()
    for c,vs in bk['ch']:
        for v in vs:K.update(q for q in v[3] if q>=0)
    for q,n in K.items():
        l=bk['l'][bk['a'][q][0]];nm=l[1]=='name' or (not l[1] and l[2]<0 and l[0][:1].isupper())
        if isd:
            if not nm:td+=n;dcount[l[2]]+=n
        elif not nm:tn+=n;ncount[l[2]]+=n
for i,w in enumerate(words):
    e=w['e']
    if e:
        m=re.match(r'(\S+) (\d+):(\d+)$',e[2])
        if m:e=[e[0],e[1],f"{LAB[m[1]].replace('-',' ')} {m[2]}:{m[3]}",m[1],int(m[2])]
        else:
            k=e[2].split('-')[0];e=[e[0],'',WN[k],k,'']
    W[w['s']-1].append([i,w['h'],w['l'],w['g'],w['f'] or 0,e or 0,ncount[i],dcount[i]])
for s in range(5):json.dump(W[s],open(OUT+f'data/w{s+1}.json','w'),ensure_ascii=False,separators=(',',':'))
cum=[];x=y=0
for s in range(5):
    x+=sum(r[6] for r in W[s]);y+=sum(r[7] for r in W[s]);cum.append([round(x/tn,4),round(y/td,4)])
print('coverage excl names',cum,tn,td)
def ready(cs):
    tot=sum(cs);a=cs[0]
    for s in range(1,6):
        a+=cs[s]
        if a/tot>=.9:return s
    return 0
bk=dict(b=[[b,LAB[b].replace('SongOfSongs','Song of Songs').replace('-',' '),n,ready(cs)] for b,n,t,cs in books],d=[[w,t,desc,ch,ready(cs)] for w,t,desc,ch,_,cs in dbooks],tot=[tn,td],cum=cum,start=[W[s][0][0] for s in range(5)]+[len(words)],gs=[g['s'] for g in C['g']],
 # frequency list so that progress can be counted without loading the words
 n=[ncount[i] for i in range(len(words))],dn=[dcount[i] for i in range(len(words))])
print([ (b[0],b[3]) for b in bk['b']][:73])
json.dump(bk,open(OUT+'data/index.json','w'),ensure_ascii=False,separators=(',',':'))
# audio
import pickle,os
if os.path.exists('/tmp/b/dur.json'):
    I=pickle.load(open('/tmp/b/items.pkl','rb'));P_=collections.OrderedDict()
    for i,(p,_,_) in enumerate(I):P_.setdefault(p,[]).append(open(f'/tmp/b/mp3/{i}.mp3','rb').read())
    os.makedirs(OUT+'audio',exist_ok=True)
    for p,c in P_.items():open(OUT+f'audio/{p}.mp3','wb').write(b''.join(c))
    json.dump({p:[len(x) for x in c] for p,c in P_.items()},open(OUT+'data/audio.json','w'),separators=(',',':'))
# one file per text, and a light list with the words each one uses
os.makedirs(OUT+'data/t',exist_ok=True);M=[]
for t in T:
    json.dump(t,open(OUT+f"data/t/{t['id']}.json",'w'),ensure_ascii=False,separators=(',',':'))
    K=collections.Counter();o=0
    for L in t['L']:
        for q in L[3]:
            if q<0:o+=1;continue
            l=t['l'][t['a'][q][0]]
            if l[1]=='name':continue
            if l[2]<0:o+=1
            else:K[l[2]]+=1
    M.append({k:t[k] for k in('id','s','k','t','d','ref') if k in t}|dict(n=len(t['L']),w=[x for p in K.items() for x in p],o=o))
json.dump(M,open(OUT+'data/texts.json','w'),ensure_ascii=False,separators=(',',':'))
