import sys;sys.path.insert(0,'/tmp/b')
from lib import *
from s2 import tag,an,lk,TOK
import s5
from g2p import phon
OUT='/home/user/latin/'
words,wid,verses,dsent=pickle.load(open('/tmp/b/w7.pkl','rb'))
M=s5.M
def cl(s):return re.sub(r'\s+([,.:;?!])',r'\1',s).strip()
def mn(x):
    x=norm(x)
    for a,b in(('ae','e'),('oe','e'),('y','i'),('ph','f'),('ch','c'),('mqu','nqu'),('ct','tt'),('h',''),('nm','mm'),('np','mp'),('ci','ti'),('exs','ex'),('ads','ass'),('adf','aff')):x=x.replace(a,b)
    return x
CLIT=set('et in ad de ex ab a e ut si sed non nec est cum per pro qui que quae quod quem me te se ne ac sub sunt sit an vel aut hoc hec'.split())
def macron(w,t,l):
    n=norm(w);c=M.get(n,[]);en=False
    if not c:
        for e in('que','ne','ue'):
            if n.endswith(e) and M.get(n[:-len(e)]):
                a,_=macron(w[:-len(e)],t,l);return a+w[-len(e):],True
        # medieval e for ae etc: same lemma+tag
        for x in s5.byk.get(l,[]):
            f=s5.P[l,x].get(t)
            f=[g for g,_ in f or () if mn(g)==mn(w)]
            if f:return f[0],False
        w3=w.lower().replace('æ','ae').replace('œ','oe')
        z=re.search(r'([aiu])(t(?:i|us|um|a|am|is|as|os|o|ae|e))$',w3) or re.search(r'([ao])(rum|re|mus|bat|bant|tis|n(?:em|es|is|i|e)|l(?:is|em|es|e|i|ia|ium|ibus)|s(?:us|a|um|i|o|am))$',w3)
        if z and len(w3)>4:w3=w3[:z.start()]+{'a':'ā','i':'ī','u':'ū','o':'ō'}[z[1]]+w3[z.end(1):]
        return w3,False
    best=max(c,key=lambda x:(lk(x[1])==l,sum(a==b for a,b in zip(x[0],t))))
    m=s5.mac(best[2])
    # keep j and v from the printed form
    w2=w.lower().replace('æ','ae').replace('œ','oe');m=m.lower()
    if len(m)==len(w2):m=''.join('j' if b=='j' else a for a,b in zip(m,w2))
    return m,False
def speak(text,tags=None):
    toks=re.findall(r"[^\W\d_]+|[.,:;?!…/]",text)
    ws=[norm(t) if t[0].isalpha() else None for t in toks]
    tl=tag(ws) if tags is None else None
    ph=[];it=iter(tags or [])
    for i,t in enumerate(toks):
        if t[0].isalpha():
            a=(tl[i] if tl else next(it,None)) or ('n','?')
            if re.fullmatch('[ivxlcdm]+',t) and len(t)>3:pass
            m,en=macron(t,a[0],a[1])
            if ph and ph[-1]!=' ':ph.append(' ')
            ph+=[c for c in phon(m,en) if c!='ˈ' or norm(t) not in CLIT]
        else:
            q={'…':'.','/':','}.get(t,t)
            if ph and ph[-1] not in ',.:;?!':ph.append(q)
    if ph and ph[-1] not in '.?!':
        if ph[-1] in ',:;':ph.pop()
        ph.append('.')
    return ph
def head_ph(w):
    p=re.sub(r'\([^)]*\)','',w['h']).replace(';',',').split(',');p=[x.strip() for x in p if x.strip()]
    n=2 if w['l'].startswith(('noun','verb')) else 3
    if w['l'].startswith('noun') and len(p)>1 and ' ' in p[1]:p=p[:1]
    ph=[]
    for x in p[:n]:
        for y in x.replace('/',' ').split():
            if ph and ph[-1]!=' ':ph.append(' ')
            ph+=phon(y)
        ph.append(',')
    ph[-1]='.';return ph
ITEMS=[] # (pack, phonemes, length_scale)
for i,w in enumerate(words):ITEMS.append((f'w{i//100}',head_ph(w),1.25))
gram=[]
for s in range(1,6):
    cur=None
    for l in open(f'/tmp/b/c/g{s}.txt'):
        l=l.rstrip('\n')
        if l[:1]=='@':
            st,t,su=l[1:].split('|');cur=dict(s=int(st),t=t,u=su,b=[],e=[],q=[]);gram.append(cur)
        elif l[:2]=='> ':
            a,b=l[2:].split(' = ',1);r=b[b.rindex('(')+1:-1];cur['e'].append([cl(a),b[:b.rindex('(')].strip(),r])
        elif l[:2]=='? ':
            q,why=l[2:].split(' :: ');p=q.split(' | ');qq=p[0].strip();o=[]
            for k,x in enumerate(p[1:]):
                x=x.strip();stars=x.count('*')
                if x.startswith('*') and stars%2:o.append(x[1:]);ans=k
                else:o.append(x)
            cur['q'].append([qq,o,ans,why.strip()])
        elif l.startswith('|'):
            row=l[1:].split('|')
            if cur['b'] and isinstance(cur['b'][-1],list):cur['b'][-1].append(row)
            else:cur['b'].append([row])
        elif l.strip():cur['b'].append(l)
for i,g in enumerate(gram):
    for e in g['e']:ITEMS.append((f'g{i//10}',speak(e[0]),1.15))
texts=[];cur=None
def qs(l):
    p=l[2:].strip().split(' | ');o=[];a=0
    for k,x in enumerate(p[1:]):
        x=x.strip()
        if x.startswith('*') and x.count('*')%2:x=x[1:];a=k
        o.append(x)
    return [p[0],o,a,'']
def analyse(s):
    return None
for l in open('/tmp/b/c/graded.txt'):
    l=l.rstrip('\n')
    if l[:1]=='@':i,s,t,d=l[1:].split('|');cur=dict(id=i,s=int(s),k='graded',t=t,d=d,L=[],q=[]);texts.append(cur)
    elif l[:2]=='? ':cur['q'].append(qs(l))
    elif l.strip():a,b=l.split(' = ',1);cur['L'].append([cl(a),b,''])
for l in open('/tmp/b/c/vul.txt'):
    p=l.rstrip('\n').split('|');b,r=p[2].split();b={'Ruth':'Rt'}.get(b,b);c,v=r.split(':');a,z=map(int,v.split('-'))
    q=[]
    rest=p[5:]
    for k in range(0,len(rest),4):
        o=[x.strip() for x in rest[k+1:k+4]];ai=next(j for j,x in enumerate(o) if x.startswith('*'));o[ai]=o[ai][1:];q.append([rest[k],o,ai,''])
    texts.append(dict(id=p[0],s=int(p[1]),k='bible',t=p[3],d=p[4],r=[b,int(c),a,z],q=q))
for l in open('/tmp/b/c/dante.txt'):
    l=l.rstrip('\n')
    if l[:1]=='@':
        i,s,ids,t,ref,d=l[1:].split('|');ids=ids.split(',');cur=dict(id=i,s=5,k='dante',t=t,d=d,ref=ref,w=ids[0].split('-')[0],ids=ids,tr=[''],q=[]);cur['tr']=['']*len(ids);texts.append(cur)
    elif l[:2]=='? ':cur['q'].append(qs(l))
    elif l.strip():
        m=re.match(r'([A-Z]\w+-\d+)=(.*)',l);cur['tr'][cur['ids'].index(m[1])]=m[2]
inf=[]
for l in open('/tmp/b/c/inferno.txt'):
    a,b=l.rstrip('\n').split(' = ',1);b,c=b.split(' | ');inf.append([a,b,c])
texts.append(dict(id='i1',s=5,k='italian',t='Inferno, canto I',d='The first nine lines of the Commedia, in Italian, with the Latin word behind each Italian one. Listen for how much you already know.',L=inf,q=[['Italian *diritta* comes from Latin',['*dies*','*directa*','*dextera*'],1,''],['Which lines up with Latin *erat*?',['*era*','*esta*','*altre*'],0,'']]))
import json
from dante import S_
sidx={}
cnt=collections.Counter()
dan={i:(tx,ts) for i,h,tx,ts in S_}
for t in texts:
    pk='t-'+t['id']
    if t['k']=='graded':
        for x in t['L']:ITEMS.append((pk,speak(x[0]),1.2 if t['s']<3 else 1.12))
    elif t['k']=='bible':
        b,c,a,z=t['r']
        for v in range(a,z+1):
            s,en,ids,w=verses[b,c,v];ITEMS.append((pk,speak(s,[x[0] for _,x in w]),1.12))
    elif t['k']=='dante':
        for i in t['ids']:
            tx,ts=dan[i]
            ITEMS.append((pk,speak(tx,[(ud2tag(c[3],feats(c[5]),c[9]),lk(c[2])) for c in ts if c[0].isdigit() and c[3]!='PUNCT']),1.1))
    else:
        for x in t['L']:ITEMS.append((pk,'IT:'+x[0],1.15))
SND=[l.split('|') for l in '''caelum|heaven|c before e, i, ae, oe is “ch” as in church
cor|heart|c before a, o, u is “k”
genus|kind|g before e, i is “j” as in gem
gloria|glory|g elsewhere is hard, as in go
agnus|lamb|gn is “ny” as in canyon
scientia|knowledge|sc before e, i is “sh”
gratia|grace|ti before a vowel is “tsi”
judicium|judgement|j is “y” as in yes
veni|come!|v is “v”
qui|who|qu is “kw”
excelsis|the heights|xc before e, i is “ksh”
mihi|to me|h in mihi and nihil is “k”
homo|human being|h elsewhere is silent
philosophus|philosopher|ph is “f”
aeternae|eternal|ae and oe are one sound, “eh”
laudate|praise!|au is two vowels run together, “ow”
zelus|zeal|z is “dz”
pax|peace|x is “ks”
pater|father|a as in father
fides|faith|i as in machine
deus|God|e as in bed, or a little closed
nomen|name|o as in more
lumen|light|u as in rule
Kyrie|O Lord (Greek)|y is the same as i'''.split('\n')]
SV=dict(caelum='caelum',genus='genus',scientia='scientia',judicium='jūdicium',veni='venī',excelsis='excelsīs',philosophus='philosophus',aeternae='aeternae',laudate='laudāte',nomen='nōmen',lumen='lūmen',Kyrie='kyrie')
for w,_,_ in SND:
    p=phon(SV.get(w,w));ITEMS.append(('snd',p+['.'],1.3))
json.dump(dict(g=gram,t=texts,snd=SND),open('/tmp/b/content.json','w'),ensure_ascii=False)
pickle.dump(ITEMS,open('/tmp/b/items.pkl','wb'))
print(len(gram),len(texts),len(ITEMS),collections.Counter(re.sub(r'\d.*','',p) for p,_,_ in ITEMS))
for p,x,_ in ITEMS[:3]+ITEMS[2118:2122]+ITEMS[2400:2403]+ITEMS[-90:-88]:print(p,''.join(x))
