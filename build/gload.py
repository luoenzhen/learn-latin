G={};AL={}
for f in 'gl1.txt','gl2.txt','gl3.txt':
    for l in open('/tmp/b/'+f):
        l=l.rstrip('\n')
        if '=' in l and ('>' not in l.split('=')[0]):
            k,_,g=l.partition('=');G[k]=g
        elif '>' in l:a,b=l.split('>');AL[a]=b

AL.update({'a':'ab','e':'ex','celestis':'caelestis','seculum':'saeculum','epistola':'epistula','litterae':'littera','aliqui':'aliquis','quid':'quis','fines':'finis','diuitie':'diuitiae','deuote':'deuotus','exsurgo':'exurgo','spiritualis':'spiritualis'})
