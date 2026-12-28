import sys;sys.path.insert(0,'/tmp/b')
from lib import *
from s2 import *
V=pickle.load(open('/tmp/b/vul.pkl','rb'))
D=' '.join(norm(l[9:]) for f in glob.glob(S+'udante/*.conllu') for l in open(f) if l.startswith('# text ='))
cl=lambda s:re.sub(r'[^a-z]+',' ',norm(s)).strip()
D=cl(D)
for i in range(1,6):
    for l in open(f'c/g{i}.txt'):
        if l.startswith('> '):
            la,en=l[2:].strip().split(' = ',1);r=en[en.rindex('(')+1:-1];m=re.match(r'(\S+) (\d+):(\d+)',r)
            if m and m[1] in V:
                b,c,v=m[1],int(m[2]),int(m[3]);t=' '.join(V[b][c].get(v+k,('',))[0] for k in(0,1))
                if cl(la) not in cl(t):print(r,'|',la,'|',t[:200])
            elif cl(la) not in D:print('??',r,'|',la)
        if l.startswith('? '):
            o=l.split('::')[0].split(' | ')[1:]
            n=sum(x.startswith('*') and not x.strip().endswith('*') or x.strip().startswith('*') and x.count('*')%2 for x in o)
            if n!=1 or len(o)!=3:print('OPT',l.strip())
