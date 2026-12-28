import sys;sys.path.insert(0,'/tmp/b')
from lib import *
V=pickle.load(open('/tmp/b/vul.pkl','rb'))
O='Gn Ex Lv Nm Dt Jos Jdc Rt 1Rg 2Rg 3Rg 4Rg 1Par 2Par Esr Neh Tob Jdt Est Job Ps Pr Ecl Ct Sap Sir Is Jr Lam Bar Ez Dn Os Joel Am Abd Jon Mch Nah Hab Soph Agg Zach Mal 1Mcc 2Mcc Mt Mc Lc Jo Act Rom 1Cor 2Cor Gal Eph Phlp Col 1Thes 2Thes 1Tim 2Tim Tit Phlm Hbr Jac 1Ptr 2Ptr 1Jo 2Jo 3Jo Jud Apc'.split()
EN='Genesis Exodus Leviticus Numbers Deuteronomy Joshua Judges Ruth 1-Samuel 2-Samuel 1-Kings 2-Kings 1-Chronicles 2-Chronicles Ezra Nehemiah Tobit Judith Esther Job Psalms Proverbs Ecclesiastes SongOfSongs Wisdom Sirach Isaiah Jeremiah Lamentations Baruch Ezekiel Daniel Hosea Joel Amos Obadiah Jonah Micah Nahum Habakkuk Zephaniah Haggai Zechariah Malachi 1-Maccabees 2-Maccabees Matthew Mark Luke John Acts Romans 1-Corinthians 2-Corinthians Galatians Ephesians Philippians Colossians 1-Thessalonians 2-Thessalonians 1-Timothy 2-Timothy Titus Philemon Hebrews James 1-Peter 2-Peter 1-John 2-John 3-John Jude Revelation'.split()
fs={re.sub(r'^\w+-\d+_','',p.split('/')[-1][:-5]):p for p in glob.glob(S+'dr_douayrheimsbible/douayrheims-json/*.json')}
def al(a,b):
    # a latin list, b english list -> english text per latin verse
    n,m=len(a),len(b);r=sum(map(len,b))/max(1,sum(map(len,a)))
    cost=lambda x,y:abs(x*r-y)/((x*r+y)/2+20)
    D={(0,0):(0,None)}
    for i in range(n+1):
        for j in range(m+1):
            if (i,j)==(0,0):continue
            best=(1e9,None)
            for di,dj,p in((1,1,0),(1,2,.35),(2,1,.35),(1,0,1.2),(0,1,1.2)):
                q=D.get((i-di,j-dj))
                if not q:continue
                x=sum(len(v) for v in a[i-di:i]);y=sum(len(v) for v in b[j-dj:j])
                c=q[0]+cost(x,y)+p
                if c<best[0]:best=(c,(di,dj))
            D[i,j]=best
    out=['']*n;i,j=n,m
    while i or j:
        di,dj=D[i,j][1];t=' '.join(b[j-dj:j])
        if di==2:out[i-2]=t;out[i-1]='^'
        elif di==1:out[i-1]=t
        elif di==0:out[max(0,i-1)]=(out[max(0,i-1)]+' '+t).strip()
        i-=di;j-=dj
    return out
E_={};bad=[]
if __name__!='__main__' or 1:
    miss=[e for e in EN if e not in fs]
    if miss and 0:print('missing',miss,sorted(fs))
    for a,e in zip(O,EN):
        if e not in fs:continue
        d=json.load(open(fs[e]))
        for c in V[a]:
            dc=d.get(str(c),{});lv=sorted(V[a][c]);ev=sorted(map(int,dc))
            if lv==ev:
                for v in lv:E_[a,c,v]=dc[str(v)].strip()
            else:
                bad.append((a,c,len(lv),len(ev)))
                if ev:
                    for v,t in zip(lv,al([V[a][c][v][0] for v in lv],[dc[str(v)].strip() for v in ev])):E_[a,c,v]=t
if __name__=='__main__':
    print(len(E_),sum(len(x) for B in V.values() for x in B.values()),bad)
    for k in [('Ps',15,1),('Ps',22,1),('Ps',129,1),('Ps',129,2),('Jo',6,69),('Gn',50,25),('Ps',50,3),('Mt',5,3)]:print(k,V[k[0]][k[1]][k[2]][0][:80],'=',E_[k][:80])
