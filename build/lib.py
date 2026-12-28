import re,glob,json,unicodedata,collections,math,pickle
S='/tmp/src/'
def norm(s):
    s=s.lower().replace('æ','ae').replace('œ','oe').replace('ǽ','ae')
    s=''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
    return s.replace('j','i').replace('v','u')
CASE=dict(Nom='n',Gen='g',Dat='d',Acc='a',Abl='b',Voc='v',Loc='l')
UP=dict(NOUN='n',PROPN='n',ADJ='a',DET='p',PRON='p',VERB='v',AUX='v',ADV='d',ADP='r',CCONJ='c',SCONJ='c',NUM='m',INTJ='e',PART='d',X='-',PUNCT='u')
def ud2tag(up,f,misc=''):
    p=UP.get(up,'-');t=['-']*9;t[0]=p
    if p in'rcedu':return p+'--------'
    if f.get('Number'):t[2]=f['Number'][0].lower()
    if p=='v':
        vf=f.get('VerbForm','Fin');asp=f.get('Aspect','');ten=f.get('Tense','')
        trad=dict(x.split('=') for x in misc.split('|') if '=' in x)
        tt=trad.get('TraditionalTense');
        if tt: t[3]={'Praesens':'p','Imperfectum':'i','Futurum':'f','Perfectum':'r','Plusquamperfectum':'l','Futurum exactum':'t','Futurum Exactum':'t','FuturumExactum':'t'}.get(tt,'-')
        else:
            t[3]={('Pres','Imp'):'p',('Pres','Perf'):'r',('Past','Imp'):'i',('Past','Perf'):'r',('Fut','Imp'):'f',('Fut','Perf'):'t',('Pqp','Perf'):'l',('Pres',''):'p',('Past',''):'r',('Fut',''):'f',('Pqp',''):'l',('Pqp','Imp'):'l'}.get((ten,asp),{'Imp':'p','Perf':'r','Prosp':'f'}.get(asp,'-'))
        m=f.get('Mood')
        if vf=='Fin': t[1]=f.get('Person','-');t[4]={'Ind':'i','Sub':'s','Imp':'m'}.get(m,'-')
        elif vf=='Inf':t[4]='n';t[2]='-'
        else:
            t[4]={'Part':'p','Ger':'d','Gdv':'g','Sup':'u','Conv':'u'}.get(vf,'p')
            if vf=='Part' and asp=='Prosp' and f.get('Voice')=='Pass':t[4]='g'
        t[5]={'Act':'a','Pass':'p'}.get(f.get('Voice'),'a')
        if t[4]=='p' and t[3]=='p': t[5]='a'
    if p!='v' or t[4] in 'pdgu':
        t[6]={'Masc':'m','Fem':'f','Neut':'n'}.get(f.get('Gender','').split(',')[0],'-')
        t[7]=CASE.get(f.get('Case'),'-')
    if f.get('Degree') in('Cmp','Abs','Sup'):t[8]='c' if f['Degree']=='Cmp' else 's'
    if p=='p' and f.get('Person') : t[1]=f['Person']
    return ''.join(t)
def sents(fn):
    meta={};toks=[]
    for l in open(fn,encoding='utf8'):
        l=l.rstrip('\n')
        if not l:
            if toks: yield meta,toks
            meta={};toks=[]
        elif l[0]=='#':
            k,_,v=l[2:].partition(' = ');meta[k]=v
        else:
            c=l.split('\t');toks.append(c)
def feats(s): return {} if s=='_' else dict(x.split('=') for x in s.split('|'))
