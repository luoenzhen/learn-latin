import re,unicodedata
MAC=dict(zip('āēīōūȳ','aeiouy'))
def plainl(s):return ''.join(MAC.get(c,c) for c in s)
def syll(w):
    """w: lower, with macrons, j/v spelled. returns list of (onset,nucleus,coda,long)"""
    s=w;u=[];i=0
    # tokenise into vowels / consonants
    V='aeiouyāēīōūȳëïöüáéíóú'
    toks=[]
    while i<len(s):
        two=s[i:i+2];
        if two in('ae','oe') and s[i+1]!='ë':toks.append(('V',two,True));i+=2;continue
        if two in('au','eu') and not(two=='eu' and (s[i+2:]in('s','m','') or i+2<len(s) and s[i+2] in 'smnr' and not s.startswith('eu'))):toks.append(('V',two,True));i+=2;continue
        if s[i:i+2]=='qu':toks.append(('C','qu'));i+=2;continue
        if s[i:i+3] in('ngu',) and i+3<len(s) and s[i+3] in V:toks.append(('C','n'));toks.append(('C','gu'));i+=3;continue
        if s[i:i+2]=='su' and re.match('su[aāeē](d|v|s|t)',s[i:]) and i==0:toks.append(('C','su'));i+=2;continue
        if s[i] in V:
            toks.append(('V',s[i],s[i] in MAC));i+=1;continue
        if two in('ch','ph','th','rh','gn'):toks.append(('C',two));i+=2;continue
        toks.append(('C',s[i]));i+=1
    return toks
def stress(toks,encl=False):
    vs=[k for k,t in enumerate(toks) if t[0]=='V'];n=len(vs)
    if n==0:return None
    if n==1:return vs[0]
    if n==2 or encl:return vs[-2]
    p=vs[-2];cons=[t[1] for t in toks[p+1:vs[-1]]]
    heavy=toks[p][2] or len(cons)>=3 or (len(cons)==2 and not(cons[0] in('b','c','d','g','p','t','ph','ch','th','f') and cons[1] in'rl')) or cons in(['x'],['z'],['j'],['gn'])
    return p if heavy else vs[-3]
FR='eiyēīȳé'
def phon(w,encl=False,k_h=True):
    w=w.lower().replace('æ','ae').replace('œ','oe');w=unicodedata.normalize('NFC',w)
    pl=plainl(w)
    if pl in('mihi','michi'):return ['m','ˈ','i','k','i']
    if pl in('nihil','nichil'):return ['n','ˈ','i','k','i','l']
    t=syll(w);st=stress(t,encl);out=[]
    VV={'a':'a','e':'e','i':'i','o':'o','u':'u','y':'i','ë':'e','ï':'i','ö':'o','ü':'u','á':'a','é':'e','í':'i','ó':'o','ú':'u'}
    def nv(k):
        return plainl(t[k+1][1])[0] if k+1<len(t) and t[k+1][0]=='V' else ''
    k=0
    while k<len(t):
        x=t[k]
        if x[0]=='V':
            v=plainl(x[1]);s=k==st
            if s:out.append('ˈ')
            if v in('ae','oe'):out.append('ɛ' if s else 'e')
            elif v=='au':out+=['a','ʊ']
            elif v=='eu':out+=['ɛ' if s else 'e','ʊ']
            else:
                p=VV.get(v,v)
                if s:p={'e':'ɛ','o':'ɔ'}.get(p,p)
                if p in'iu' and p=='i' and not s and k+1<len(t) and t[k+1][0]=='V' and k>0 and t[k-1][0]=='C' and False:p='j'
                out.append(p)
        else:
            c=x[1];n=nv(k);nx=t[k+1][1] if k+1<len(t) else '';pr=t[k-1][1] if k else ''
            fr=n in('e','i','y') or nx[:2] in('ae','oe') or n in 'ëéíï' and n!=''
            if nx[:2] in('ae','oe'):fr=True
            if c=='s' and nx=='c' and k+2<len(t) and t[k+2][0]=='V' and (plainl(t[k+2][1])[0] in 'eiy' or t[k+2][1] in('ae','oe')):
                out+=['ʃ','ʃ'] if k and t[k-1][0]=='V' else ['ʃ'];k+=2;continue
            if c=='x' and nx=='c' and k+2<len(t) and t[k+2][0]=='V' and (plainl(t[k+2][1])[0] in 'eiy' or t[k+2][1] in('ae','oe')):
                out+=['k','ʃ'];k+=2;continue
            if c=='c':
                if fr:out+=['t','ʃ']
                elif nx=='c' and k+2<len(t) and t[k+2][0]=='V' and (plainl(t[k+2][1])[0] in 'eiy' or t[k+2][1] in('ae','oe')):out+=['t']
                else:out.append('k')
            elif c=='g':
                if fr:out+=['d','ʒ']
                elif nx=='g' and k+2<len(t) and plainl(t[k+2][1])[0] in 'eiy':out+=['d']
                else:out.append('ɡ')
            elif c=='gn':out+=['ɲ','ɲ'] if k else ['ɲ']
            elif c=='t' and plainl(nx)=='i' and k+2<len(t) and t[k+2][0]=='V' and pr not in('s','t','x') and k+1!=st:out+=['t','s']
            elif c=='qu':out+=['k','w']
            elif c in('gu',):out+=['ɡ','w']
            elif c=='su':out+=['s','w']
            elif c in('ch','k'):out.append('k')
            elif c=='ph':out.append('f')
            elif c=='th':out.append('t')
            elif c=='rh':out.append('r')
            elif c=='h':pass
            elif c=='x':out+=(['ɡ','z'] if k==1 and n and plainl(t[0][1])=='e' else ['k','s'])
            elif c=='z':out+=['d','z']
            elif c=='j':out.append('j')
            elif c=='r':out.append('r' if pr=='r' or nx=='r' or k==0 else 'ɾ')
            elif c in 'bdflmnpstvw':out.append(c)
            else:out.append(c if c in 'ptkbdg' else 's' if c=='ç' else '')
        k+=1
    return [p for p in out if p]
if __name__=='__main__':
    for w in 'caelum lūcem prīncipiō benedīcimus agnus scientia excelsīs grātia ecclēsia jūdicium quī sanguis nātiō jūstitia hominibus fēcit tenebrās dīxitque Deus Joannēs terrae suscipe resurrēxit ējus'.split():print(w,''.join(phon(w,w.endswith('que') and w!='que')))
