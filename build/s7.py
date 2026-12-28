import sys;sys.path.insert(0,'/tmp/b')
import s6
from s6 import *
from dante import S_
print(words[6]['h'],words[6]['f'],words[wid['educo']['v']]['h'],words[wid['populus']['n']]['h'],words[wid['liber']['n']]['h'])
def txt(s):
    s=s.replace('Æ','Ae').replace('Œ','Oe').replace('æ','ae').replace('œ','oe').replace('ǽ','ae')
    s=re.sub(r'[\[\]\\<>]',' ',s);s=re.sub(r'\s+([,.:;?!])',r'\1',s);s=re.sub(r'\s*/\s*','/',s);s=re.sub(r'\s+',' ',s).strip(' /');return s
WD=re.compile(r"[^\W\d_]+")
lemcache={}
def leminfo(k,p):
    """[headword, gloss, word id]"""
    k0=AL.get(k,k)
    if (k0,p) in lemcache:return lemcache[k0,p]
    q=pc(p)
    if k0 in wid:
        i=wid[k0].get(q,next(iter(wid[k0].values())));r=[words[i]['h'],words[i]['g'],i]
    else:
        g={'rhythmus':'rhyme, rhythm','ballata':'ballata (a dance song form)','diesis':'the turn of melody in a stanza','cynus':'Cino (da Pistoia), a poet','libro':'weigh, balance','pentasyllabus':'of five syllables','diffinio':'define','armonizo':'set to harmony','romandiolus':'of Romagna'}.get(k0) or wg(k0,q) or (wg(k0,'n') if q!='n' else '')
        try:h=head(k0,q,g)
        except Exception:h=None
        nm=(k0,'n') in names or capM[k0][1]>0 and capM[k0][0]==0
        if h:h=J(h.split(',')[0],k0) if False else ', '.join(J(x,k0) for x in h.split(', '))
        else:h=k0.replace('u','v') if False else k0
        if nm or k0=='?':h=h[:1].upper()+h[1:];g='' if k0=='?' or nm else g
        r=[h,g or ('name' if nm else ''),-1]
    lemcache[k0,p]=r;return r
from s3 import names as NM,capM,pc
class Tab:
    def __init__(s):s.l=[];s.li={};s.a=[];s.ai={}
    def add(s,k,t,g,form):
        if k=='ego' and t[:3]=='p1p':k='nos'
        if k=='tu' and t[:3]=='p2p':k='uos'
        if k=='que':k='et'
        if k=='?':
            r=[form if form[:1].isupper() else form,'',-1];key=('?',form)
        else:
            r=leminfo(k,t[0])
            if r[2]<0 and not r[1] and form[:1].isupper():r=[r[0][:1].upper()+r[0][1:],'name',-1]
            key=(AL.get(k,k),pc(t[0]) if AL.get(k,k) in wid else t[0])
        if key not in s.li:s.li[key]=len(s.l);s.l.append(r)
        a=(s.li[key],t.rstrip('-') or t[0],1 if g else 0)
        if a not in s.ai:s.ai[a]=len(s.a);s.a.append(list(a))
        return s.ai[a]
books=[];ex=collections.defaultdict(list);covtot=collections.Counter()
verses={}
for b,e in zip(O,EN):
    T_=Tab();ch=[]
    st5=collections.Counter()
    for c in sorted(V[b]):
        vs=[]
        for v in sorted(V[b][c]):
            raw,tk,tl=V[b][c][v];s=txt(raw)
            w=[(a,x) for a,x in zip(tk,tl) if x]
            assert len(WD.findall(s))==len(w),(b,c,v,s,[a for a,_ in w])
            codes=[T_.add(x[0][1],x[0][0],x[1],a.replace('æ','ae').replace('œ','oe')) for a,x in w]
            en=E_.get((b,c,v),'')
            vs.append([v,s,en,codes])
            ids=[T_.l[T_.a[q][0]][2] for q in codes]
            for q in codes:
                i=T_.l[T_.a[q][0]];st5[words[i[2]]['s'] if i[2]>=0 else (0 if i[1] in('name','') else 6)]+=1
            verses[b,c,v]=(s,en,ids,w)
            if en and en!='^' and '/' not in s[:0] and 18<len(s)<110 and len(w)>=4:
                bad=sum(i<0 for i in ids);mx=max(ids)
                for i in set(ids):
                    if i>=0:
                        hard=sum(1 for j in ids if j>max(i,120));pr={'Jo':3,'Mt':3,'Mc':3,'Lc':3,'Gn':2.5,'Ps':2.5,'Pr':2,'Ecl':2,'1Jo':2}.get(b,1)
                        ex[i].append((-(pr*1.2-bad*1.5-hard*1.6-abs(len(s)-55)/30),b,c,v))
        ch.append([c,vs])
    covtot[b]=st5
    tot=sum(st5.values())
    json.dump(dict(l=T_.l,a=T_.a,ch=ch),open(OUT+f'data/b/{b}.json','w'),ensure_ascii=False,separators=(',',':'))
    books.append([b,len(ch),tot,[st5[k] for k in range(7)]])
print('cov all',(lambda C:[round(C[k]/sum(C.values()),3) for k in range(7)])(sum(covtot.values(),collections.Counter())))
# dante
DW=[('Mon','Monarchia','On world government. Three books, about 1312.'),('DVE','De vulgari eloquentia','On the vernacular. Unfinished, about 1304.'),('Epi','Epistolae','The thirteen letters.'),('Egl','Eclogae','Verse letters. The first and third are by Giovanni del Virgilio.'),('Que','Questio de aqua et terra','A lecture on earth and water, 1320.')]
rom={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10,'XI':11,'XII':12,'XIII':13}
dbooks=[];dsent={}
exd=collections.defaultdict(list)
for w,t,desc in DW:
    T_=Tab();ch=collections.OrderedDict();st5=collections.Counter()
    for i,h,tx,ts in S_:
        if i.split('-')[0]!=w:continue
        hh=h.rsplit(',Paragraphus_',1);p=re.match(r'\d+',hh[1])[0] if len(hh)>1 else ''
        sec=hh[0].replace('_','').replace('LiberPrimus,','1.').replace('LiberSecundus,','2.').replace('LiberTertius,','3.')
        m=re.match(r'(\d\.)?([ivxIVX]+)$',sec);sec=((m[1] or '')+str(rom.get(m[2].upper()) or {'XIV':14,'XV':15,'XVI':16,'XVII':17,'XVIII':18,'XIX':19}[m[2].upper()])) if m else ('1' if w=='Que' else sec)
        # map surface words to analyses
        s=re.sub(r'\s+',' ',tx).strip();sur=WD.findall(s);codes=[];q=0
        toks=[c for c in ts if c[0].isdigit() and c[3]!='PUNCT' and WD.search(c[1])]
        # greedy concat align (multiword tokens like nequicquam)
        ti=0
        for W1 in sur:
            if ti>=len(toks):codes.append(-1);continue
            c=toks[ti];tg=ud2tag(c[3],feats(c[5]),c[9])
            codes.append(T_.add(lk(c[2]) if c[3]!='X' else '?',tg,True,c[1]))
            acc=norm(c[1]);ti+=1
            while ti<len(toks) and acc!=norm(W1) and norm(W1).startswith(acc) and norm(W1).startswith(acc+norm(toks[ti][1])):acc+=norm(toks[ti][1]);ti+=1
            if acc!=norm(W1):
                # resync
                for z in range(ti,min(ti+4,len(toks))):
                    if norm(toks[z][1])==norm(W1):ti=z+1;break
        for q in codes:
            if q>=0:
                z=T_.l[T_.a[q][0]];st5[words[z[2]]['s'] if z[2]>=0 else 6]+=1
        ch.setdefault(sec,[]).append([p,s,'',codes]);dsent[i]=(s,codes,T_,p)
        ids=[T_.l[T_.a[q][0]][2] if q>=0 else -1 for q in codes]
        if 25<len(s)<125:
            for j in set(ids):
                if j>=0:exd[j].append((sum(x<0 for x in ids)*2+len(s)/40,i,s))
    json.dump(dict(l=T_.l,a=T_.a,ch=[[k,v] for k,v in ch.items()]),open(OUT+f'data/b/{w}.json','w'),ensure_ascii=False,separators=(',',':'))
    tot=sum(st5.values());dbooks.append([w,t,desc,[k for k in ch],tot,[st5[k] for k in range(7)]]);print(w,tot,[round(st5[k]/tot,3) for k in range(7)])
ne=0;nd=[]
for i,w in enumerate(words):
    c=sorted(ex.get(i,[]))[:1]
    if c:
        _,b,cc,v=c[0];w['e']=[verses[b,cc,v][0].replace('/',' '),verses[b,cc,v][1].replace('^',''),f'{b} {cc}:{v}']
    elif i in exd:
        z=sorted(exd[i])[0];w['e']=[z[2],'',z[1]];nd.append((w['h'],z[2]))
    else:ne+=1;w['e']=None
print('no example',ne,'dante ex',len(nd));print(nd[:12])
json.dump(dict(b=books,d=dbooks,en=dict(zip(O,EN))),open('/tmp/b/books.json','w'),ensure_ascii=False)
pickle.dump((words,wid,verses,{k:(v[0],v[3]) for k,v in dsent.items()}),open('/tmp/b/w7.pkl','wb'))
