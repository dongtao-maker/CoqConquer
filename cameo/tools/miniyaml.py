import re,os
def parse(path):
    root=[];stack=[(-1,root)]
    for raw in open(path,encoding='utf-8-sig'):
        line=raw.rstrip('\n').rstrip('\r')
        if not line.strip() or line.lstrip().startswith('#'): continue
        ind=len(line)-len(line.lstrip('\t'))
        s=line.strip()
        if '#' in s and not s.startswith('#'): s=s.split(' #')[0].rstrip()
        k,_,v=s.partition(':')
        node=[k.strip(),v.strip(),[]]
        while stack[-1][0]>=ind: stack.pop()
        stack[-1][1].append(node); stack.append((ind,node[2]))
    return root
def load(files):
    d={}
    for f in files:
        for k,v,ch in parse(f):
            if k in d: d[k][2].extend(ch)
            else: d[k]=[k,v,list(ch)]
    return d
def resolve(d,name,seen=None):
    # returns dict trait->(value,children) after inheritance (shallow merge per trait, field merge)
    node=d[name]; res={}
    for k,v,ch in node[2]:
        if k.startswith('Inherits'):
            if v in d:
                for tk,tv in resolve(d,v).items(): res.setdefault(tk,None); res[tk]=merge(res.get(tk),tv)
    for k,v,ch in node[2]:
        if k.startswith('Inherits'): continue
        if k.startswith('-'): res.pop(k[1:],None); continue
        res[k]=merge(res.get(k),(v,{c[0]:c[1] for c in ch}))
    return res
def merge(a,b):
    if a is None: return b
    if b is None: return a
    f=dict(a[1]); 
    for k,v in b[1].items():
        if k.startswith('-'): f.pop(k[1:],None)
        else: f[k]=v
    return (b[0] or a[0],f)
