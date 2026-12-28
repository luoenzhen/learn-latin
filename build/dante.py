import sys;sys.path.insert(0,'/tmp/b')
from lib import *
W=dict(Mon='Mon',DVE='DVE',Epi='Epi',Que='Que',Egl='Egl')
S_=[]
for fn in sorted(glob.glob(S+'udante/*.conllu')):
    for m,ts in sents(fn):S_.append((m['sent_id'],m['citation_hierarchy'],m['text'],ts))
if __name__=='__main__':
    want=sys.argv[1:]
    for i,c,t,ts in S_:
        w=i.split('-')[0]
        for x in want:
            ww,h,a,b=x.split(':');cc=c.rsplit(',Paragraphus_',1);p=int(re.match(r'\d+',cc[1])[0]) if len(cc)>1 else -1
            if ww==w and cc[0].endswith(h) and int(a)<=p<=int(b):print(i,'|',p,'|',t)
