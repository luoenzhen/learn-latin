"""Remake the recordings whose pronunciation changed after a correction, and put them back in their packs.
Needs /tmp/b/items.pkl from s8.py. Run from the repository root: python3 build/clips.py, then tts.py with the ids it prints
(it writes /tmp/b/mp3/<id>.mp3), then python3 build/clips.py pack."""
import sys,json,re,pickle,os
sys.path.insert(0,'build')
from g2p import phon
P='/tmp/b/items.pkl';I=pickle.load(open(P,'rb'))
# word as it was sounded -> as it should sound, in passages and lessons (stress put right)
W={'isɾˈael':'ˈisɾael','jeɾusˈalem':'jeɾˈusalem','iˈɛsu':'jˈɛsu','kwˈinimo':'kwinˈimo','assuˈɛfiunt':'assuefˈiunt','tʃˈitɾino':'tʃitɾˈino',
'vˈillanus':'villˈanus','mistˈitʃi':'mˈistitʃi','pɾolˈaboɾent':'pɾolabˈɔɾent','diɾˈɛktivo':'diɾektˈivo','semˈivivo':'semivˈivo',
'deˈalbaboɾ':'dealbˈaboɾ','mˈundaboɾ':'mundˈaboɾ','tʃelˈitus':'tʃˈɛlitus'}
ONE={2343:{'maɾˈia':'mˈaɾia'},2490:{'attʃˈidit':'ˈattʃidit'}}
def head(h,lab):
    p=re.sub(r'\([^)]*\)','',h).replace(';',',').split(',');p=[x.strip() for x in p if x.strip()]
    n=2 if lab.startswith(('noun','verb')) else 3
    if lab.startswith('noun') and len(p)>1 and ' ' in p[1]:p=p[:1]
    ph=[]
    for x in p[:n]:
        for y in x.replace('/',' ').split():
            if ph and ph[-1]!=' ':ph.append(' ')
            ph+=phon(y)
        ph.append(',')
    ph[-1]='.';return ph
if sys.argv[1:]!=['pack']:
    ch=[]
    for s in range(1,6):
        for w in json.load(open(f'data/w{s}.json')):
            a=head(w[1],w[2])
            if a!=I[w[0]][1]:I[w[0]]=(I[w[0]][0],a,I[w[0]][2]);ch.append(w[0])
    g0=next(i for i,x in enumerate(I) if x[0]=='g0')
    ex=[e for g in json.load(open('data/grammar.json')) for e in g['e']]
    k=next(i for i,e in enumerate(ex) if e[0]=='Est qui quaerat, et judicet.')
    a=list('ˈɛst kwˈi kwˈɛɾat, ɛt jˈuditʃet.')
    if I[g0+k][1]!=a:I[g0+k]=(I[g0+k][0],a,I[g0+k][2]);ch.append(g0+k)
    for i,(p,ph,r) in enumerate(I):
        if p[0]=='w' or isinstance(ph,str):continue
        s=''.join(ph)
        t=re.sub(r'[^ .,:;?!]+',lambda m:{**W,**ONE.get(i,{})}.get(m[0],m[0]),s)
        if t!=s:I[i]=(p,list(t),r);ch.append(i)
    pickle.dump(I,open(P,'wb'));print(*ch)
else:
    A=json.load(open('data/audio.json'));at={}
    ids=set(map(int,open('/tmp/w/clips.txt').read().split()));packs={I[i][0] for i in ids}
    for p in packs:
        old=open(f'audio/{p}.mp3','rb').read();k=[i for i,x in enumerate(I) if x[0]==p];assert len(k)==len(A[p]) and sum(A[p])==len(old)
        out=[];o=0
        for i,n in zip(k,A[p]):
            out.append(open(f'/tmp/b/mp3/{i}.mp3','rb').read() if i in ids else old[o:o+n]);o+=n
        A[p]=[len(x) for x in out];open(f'audio/{p}.mp3','wb').write(b''.join(out))
    json.dump(A,open('data/audio.json','w'),separators=(',',':'));print(len(ids),'clips in',len(packs),'packs')
