import sys;sys.path.insert(0,'/tmp/b')
from lib import *
top,dr,FF,DD,names,F,D=pickle.load(open('rank.pkl','rb'))
G={};AL={}
for f in 'gl1.txt','gl2.txt','gl3.txt':
    for l in open(f):
        l=l.rstrip('\n')
        if '=' in l and ('>' not in l.split('=')[0]):
            k,_,g=l.partition('=');
            if k in G:print('dup',k)
            G[k]=g
        elif '>' in l:a,b=l.split('>');AL[a]=b
miss=[f'{l}.{p}' for l,p in top+dr[:470] if l not in G and l not in AL and f'{l}.{p}' not in G]
print(len(G),len(miss),miss)
al=set(k[0] for k in FF)|set(k[0] for k in DD)
print('not in ranks',[k for k in G if k.split('.')[0] not in al])
# coverage by running words
E=set(k.split('.')[0] for k in G)|set(AL)
nm=set(k[0] for k in names)
print('vulg cov',sum(n for (l,p),n in F.items() if l in E)/sum(n for (l,p),n in F.items() if l not in nm and l!='?'))
print('dante',sum(n for (l,p),n in D.items() if l in E)/sum(D.values()))
