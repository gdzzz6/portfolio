import json,glob,numpy as np
B=glob.glob('/tmp/claude-0/s/663887126243/scratchpad/hf/makehuman-data*/package/public/data/models/*full*.json')[0]
Z=np.load('/tmp/claude-0/s/663887126243/scratchpad/mh/x/makehuman/data/targets.npz')
def load():
    d=json.load(open(B)); V=np.array(d['vertices'],float).reshape(-1,3); F=d['faces']; i=0; Q=[];M=[]
    while i<len(F):
        t=F[i]; i+=1; n=4 if t&1 else 3; q=F[i:i+n]; i+=n
        m=0
        if t&2: m=F[i]; i+=1
        if t&4: i+=1
        if t&8: i+=n
        if t&16:i+=1
        if t&32:i+=n
        if t&64:i+=1
        if t&128:i+=n
        Q.append(q);M.append(m)
    return V,Q,M,[x['DbgName'] for x in d['materials']]
def tgt(V,name,w):
    ks=[k for k in Z.files if k.endswith(name+'.index')]
    assert len(ks)==1,(name,ks)
    k=ks[0]; V[Z[k]]+=w*Z[k[:-5]+'vector'].astype(float)*(1e-3 if Z[k[:-5]+'vector'].dtype.kind=='i' else 1)
