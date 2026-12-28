import sys;sys.path.insert(0,'/tmp/b')
from s5 import *
import s2, os
from dr import O,EN,fs,E_,al
exec(open('/tmp/b/gload.py').read())
OUT='/home/user/latin/';os.makedirs(OUT+'data/b',exist_ok=True)
top,dr_,FF,DD,names,F,D=pickle.load(open('rank.pkl','rb')); V=pickle.load(open('vul.pkl','rb'))
d=json.load(open(fs['SongOfSongs']))
GEN=collections.defaultdict(collections.Counter)
for w,c in T.items():
    for (t,l,_),n in c.items():
        if t[0]=='n' and t[6]!='-':GEN[lk(l)][t[6]]+=n*(5 if _=='P' else 1)
for c in V['Ct']:
    lv=sorted(V['Ct'][c]);ev=sorted(map(int,d[str(c)]));t=[d[str(c)][str(v)].strip() for v in ev]
    if lv!=ev:t=al([V['Ct'][c][v][0] for v in lv],t)
    for v,x in zip(lv,t):E_['Ct',c,v]=x
alt=json.load(open(S+'dr/EntireBible-DR.json'))
for b,e,cs in(('Est','Esther',range(11,17)),('Mal','Malachias',[4])):
    for c in cs:
        dc=alt[e].get(str(c),{});lv=sorted(V[b][c])
        if (b,c,lv[0]) in E_:continue
        ok=sorted(map(int,dc))==lv
        print('fallback',b,c,len(lv),len(dc),ok)
        if ok:
            for v in lv:E_[b,c,v]=dc[str(v)].replace('*','')
print('no english',sum((b,c,v) not in E_ for b in V for c in V[b] for v in V[b][c]))
# corpus form counts and j positions
CF=collections.Counter();JP=collections.defaultdict(set)
for b,B in V.items():
    for ch in B.values():
        for _,tk,tl in ch.values():
            for w,x in zip(tk,tl):
                if not x:continue
                n=norm(w);CF[n]+=1
                w2=w.lower().replace('æ','ae').replace('œ','oe')
                for i,cc in enumerate(w2):
                    if cc=='j':JP[AL.get(x[0][1],x[0][1])].add(n[:i+1])
def J(s,k):
    n=norm(s);
    if len(n)!=len(s):return s
    r=list(s)
    for i,ch in enumerate(n):
        if ch=='i' and n[:i+1] in JP.get(k,()):r[i]='J' if s[i].isupper() else 'j'
    return ''.join(r)
OV={ # principal parts written by hand
'reuertor':'revertor, revertī, reversus sum','ingredior':'ingredior, ingredī, ingressus sum','coepi':'coepī, coepisse, coeptum','operor':'operor, operārī, operātus sum','offero':'offerō, offerre, obtulī, oblātum','propheto':'prophetō, prophetāre, prophetāvī, prophetātum','absconditus':'absconditus, abscondita, absconditum','occurro':'occurrō, occurrere, occurrī, occursum','exurgo':'exsurgō, exsurgere, exsurrēxī, exsurrēctum','eruo':'ēruō, ēruere, ēruī, ērutum','infans':'īnfāns, īnfantis','sequens':'sequēns, sequentis','occultus':'occultus, occulta, occultum','basis':'basis, basis','existo':'existō, existere, exstitī','superior':'superior, superius','ultimus':'ultimus, ultima, ultimum','stantia':'stantia, stantiae','duellum':'duellum, duellī','endecasyllabus':'endecasyllabus, endecasyllaba, endecasyllabum','eptasyllabus':'eptasyllabus, eptasyllaba, eptasyllabum','idioma':'idiōma, idiōmatis','comedia':'cōmēdia, cōmēdiae','excellens':'excellēns, excellentis','diuersus':'dīversus, dīversa, dīversum','ens':'ēns, entis','spiritualis':'spīrituālis, spīrituāle','situs':'situs, sitūs','desinentia':'dēsinentia, dēsinentiae','causo':'causō, causāre, causāvī, causātum','exilium':'exilium, exiliī','differo':'differō, differre, distulī, dīlātum','brauium':'bravium, braviī','sacratus':'sacrātus, sacrāta, sacrātum','deuotus':'dēvōtus, dēvōta, dēvōtum','luminare':'lūmināre, lūmināris','brutum':'brūtum, brūtī','syllogizo':'syllogizō, syllogizāre, syllogizāvī','inferior':'īnferior, īnferius','conueniens':'conveniēns, convenientis','exul':'exul, exulis','tragedia':'tragēdia, tragēdiae','certitudo':'certitūdō, certitūdinis','auctorizo':'auctōrizō, auctōrizāre, auctōrizāvī','gramatica':'grammatica, grammaticae','interimo':'interimō, interimere, interēmī, interēmptum','arena':'arēna, arēnae','uulgare':'vulgāre, vulgāris','quilibet':'quīlibet, quaelibet, quodlibet','unusquisque':'ūnusquisque, ūnaquaeque, ūnumquodque','uos':'vōs, vestrī','se':'sē, suī','huiusmodi':'hujusmodī','perfecte':'perfectē',
'sum':'sum, esse, fuī','possum':'possum, posse, potuī','eo':'eō, īre, iī, itum','fero':'ferō, ferre, tulī, lātum','fio':'fīō, fierī, factus sum','uolo':'volō, velle, voluī','nolo':'nōlō, nōlle, nōluī','malo':'mālō, mālle, māluī','odi':'ōdī, ōdisse','memini':'meminī, meminisse','aio':'ājō (ait, ajunt)','inquam':'inquam (inquit)','oportet':'oportet, oportēre, oportuit','licet':'licet, licēre, licuit','decet':'decet, decēre, decuit','libet':'libet, libēre, libuit','paeniteo':'paenitet, paenitēre, paenituit',
'uis':'vīs (plural vīrēs, vīrium)','bos':'bōs, bovis','deus':'Deus, Deī','iesus':'Jēsūs','caro':'carō, carnis','filius':'fīlius, fīliī','qui':'quī, quae, quod','quis':'quis, quid','is':'is, ea, id','hic':'hic, haec, hoc','ille':'ille, illa, illud','iste':'iste, ista, istud','ipse':'ipse, ipsa, ipsum','idem':'īdem, eadem, idem','ego':'ego, meī','tu':'tū, tuī','nos':'nōs, nostrī','unus':'ūnus, ūna, ūnum','duo':'duo, duae, duo','tres':'trēs, tria','mille':'mīlle, plural mīllia','alius':'alius, alia, aliud','alter':'alter, altera, alterum','sui':'suī, sibi, sē','aliquis':'aliquis, aliquid','quisquam':'quisquam, quidquam','quidam':'quīdam, quaedam, quoddam','quisque':'quisque, quaeque, quodque','quicumque':'quīcumque, quaecumque, quodcumque','uterque':'uterque, utraque, utrumque','nemo':'nēmō, nēminis','nihil':'nihil','nullus':'nūllus, nūlla, nūllum','ullus':'ūllus, ūlla, ūllum','quisquis':'quisquis, quidquid','quispiam':'quispiam, quidpiam','ambo':'ambō, ambae, ambō','plus':'plūs, plūris','pascha':'Pascha, Paschae / Paschatis','pharisaeus.n':'Pharisaeus, Pharisaeī','iudaeus.n':'Jūdaeus, Jūdaeī','christus.n':'Christus, Christī','leuites.n':'Levītēs, Levītae','apostolus.n':'apostolus, apostolī','excelsus.a':'excelsus, excelsa, excelsum','euangelium.n':'ēvangelium, ēvangeliī','scriptura.n':'scrīptūra, scrīptūrae','oriens.n':'oriēns, orientis','malum':'malum, malī','liber.n':'liber, librī','liber.a':'līber, lībera, līberum','furor.n':'furor, furōris','furor.v':'fūror, fūrārī, fūrātus sum','mundus':'mundus, mundī','nouissimus':'novissimus, novissima, novissimum','medium':'medium, mediī','castra':'castra, castrōrum','uiscera':'vīscera, vīscerum','arma':'arma, armōrum','gesta':'gesta, gestōrum','azyma':'azȳma, azȳmōrum','liberi':'līberī, līberōrum','uicis':'vicis (genitive), vicem, vice','dilectus':'dīlēctus, dīlēcta, dīlēctum','desertus':'dēsertus, dēserta, dēsertum','prex':'prex, precis','frux':'frūx, frūgis','proximum':'proximum, proximī','sapio':'sapiō, sapere, sapīvī','edo':'edō, edere (ēsse), ēdī, ēsum','inimicus':'inimīcus, inimīcī','senex':'senex, senis','gigno':'gignō, gignere, genuī, genitum','redimo':'redimō, redimere, redēmī, redēmptum','amen':'āmēn','rabbi':'rabbī','potis':'potis, pote; potior, potissimus','quamplures':'quamplūrēs, quamplūra','sescenti':'sescentī, sescentae, sescenta','quingenti':'quīngentī, quīngentae, quīngenta','ducenti':'ducentī, ducentae, ducenta','uates':'vātēs, vātis','pauper':'pauper, pauperis','uetus':'vetus, veteris','nequam':'nēquam','fas':'fās','suus':'suus, sua, suum','tuus':'tuus, tua, tuum','meus':'meus, mea, meum','noster':'noster, nostra, nostrum','uester':'vester, vestra, vestrum','omnis':'omnis, omne','monarcha':'monarcha, monarchae','tot':'tot'}
OV.update({'uas':'vās, vāsis','gaudeo':'gaudeō, gaudēre, gāvīsus sum','nascor':'nāscor, nāscī, nātus sum','crucifigo':'crucifīgō, crucifīgere, crucifīxī, crucifīxum','talis':'tālis, tāle','qualis':'quālis, quāle','quantus':'quantus, quanta, quantum','aries':'ariēs, arietis','confido':'cōnfīdō, cōnfīdere, cōnfīsus sum','solum':'sōlum','resisto':'resistō, resistere, restitī','crux':'crux, crucis','scandalizo':'scandalizō, scandalizāre, scandalizāvī, scandalizātum','esurio':'ēsuriō, ēsurīre, ēsurīvī','audeo':'audeō, audēre, ausus sum','ficus':'fīcus, fīcūs','ibi':'ibi','ubi':'ubi','foris':'forīs','adfligo':'afflīgō, afflīgere, afflīxī, afflīctum','uado':'vādō, vādere','clarifico':'clārificō, clārificāre, clārificāvī, clārificātum','pertranseo':'pertrānseō, pertrānsīre, pertrānsiī','uesco':'vēscor, vēscī','cognomino':'cognōminō, cognōmināre, cognōmināvī, cognōminātum','sal':'sāl, salis','iustificatio':'jūstificātiō, jūstificātiōnis','defungor':'dēfungor, dēfungī, dēfūnctus sum','interior':'interior, interius','soleo':'soleō, solēre, solitus sum','desolo':'dēsōlō, dēsōlāre, dēsōlāvī, dēsōlātum','mendax':'mendāx, mendācis','misericors':'misericors, misericordis','castrametor':'castramētor, castramētārī, castramētātus sum','honorifico':'honōrificō, honōrificāre, honōrificāvī, honōrificātum','paratus':'parātus, parāta, parātum','conspergo':'cōnspergō, cōnspergere, cōnspersī, cōnspersum','infra':'īnfrā','dependeo':'dēpendeō, dēpendēre','mortalis':'mortālis, mortāle','italus':'Italus, Itala, Italum','habitudo':'habitūdō, habitūdinis','consisto':'cōnsistō, cōnsistere, cōnstitī','poetor':'poētor, poētārī, poētātus sum','papa':'pāpa, pāpae','uersificor':'versificor, versificārī, versificātus sum','pertingo':'pertingō, pertingere','innotesco':'innōtēscō, innōtēscere, innōtuī','retineo':'retineō, retinēre, retinuī, retentum','nequeo':'nequeō, nequīre, nequīvī','mensuro':'mēnsūrō, mēnsūrāre, mēnsūrāvī, mēnsūrātum','adtingo':'attingō, attingere, attigī, attāctum','dubium':'dubium, dubiī','praenoto':'praenotō, praenotāre, praenotāvī, praenotātum','adstruo':'astruō, astruere, astrūxī, astrūctum','subsisto':'subsistō, subsistere, substitī','unio':'ūniō, ūnīre, ūnīvī, ūnītum','contrarietas':'contrārietās, contrārietātis','sanctus':'sānctus, sāncta, sānctum','benedictus':'benedictus, benedicta, benedictum','adfero':'afferō, afferre, attulī, allātum','adplico':'applicō, applicāre, applicāvī, applicātum','dico':'dīcō, dīcere, dīxī, dictum'})
SIMPLE=dict(quod='quod',forte='forte',similiter='similiter',tantum='tantum',ample='amplē, amplius',circa='circā',primum='prīmum',ualde='valdē',absque='absque',multum='multum',longe='longē',uere='vērē',uerumtamen='vērumtamen',prius='prius',illuc='illūc',male='male',alioquin='aliōquīn',priusquam='priusquam',seorsum='seorsum',usquequo='ūsquequō',gratis='grātīs',recte='rēctē',natu='nātū',potius='potius',certe='certē',quotquot='quotquot',nec='nec',seu='seu',potissime='potissimē',immediate='immediātē',totaliter='tōtāliter',facile='facile',iniuste='injūstē',dummodo='dummodo',plerumque='plērumque',quodammodo='quōdammodo')
def pick(l,tags,k,want=None):
    best=None
    for t in tags:
        for (f,ll) in P[k,l].get(t,()):
            n=norm(f);cp=len(os.path.commonprefix([n,re.sub(r'\d','',norm(l))]));bad=f.endswith('īs') and not(t[7] in'dba' and t[2]=='p' or t[0]=='v')
            s=(CF[n]>0,cp,not bad,min(CF[n],50),-abs(len(n)-len(l)) )
            if want and want(n):s=(True,99,not bad,0,0 )
            if best is None or s>best[0]:best=(s,f)
        if best:break
    return best and best[1]
def lem(k,p):
    c=byk.get(k,[]);
    if not c:return None
    pr={'n':'n','v':'v','a':'a'}.get(p)
    def sc(l):
        ts=P[k,l];return (any(t[0]==pr for t in ts) if pr else any(t[0] in'dcrpme' for t in ts), l==l.lower(), sum(CF[n] for n in {norm(f) for t in ts if t[0]==(pr or t[0]) for f,_ in ts[t]}))
    return max(c,key=sc)
def ng(l,k):
    if k in GEN and sum(GEN[k].values())>=2:return GEN[k].most_common(1)[0][0]
    ts=P[k,l];g=collections.Counter(t[6] for t in ts if t[0]=='n')
    if not g:return ''
    m=g.most_common();return m[0][0]
def head(k,p,g=''):
    key=f'{k}.{p}'
    if key in OV:return OV[key]
    if k in OV:return OV[k]
    if k in SIMPLE:return SIMPLE[k]
    l=lem(k,p)
    if not l:return None
    if p=='n':
        x=ng(l,k);pl='plural noun' in g
        a=pick(l,[f'n-p---{x}n-'] if pl else [f'n-s---{x}n-','n-p---%sn-'%x],k,(lambda n:n==k));b=pick(l,[f'n-p---{x}g-'] if pl else [f'n-s---{x}g-','n-p---%sg-'%x],k)
        if a:return a+(', '+b if b and norm(b)!=norm(a) or b and b!=a else (', '+b if b else ''))
    if p=='v':
        dep=k.endswith('or');u='p' if dep else 'a'
        a=pick(l,[f'v1spi{u}---','v3spia---'],k,lambda n:n==k);b=pick(l,[f'v--pn{u}---'],k)
        if dep:
            m=pick(l,['v-srppmn-'],k);c=m+' sum' if m else None;d_=None
        else:c=pick(l,['v1sria---'],k,None);d_=pick(l,['v-srppnn-','v-srppna-','v-sfpann-'],k)
        if not c and not dep:
            c=pick(l,['v3sria---'],k);c=c[:-2]+'ī' if c else (b[:-3]+'āvī' if b and b.endswith('āre') else None)
        if not d_ and not dep and b and b.endswith('āre'):d_=b[:-3]+'ātum'
        if not c and dep and b and b.endswith('ārī'):c=b[:-3]+'ātus sum'
        r=[x for x in(a,b,c,d_) if x]
        if a:return ', '.join(r)
    if p=='a':
        a=pick(l,['a-s---mn-'],k,lambda n:n==k);f=pick(l,['a-s---fn-'],k);n=pick(l,['a-s---nn-'],k)
        if a:
            if f and n and norm(f)!=norm(a):return f'{a}, {f}, {n}'
            if n and norm(n)!=norm(a):return f'{a}, {n}'
            ge=pick(l,['a-s---mg-','a-s---fg-'],k);return a+(', '+ge if ge else '')
    ts=P[k,l]
    for t in sorted(ts,key=lambda t:t[0] not in 'dcrpme'):
        for f,_ in ts[t]:
            if norm(f)==k:return f
    f=next(iter(ts.values()))[0][0]
    return l
def forms(k,p):
    l=lem(k,p)
    if not l:return None
    if p=='n':
        g=ng(l,k);r=[J(pick(l,[f'n-{num}---{g}{c}-'],k) or '–',k) for c in'ngdab' for num in'sp']
        return r if sum(x!='–' for x in r)>=5 else None
    if p=='v':
        u='p' if k.endswith('or') else 'a'
        q=[f'v{a}{b}pi{u}---' for a,b in('1s','2s','3s','1p','2p','3p')]+[f'v3sii{u}---',f'v3sfi{u}---','v3sria---',f'v3sps{u}---','v-sppamn-','v-srppmn-']
        r=[J(pick(l,[t],k) or '–',k) for t in q];return r if sum(x!='–' for x in r)>=6 else None
def pclass(k,p):
    if p in'nva':return p
    c=collections.Counter()
    for (l,q),n in F.items():
        if l==k:c[q]+=n
    ts=set()
    for v in(T,):pass
    return 'x'
# word list with stages
W_=[];seen=set()
import itertools
tl=[(l,p) for l,p in top]+[(l,p) for l,p in dr_]
def key(l,p):
    if f'{l}.{p}' in G:return f'{l}.{p}'
    return l
extra=[('iudaeus','n'),('apostolus','n'),('euangelium','n'),('christus','n'),('pharisaeus','n'),('excelsus','a'),('pascha','n'),('scriptura','n'),('oriens','n'),('leuites','n')]
al2={'exsurgo':'exurgo','ex(s)urgo':'exurgo','alioqui(n)':'alioquin','s(e)orsum':'seorsum','ung(u)o':'ungo','dext(e)ra':'dextera'}
order=[]
for l,p in tl:
    l=al2.get(l,l);l=AL.get(l,l);kk=key(l,p)
    if kk not in G or kk in seen:continue
    seen.add(kk);order.append((l,p,kk))
for n,(l,p) in enumerate(extra):
    kk=key(l,p)
    if kk not in seen:seen.add(kk);order.insert(180+n*14,(l,p,kk))
for kk in G:
    if kk not in seen:print('unplaced',kk)
cut=[300,700,1150,sum(1 for l,p,kk in order if any(kk==key(AL.get(a,a),b) for a,b in ()) )]
nv=0
topk={AL.get(al2.get(l,l),al2.get(l,l)) for l,p in top}|{l for l,p in extra}
order=[o for o in order if o[0] in topk]+[o for o in order if o[0] not in topk]
nv=sum(o[0] in topk for o in order);bounds=[0,300,700,1150,nv,len(order)];print('bounds',bounds)
PN={'r':'preposition','c':'conjunction','d':'adverb','p':'pronoun','m':'number','e':'exclamation'}
fpos=collections.defaultdict(collections.Counter)
for (l,q),n in F.items():pass
rawpos=collections.defaultdict(collections.Counter)
for B in V.values():
    for ch in B.values():
        for _,tk,tls in ch.values():
            for x in tls:
                if x:rawpos[AL.get(x[0][1],x[0][1])][x[0][0][0]]+=1
for i,h,t,ts in __import__('dante').S_:
    for c in ts:
        if c[3]!='PUNCT':rawpos[AL.get(lk(c[2]),lk(c[2]))][ud2tag(c[3],{})[0]]+=1
wid={};words=[];badh=[]
for i,(l,p,kk) in enumerate(order):
    g=G[kk];h=head(l,p,g)
    if not h:badh.append(kk);h=l
    h=', '.join(J(x,l) for x in h.split(', '))
    st_=next(s for s in range(5) if i<bounds[s+1])+1
    if p=='n':
        L=lem(l,'n');gd={'m':'masculine','f':'feminine','n':'neuter'}.get(ng(L,l) if L else '','');
        gd={'uulgare':'neuter','idioma':'neuter','ens':'neuter','brauium':'neuter','luminare':'neuter','exilium':'neuter','duellum':'neuter','brutum':'neuter','stantia':'feminine','comedia':'feminine','tragedia':'feminine','desinentia':'feminine','certitudo':'feminine','gramatica':'feminine','arena':'feminine','basis':'feminine','situs':'masculine','exul':'masculine','deus':'masculine','iudaeus':'masculine'}.get(l,gd)
        lab='noun'+(', '+gd if gd else '')
    elif p=='v':lab='verb'
    elif p=='a':lab='adjective'
    else:
        c=[q for q,_ in rawpos[l].most_common(3) if q in PN];lab=PN[c[0]] if c else 'word'
        if l in SIMPLE and lab=='word':lab='adverb'
    wid.setdefault(l,{})[p]=i
    words.append(dict(k=l,p=p,h=h,l=lab,g=g,s=st_,f=forms(l,p),n=F.get((l,p),0)+0,d=D.get((l,p),0)))
print('bad heads',badh);print(len(words))
def widof(l,pos):
    l=AL.get(l,l);d_=wid.get(l)
    if not d_:return -1
    p=pc(pos) if 'pc' in globals() else (pos if pos in'nva' else 'x')
    return d_.get(p,next(iter(d_.values())))

def fixes():
    H={'os.n':('ōs, ōris',"mouth, face; (os, ossis) bone"),'diues.a':('dīves, dīvitis',None),'ample.x':('amplius','more, any longer'),'perfectus.a':('perfectus, perfecta, perfectum',None),
     'parens.n':('parēns, parentis',None),'accido.v':('accidō, accidere, accidī',None),'incido.v':('incidō, incidere, incidī','fall into; (incīdō) cut into'),'excido.v':('excidō, excidere, excidī','fall out; (excīdō) cut out'),
     'concido.v':('concidō, concidere, concidī','fall down; (concīdō) cut up'),'lutum.n':('lutum, lutī',None),'pactus.n':('pactum, pactī',None),'puta.x':('puta',None),'leuis.a':('levis, leve',None),'nitor.v':('nītor, nītī, nīsus sum','strive, lean on')}
    n=0
    for w in words:
        k=w['k']+'.'+w['p']
        if k not in H:continue
        n+=1;h,g=H[k];w['h']=h
        if g:w['g']=g
        f=w['f']
        if not f:continue
        if k=='os.n':f[0]=f[6]='ōs'
        elif k=='parens.n':w['f']=[x.replace('pār','par') for x in f]
        elif k=='lutum.n':w['f']=[x.replace('lūt','lut') for x in f]
        elif k=='pactus.n':w['l']='noun, neuter';w['f']=['pactum','pacta','pactī','pactōrum','pactō','pactīs','pactum','pacta','pactō','pactīs']
        elif k.endswith('cido.v'):w['f']=[x.replace('cīd','cid') for x in f];w['f'][11]='–'
    assert n==len(H),n
fixes()
pickle.dump((words,wid,E_,JP),open('w.pkl','wb'))
if __name__=='__main__':
    for w in words:print(w['h'],'|',w['l'],'|',w['g'][:40])
