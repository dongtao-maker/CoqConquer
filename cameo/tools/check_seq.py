import re,glob,sys; sys.path.insert(0,'/home/claude/tools')
from miniyaml import parse
from PIL import Image
ours={}
for n in ('units','vehicles','buildings'):
    for k,v,ch in parse('/home/claude/coqsrc/sequences/%s.yaml'%n): ours[k]=ch
errs=0
for g,ch in ours.items():
    dflt={c2[0]:c2[1] for c in ch if c[0]=='Defaults' for c2 in c[2]}
    for c in ch:
        if c[0] in ('Defaults','icon'): continue
        p={**dflt, **{c2[0]:c2[1] for c2 in c[2]}}
        fn=p.get('Filename','')
        if not fn.startswith('coqconquer|'): continue
        im=Image.open('/home/claude/art/'+fn.split('|')[1]); amount=int(im.info['FrameAmount'])
        st=int(p.get('Start',0)); ln=p.get('Length','1'); ln=amount-st if ln=='*' else int(ln); fc=abs(int(p.get('Facings',1)))
        if st+ln*fc>amount: print('OUT OF RANGE',g,c[0],st,ln,fc,amount); errs+=1
print('groups',len(ours),'errors',errs)
