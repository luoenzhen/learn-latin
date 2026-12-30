"""Last step of the data build: corrections found in review, and noun and verb tables made by rule.
Run from the root of the repository. It is safe to run again."""
import json, glob, re, sys, unicodedata
# The easy readings were analysed by program. These are the words it got wrong: (text, line, word) -> tag, headword if that was wrong too.
GR = {('a2',6,1):'n-p---fn',('a2',9,3):'n-s---fn',('a3',4,1):('p-s---fn','ūnus, ūna, ūnum'),('a3',8,3):'v3spia',('a3',8,7):'p3s---ma',('a3',9,2):'v3spia',('a5',3,2):'n-s---md',('a5',4,2):'n-p---ma',('a5',8,7):'r',
 ('a6',2,5):'n-s---mv',('a6',6,3):'a-p---mn',('a6',6,4):'n-p---mn',('a6',9,3):'n-s---mv',('a6',9,8):'r',('a7',3,6):'n-p---mn',('a7',6,4):'n-s---md',('a7',6,6):'n-s---nd',('a7',9,11):('p-s---mn','hic, haec, hoc'),('a7',10,4):'n-s---nn',
 ('a8',4,1):'n-p---ma',('a8',9,4):'p-s---mn',('a9',1,1):'n-s---mn',('a9',2,6):'r',('a9',3,9):('n-s---md','rēx, rēgis'),('a9',8,10):('n-s---mg','lacus, lacūs'),
 ('a10',3,1):('p-s---fn','ūnus, ūna, ūnum'),('a10',3,2):('a-s---fn','latus, lateris'),('a10',3,12):'v-sppafn',('a10',4,10):'n-s---mv',('a10',8,7):'n-s---fn',('a10',9,3):('n-s---mn','juvenis, juvenis')}
def nfc(s): return unicodedata.normalize('NFC', s)
def bare(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower()
H = {  # id: headword, label or None, meaning or None
 157:('surgō, surgere, surrēxī, surrēctum',),729:('prophētō, prophētāre, prophētāvī, prophētātum',),739:('ō','exclamation'),2064:('heu','exclamation'),
 60:('ajō (ait, ajunt)',),74:('nē','conjunction'),122:('contrā','preposition'),151:('exeō, exīre, exiī, exitum',),178:('abeō, abīre, abiī, abitum',),
 196:('occīdō, occīdere, occīdī, occīsum',None,'kill'),218:('trānseō, trānsīre, trānsiī, trānsitum',),225:('intrō, intrāre, intrāvī, intrātum',),
 314:('pereō, perīre, periī, peritum',),344:('ējiciō, ējicere, ējēcī, ējectum',),369:('ēdūcō, ēdūcere, ēdūxī, ēductum',None,'lead out, bring out'),372:('suprā','preposition'),
 392:('spēs, speī',),439:('paenitentia, paenitentiae',),449:('intellegō, intellegere, intellēxī, intellēctum',),490:('hērēditās, hērēditātis',),491:('ministrō, ministrāre, ministrāvī, ministrātum',),
 526:('initium, initiī',),531:('abundō, abundāre, abundāvī, abundātum',),552:('cubitus, cubitī',),562:('proelium, proeliī',),564:('jūstificō, jūstificāre, jūstificāvī, jūstificātum',),
 574:('obsecrō, obsecrāre, obsecrāvī, obsecrātum',),603:('prōjiciō, prōjicere, prōjēcī, prōjectum',),640:('prior, prius',),680:('circumdō, circumdare, circumdedī, circumdatum',),
 698:('conterō, conterere, contrīvī, contrītum',),718:('remaneō, remanēre, remānsī, remānsum',),726:('trānsferō, trānsferre, trānstulī, trānslātum',),734:('dispergō, dispergere, dispersī, dispersum',),
 745:('praetereō, praeterīre, praeteriī, praeteritum',),746:('dēdūcō, dēdūcere, dēdūxī, dēductum',),777:('sepulcrum, sepulcrī',),805:('parcō, parcere, pepercī, parsum',),808:('pecus, pecoris',),
 809:('oboediō, oboedīre, oboedīvī, oboedītum',),810:('īnferō, īnferre, intulī, illātum',),827:('proximum, proximī','noun, neuter'),835:('rapiō, rapere, rapuī, raptum',),853:('epistula, epistulae',),
 854:('convocō, convocāre, convocāvī, convocātum',),863:('bracchium, bracchiī',),915:('reliquiae, reliquiārum',),927:('edō, edere (ēsse), ēdī, ēsum',None,'eat'),
 937:('subjiciō, subjicere, subjēcī, subjectum',),942:('requīrō, requīrere, requīsīvī, requīsītum',),945:('prīncipium, prīncipiī',),980:('odium, odiī',),
 1013:('spīritālis, spīritāle',None,'spiritual'),1032:('prōferō, prōferre, prōtulī, prōlātum',),1045:('faenum, faenī',),1121:('contineō, continēre, continuī, contentum',),
 1130:('adsum, adesse, adfuī, adfutūrum',),1137:('sescentī, sescentae, sescenta','number'),1145:('sacerdōtium, sacerdōtiī',),1183:('redeō, redīre, rediī, reditum',),1187:('vēscor, vēscī',None,'feed on, eat (+ abl.)'),
 1188:('solium, soliī',),1199:('ineō, inīre, iniī, initum',),1210:('circumeō, circumīre, circumiī, circumitum',),1217:('īnfāns, īnfantis','noun, masculine'),1235:('operārius, operāriī',),
 1250:('reperiō, reperīre, repperī, repertum',),1299:('usquequō',),1310:('dispōnō, dispōnere, disposuī, dispositum',),1314:('alteruter, alterutra, alterutrum',),1324:('īnstō, īnstāre, īnstitī',),
 1326:('cēna, cēnae',),1370:('sollemnitās, sollemnitātis',),1389:('rabbī','noun, masculine'),1393:('tantus, tanta, tantum',),1398:('uter, utris',None,'wineskin'),
 1402:('siquidem',),1414:('mendāx, mendācis','adjective'),1453:('incrēdulus, incrēdula, incrēdulum',),1474:('arcessō, arcessere, arcessīvī, arcessītum',),1499:('sanciō, sancīre, sānxī, sānctum',),
 1507:('umerus, umerī',),1513:('dēliciae, dēliciārum',None,'delight (plural noun)'),1520:('doleō, dolēre, doluī',),1545:('cōnferō, cōnferre, contulī, collātum',),1547:('leprōsus, leprōsa, leprōsum',),
 1572:('metuō, metuere, metuī',),1614:('praesidium, praesidiī',),1670:('oboedientia, oboedientiae',),1683:('quīngentī, quīngentae, quīngenta','number'),1712:('īnfrā','adverb'),1749:('mortālis, mortāle','adjective'),
 1751:('distō, distāre',),1755:('restō, restāre, restitī',),1785:('arbitrium, arbitriī',),1819:('asserō, asserere, asseruī, assertum',),1936:('adeō','adverb','so much, to such a degree'),1955:('prōdeō, prōdīre, prōdiī, prōditum',),
 1973:('vacō, vacāre, vacāvī, vacātum',),137:('ōs, ōris',None,'mouth, face'),837:('orbis, orbis',None,'circle; the world'),1418:('prex, precis',None,'prayer (usually plural)'),1527:('frūx, frūgis',None,'crops, fruit (usually plural)'),1405:('āctiō, āctiōnis',None,'action'),1597:('nātū',None,'by birth'),1779:('tum',None,'then'),148:('eō, īre, īvī, itum',),313:('introeō, introīre, introīvī, introitum',),871:('ēsuriō, ēsurīre, ēsuriī',),975:('fīcus, fīcī',),987:('frōns, frontis',None,'forehead'),
 1148:('vallis, vallis',),1160:('incidō, incidere, incidī',None,'fall into'),1445:('excidō, excidere, excidī',None,'fall out'),1482:('applicō, applicāre, applicuī, applicātum',),1502:('concidō, concidere, concidī',None,'fall down'),
 1642:('coetus, coetūs',None,'gathering, assembly'),1890:('neglegō, neglegere, neglēxī, neglēctum',),2115:('impediō, impedīre, impedīvī, impedītum',),
 2002:('sēnsuālis, sēnsuāle',),
}
N = {  # a line about spelling or look-alikes, shown once the answer is known
 837:'*Orbis terrārum*, the circle of lands, means the world.',1418:'Usually plural: *precēs*.',1527:'Usually plural: *frūgēs*.',1405:'*Āctiō grātiārum* means thanksgiving.',1597:'*Major nātū* means elder.',1779:'*Tum … tum* means both … and.',
 137:'*Os, ossis* with a short o means bone. Its plural is *ossa*.',
 196:'*Occidō* with a short i means fall or set, as the sun does.',
 927:'*Ēdō, ēdere, ēdidī* with a long e means give out or produce.',
 987:'*Frōns, frondis* means leaf or foliage.',
 1160:'*Incīdō* with a long i means cut into.',
 1445:'*Excīdō* with a long i means cut out.',
 1502:'*Concīdō* with a long i means cut up.',
 1398:'*Uter, utra, utrum* means which of two.',
 1642:'*Coitus, coitūs* means union or intercourse.',
 3:'Common forms: *ejus* his, her; *eum* him; *eam* her; *eī* to him, to her; *eōrum* their.',
 10:'Common forms: *mē* me; *mihi* to me.',
 21:'Common forms: *tē* you; *tibi* to you.',
 62:'Common forms: *sē* or *sēsē*; *sibi* to himself, to themselves.',
 14:'Common forms: *hunc, hanc* this (object); *hujus* of this; *huic* to this.',
 188:'The first half changes: *quemcumque*, *quācumque*, *quōcumque*.',
 259:'Common forms: *alicujus* of someone; *alicui* to someone.',
 328:'Common forms: *eōdem*, *ejusdem*, *eumdem*.',
 58:'Compared: *plūs, plūrēs* more; *plūrimus* most.',
 65:'Compared: *major* greater; *maximus* greatest.',
 79:'Compared: *melior* better; *optimus* best.',
 112:'Compared: *pejor* worse; *pessimus* worst.',
 478:'Compared: *minor* smaller; *minimus* smallest.',
 276:'*Maximē* means most of all.',
 358:'Compared: *melius* better; *optimē* best.',
 514:'Compared: *plūs* more; *plūrimum* most.',
 891:'Compared: *pejus* worse; *pessimē* worst.',
 1018:'Compared: *minus* less; *minimē* least, not at all.',
 1124:'*Jūnior* means younger.',
 1706:'*Suprēmus* means highest or last.',
 25:'Written *ā* before most consonants.',
 49:'Often shortened to *nec*.',
 1721:'The short form of *neque*.',
 319:'The same word as *sē, suī*, met here in joined forms: *sēcum* with himself, *sēmetipsum* himself.',
 108:'Often shortened to *ac*.',
 1162:'The command *mementō* means remember!',
 364:'Common forms: *quemquam*, *cujusquam*.',
 274:'Both halves change: *ūnīcuique* to each one.',
}
ALT = {265: 'tanquam', 315: 'quatuor', 439: 'poenitentia', 449: 'intelligō', 490: 'haerēditās', 562: 'praelium', 727: 'quicquid', 776: 'nunquam', 777: 'sepulchrum', 809: 'obēdiō', 853: 'epistola', 863: 'brāchium', 990: 'quotīdiē', 1013: 'spīrituālis', 1045: 'foenum', 1137: 'sexcentī', 1326: 'coena', 1370: 'solemnitās', 1382: 'caeremōnia', 1429: 'quippiam', 1474: 'accersō', 1507: 'humerus', 1568: 'coenāculum', 1583: 'poenitet', 1670: 'obēdientia', 1890: 'negligō', 1475: 'inpossibilis', 472: 'expectō', 1694: 'autōritās', 1699: 'phylosophus', 1743: 'ymō', 1760: 'Ytalus', 1761: 'quanquam', 1764: 'sillaba', 1768: 'ydiōma', 1839: 'oppiniō', 1880: 'autor', 1905: 'trisillabus', 1914: 'sillogismus', 1938: 'phylosophia', 1952: 'stylus', 1669: 'offitium', 806: 'ymāgō', 234: 'nichil', 222: 'Cristus', 2078: 'yrsūtus', 2076: 'gramatica', 1159: 'comūnis', 1793: 'inmediātē', 1010: 'spetiēs', 71: 'celum', 1628: 'sepe', 1830: 'littus', 416: 'hostium', 1961: 'sillogizō', 2025: 'phylosophor', 1979: 'inmeritus', 982: 'lictera', 543: 'monimentum'}
PL_ONLY = {'castra','arma','gesta','viscera','reliquiae','tenebrae','divitiae','insidiae','nuptiae','primitiae','liberi','azyma','deliciae','viscera'}
ISTEM = set('''ars auris avis carnis caro pars civis collis cor dens finis fons frons gens hostis ignis mare mensis messis mons mors navis nox nubes orbis ovis panis- parens- pellis piscis sedes sors stirps testis turris urbs vallis valles vectis vestis vitis
 mens oriens occidens serpens torrens sapiens gentilis uter rete altare animal tribunal exemplar vulgare volatile luminare infans'''.split())
SG_ONLY = {'christus','aurum','argentum'}
IRR = {
 'deus':['Deus','diī','Deī','deōrum','Deō','diīs','Deum','deōs','Deō','diīs'],
 'domus':['domus','domūs','domūs','domōrum','domuī','domibus','domum','domōs','domō','domibus'],
 'bos':['bōs','bovēs','bovis','boum','bovī','bōbus','bovem','bovēs','bove','bōbus'],
 'vis':['vīs','vīrēs','–','vīrium','–','vīribus','vim','vīrēs','vī','vīribus'],
 'vicis':['–','vicēs','vicis','–','–','vicibus','vicem','vicēs','vice','vicibus'],
 'requies':['requiēs','–','requiētis','–','requiētī','–','requiem','–','requiē','–'],
 'aer':['āēr','āerēs','āeris','āerum','āerī','āeribus','āera','āerēs','āere','āeribus'],
 'pascha':['Pascha','–','Paschae','–','Paschae','–','Pascha','–','Paschā','–'],
 'levites':['Levītēs','Levītae','Levītae','Levītārum','Levītae','Levītīs','Levītēn','Levītās','Levītē','Levītīs'],
 'filia':['fīlia','fīliae','fīliae','fīliārum','fīliae','fīliābus','fīliam','fīliās','fīliā','fīliābus'],
 'anima':['anima','animae','animae','animārum','animae','animābus','animam','animās','animā','animābus'],
 'sal':['sāl','salēs','salis','salum','salī','salibus','salem','salēs','sale','salibus'],
 'lac':['lac','–','lactis','–','lactī','–','lac','–','lacte','–'],
 'ens':['ēns','entia','entis','entium','entī','entibus','ēns','entia','ente','entibus'],
 'fames':['famēs','famēs','famis','famum','famī','famibus','famem','famēs','famē','famibus'],
 'caelum':['caelum','caelī','caelī','caelōrum','caelō','caelīs','caelum','caelōs','caelō','caelīs'],
 'locus':['locus','loca','locī','locōrum','locō','locīs','locum','loca','locō','locīs'],
 'cor':['cor','corda','cordis','cordium','cordī','cordibus','cor','corda','corde','cordibus'],
 'vesper':['vesper','vesperī','vesperī','vesperōrum','vesperō','vesperīs','vesperum','vesperōs','vespere','vesperīs'],
 'navis':['nāvis','nāvēs','nāvis','nāvium','nāvī','nāvibus','nāvem','nāvēs','nāvī','nāvibus'],
 'turris':['turris','turrēs','turris','turrium','turrī','turribus','turrim','turrēs','turre','turribus'],
 'vas':['vās','vāsa','vāsis','vāsōrum','vāsī','vāsīs','vās','vāsa','vāse','vāsīs'],
}
def noun(r):
    if 'v' in r[1][:1] and r[1].startswith(('vīs (','vicis (')): return IRR[bare(r[1].split()[0])]
    N,_,G = r[1].partition(',');N=N.strip();G=G.split(',')[0].split('/')[0].strip();b=bare(N);neu='neuter' in r[2]
    if b in IRR and IRR[b]: return IRR[b]
    if not G: return r[4]
    if b in PL_ONLY:
        if G.endswith('ārum'): t=G[:-4]; return ['–',t+'ae','–',G,'–',t+'īs','–',t+'ās','–',t+'īs']
        if G.endswith('ōrum'):
            t=G[:-4];a=N; return ['–',N,'–',G,'–',t+'īs','–',(N if neu else t+'ōs'),'–',t+'īs']
        t=G[:-2]; return ['–',N,'–',G,'–',t+'ibus','–',N,'–',t+'ibus']
    if G.endswith('ae'): t=G[:-2]; f=[N,t+'ae',t+'ae',t+'ārum',t+'ae',t+'īs',t+'am',t+'ās',t+'ā',t+'īs']
    elif G.endswith('ēī') or b in('fides','spes','res'):
        t=G[:-2]; e='ēī' if G.endswith('ēī') else 'eī'; f=[N,t+'ēs',G,t+'ērum',G,t+'ēbus',t+'em',t+'ēs',t+'ē',t+'ēbus']
    elif G.endswith('ūs'):
        t=G[:-2]; d='ubus' if b in('tribus','arcus','lacus') else 'ibus'
        f=[N,t+'ua',G,t+'uum',t+'ū',t+d,N,t+'ua',t+'ū',t+d] if neu else [N,G,G,t+'uum',t+'uī',t+d,t+'um',G,t+'ū',t+d]
    elif G.endswith('ī'):
        t=G[:-1]; f=[N,t+'a',G,t+'ōrum',t+'ō',t+'īs',N,t+'a',t+'ō',t+'īs'] if neu else [N,t+'ī',G,t+'ōrum',t+'ō',t+'īs',t+'um',t+'ōs',t+'ō',t+'īs']
    elif G.endswith('is'):
        t=G[:-2]; i=b in ISTEM or b+'-' in ISTEM and False; ni=neu and bare(N)[-1] in'elr' and b in ISTEM; gp='ium' if i or ni else 'um'
        if neu: pl=t+('ia' if ni else 'a'); f=[N,pl,G,t+gp,t+'ī',t+'ibus',N,pl,t+('ī' if ni and b!='rete' else 'e'),t+'ibus']
        else: f=[N,t+'ēs',G,t+gp,t+'ī',t+'ibus',t+'em',t+'ēs',t+('ī' if b=='gentilis' else 'e'),t+'ibus']
    else: return r[4]
    if b in SG_ONLY: f=[x if k%2==0 else '–' for k,x in enumerate(f)]
    return f
SHORT=str.maketrans('āēīōū','aeiou')
def verb(r):
    p=[x.strip() for x in r[1].split('(')[0].split(',')] if '(' not in r[1] else [x.strip() for x in re.sub(r'\s*\(.*?\)','',r[1]).split(',')]
    b=bare(p[0])
    if b.startswith('inquam'): return ['inquam','inquis','inquit','inquimus','inquitis','inquiunt','inquiēbat','inquiet','inquit','–','–','–']
    if len(p)<2: return r[4]
    a,inf=p[0],p[1]
    dep=a.endswith('or');perf=next((x for x in p[2:3]),'');pp=p[3] if len(p)>3 else ''
    if re.search(r'(sum|eō)$',a) and inf.endswith(('esse','īre')) and not (a.endswith('eō') and inf.endswith('ēre')): return r[4] if b=='sum' else irr(r,a,inf,perf,pp)
    if inf in('velle','nōlle','mālle','posse') or inf.endswith('ferre') or b in('fio','coepi','odi','memini') : return irr(r,a,inf,perf,pp)
    if inf.endswith('ārī') or inf.endswith('āre') or b in('do','circumdo'): c=1;s=inf[:-3]
    elif inf.endswith('ērī') or inf.endswith('ēre'): c=2;s=inf[:-3]
    elif inf.endswith('īrī') or inf.endswith('īre'): c=4;s=inf[:-3]
    elif a.endswith(('iō','ior')): c=5;s=a[:-3] if dep else a[:-2]
    else: c=3;s=a[:-2] if dep else a[:-1]
    if a=='orior': c=5;s='or'
    imp=not a.endswith(('ō','or'))
    v={1:('ā','a','ābat','ābit','et','āns','ant','ābātur','ābitur','ētur'),2:('ē','e','ēbat','ēbit','eat','ēns','ent','ēbātur','ēbitur','eātur'),3:('i','i','ēbat','et','at','ēns','unt','ēbātur','ētur','ātur'),
       5:('i','i','iēbat','iet','iat','iēns','iunt','iēbātur','iētur','iātur'),4:('ī','i','iēbat','iet','iat','iēns','iunt','iēbātur','iētur','iātur')}[c]
    L,S=v[0],v[1]
    if dep:
        R={1:'āris',2:'ēris',3:'eris',5:'eris',4:'īris'}[c];TU={1:'ātur',2:'ētur',3:'itur',5:'itur',4:'ītur'}[c]
        f=[a,s+R,s+TU,s+L+'mur',s+L+'minī',s+{1:'antur',2:'entur',3:'untur',5:'iuntur',4:'iuntur'}[c],s+v[7],s+v[8],(perf.replace(' sum','')+' est') if perf else '–',s+v[9],s+v[5],perf.replace(' sum','') or '–']
    else:
        f=[a,s+L+'s',s+S+'t',s+L+'mus',s+L+'tis',s+v[6],s+v[2],s+v[3],(perf.replace(' sum',' est') if perf.endswith(' sum') else perf[:-1]+'it' if perf.endswith('ī') else perf) if perf else '–',s+v[4],s+v[5],(pp[:-2]+'us') if pp and not pp.endswith('ūrum') else perf.replace(' sum','') if perf.endswith(' sum') else '–']
        if b in('do','circumdo'):
            f[1]=s+'ās';f[3]=s+'amus';f[4]=s+'atis';f[6]=s+'abat';f[7]=s+'abit'
    if imp:
        f=['–','–',f[2],'–','–','–',f[6],f[7],f[8],f[9],'–','–']
    return f
def irr(r,a,inf,perf,pp):
    b=bare(a);P=(perf[:-1]+'it') if perf else '–';Q=(pp[:-2]+'us') if pp and not pp.endswith('ūrum') else '–'
    if a.endswith('eō') and inf.endswith('īre'):
        t=a[:-2];return [a,t+'īs',t+'it',t+'īmus',t+'ītis',t+'eunt',t+'ībat',t+'ībit',P,t+'eat',t+'iēns' if t else 'iēns','–' if b not in('praetereo','ineo','transeo','circumeo') else Q]
    if inf.endswith('ferre'):
        t=a[:-4];return [t+x for x in('ferō','fers','fert','ferimus','fertis','ferunt','ferēbat','feret')]+[P,t+'ferat',t+'ferēns',Q]
    if b=='fio': return ['fīō','fīs','fit','fīmus','fītis','fīunt','fīēbat','fīet','factus est','fīat','–','factus']
    if b=='possum': return ['possum','potes','potest','possumus','potestis','possunt','poterat','poterit','potuit','possit','potēns','–']
    if b=='volo': return ['volō','vīs','vult','volumus','vultis','volunt','volēbat','volet','voluit','velit','volēns','–']
    if b=='nolo': return ['nōlō','nōn vīs','nōn vult','nōlumus','nōn vultis','nōlunt','nōlēbat','nōlet','nōluit','nōlit','nōlēns','–']
    if b=='malo': return ['mālō','māvīs','māvult','mālumus','māvultis','mālunt','mālēbat','mālet','māluit','mālit','–','–']
    if a.endswith('sum') and b!='sum':
        t=a[:-3]
        if b=='prosum': return ['prōsum','prōdes','prōdest','prōsumus','prōdestis','prōsunt','prōderat','prōderit','prōfuit','prōsit','–','–']
        e=inf[:-4]
        return [(e if x[0]=='e' else t)+x for x in('sum','es','est','sumus','estis','sunt','erat','erit')]+[P,t+'sit',{'absum':'absēns','praesum':'praesēns'}.get(b,'–'),'–']
    return r[4]
def main():
    show='-n' in sys.argv; ch={}; W={}
    for s in range(1,6):
        L=json.load(open(f'data/w{s}.json'))
        for r in L:
            if r[0] in H:
                h=H[r[0]]; r[1]=h[0]
                if len(h)>1 and h[1]: r[2]=h[1]
                if len(h)>2: r[3]=h[2]
            old=r[4]
            if r[2].startswith('noun'): r[4]=noun(r)
            elif r[2]=='verb': r[4]=verb(r)
            else: r[4]=0
            if r[4]: r[4]=[nfc(x) for x in r[4]]
            if old!=r[4]: ch[r[0]]=(r[1],old,r[4])
            if r[0]==1237: r[2]='noun, masculine'
            W[r[0]]=r
        if not show: json.dump(L,open(f'data/w{s}.json','w'),ensure_ascii=False,separators=(',',':'))
    if show:
        for i,(h,o,n) in ch.items():
            print(i,h,'|',' '.join(n) if n else n,'|', ' '.join(f'{x}' for x,y in zip(o or [],n or []) if x!=y))
        return
    dante={'Mon','DVE','Epi','Egl','Que'}
    where={}
    seen={k:[0,0] for k in ALT}
    WD=re.compile(r"[^\W\d_]+")
    def relink(fn,d):
        # words that the analysis joined to the wrong headword
        bk=fn[7:-5]; L={}; A={tuple(a):k for k,a in enumerate(d['a'])}
        def to(entry,tag,gold):
            k=next((i for i,x in enumerate(d['l']) if x[2]==entry[2] and (entry[2]>=0 or x[0]==entry[0])),None)
            if k is None: d['l'].append(entry); k=len(d['l'])-1
            a=(k,tag,gold)
            if a not in A: A[a]=len(d['a']); d['a'].append(list(a))
            return A[a]
        for _,vs in d['ch']:
            for v in vs:
                ws=WD.findall(v[1])
                if len(ws)!=len(v[-1]): continue
                for i,w in enumerate(ws):
                    c=v[-1][i]
                    if c<0: continue
                    li,t,g=d['a'][c]; x=d['l'][li][2]; b=bare(w)
                    if x in seen:
                        q=re.split(r'[^a-z]',bare(ALT[x]).replace('j','i').replace('v','u'))[0]
                        if b.replace('j','i').replace('v','u').startswith(q[:max(3,len(q)-3)]): seen[x][bk in dante]+=1
                    if x==416 and b.startswith('hosti') and bk not in dante: v[-1][i]=to([W[625][1],W[625][3],625],'n-s---fn' if b=='hostia' else 'n-p---fb',g)
                    elif x==2074 and b.startswith('moer'): v[-1][i]=to(['maereō, maerēre','grieve, mourn',-1],t,g)
                    elif x==1284 and b.startswith('present'[:6]): v[-1][i]=to([W[675][1],W[675][3],675],'a-'+t[2]+'---'+t[-2:],g)
                    elif x==546 and b.startswith('hem'): v[-1][i]=to(['Hemor' if b=='hemor' else 'Heman','name',-1],'n',0)
    def fix(l): 
        for x in l:
            if x[2]>=0: x[0],x[1]=W[x[2]][1],W[x[2]][3]
    for fn in glob.glob('data/b/*.json'):
        d=json.load(open(fn)); relink(fn,d); fix(d['l']); json.dump(d,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
    for k,(b,dn) in seen.items():
        if not b+dn: print('spelling not found',k,ALT[k])
        w='The Bible here also writes' if k in (543,1013,1429) else 'Also written' if b and dn else 'The Bible here writes' if b else 'Dante also writes'
        where[k]=f'{w} *{ALT[k]}*.'
    for s in range(1,6):
        L=json.load(open(f'data/w{s}.json'))
        for r in L:
            n=' '.join(x for x in (where.get(r[0]),N.get(r[0])) if x); del r[8:]
            if n: r.append(n)
        json.dump(L,open(f'data/w{s}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(where)
    d=json.load(open('data/passages.json'))
    for t in d.values():
        if 'l' in t: fix(t['l'])
    for (k,n,i),v in GR.items():
        t=d[k]; row=next(x for x in t['L'] if x[0]==n); c=row[3][i-1]; tag,h=v if isinstance(v,tuple) else (v,None); li,_,g=t['a'][c]
        if h:
            w=next((r for r in W.values() if r[1]==h),None); e=[w[1],w[3],w[0]] if w else next(x for x in t['l'] if x[0]==h)
            if e not in t['l']: t['l'].append(e)
            li=t['l'].index(e)
        a=[li,tag,1]
        if a not in t['a']: t['a'].append(a)
        row[3][i-1]=t['a'].index(a)
    json.dump(d,open('data/passages.json','w'),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__': main()
