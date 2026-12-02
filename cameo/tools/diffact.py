import sys; sys.path.insert(0,'/home/claude/tools')
from cameolint import *
rules,_=load_merged(manifest_lists([])['Rules']); c={}; e=[]
pairs=[p.split(':') for p in sys.argv[1:]]
for a,b in pairs:
    ra=resolve_actor(a,rules,c,e); rb=resolve_actor(b,rules,c,e)
    ka=set(ra.children); kb=set(rb.children)
    print('=== %s vs %s' % (a,b))
    print('  missing in ours:', ', '.join(sorted(kb-ka)))
    print('  only ours      :', ', '.join(sorted(ka-kb)))
