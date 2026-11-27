import sys; sys.path.insert(0,'/home/claude/tools')
from cameolint import *
P='/home/claude/ext/Cameo-mod/mods/cameo/ContentPacks/CoqConquer'
lists=manifest_lists([])
rules,_=load_merged(lists['Rules'])
cache={}; errs=[]
for a in sys.argv[1:]:
    r=resolve_actor(a,rules,cache,errs)
    print('====',a)
    print('\n'.join(dump(r,1)) if r else 'NONE')
