from mhlib import *
def make():
    V,Q,M,N=load()
    T=[('caucasian-male-young',1.0),('universal-male-young-averagemuscle-averageweight',1),
     ('head-triangular',0),('head-invertedtriangular',.35),('head-oval',.25),('head-fat-decr',.45),('head-age-decr',.1),
     ('chin-width-decr',.5),('chin-height-incr',.15),('chin-bones-incr',.25),('chin-jaw-drop-incr',.0),('chin-prominent-incr',.2),
     ('nose-scale-horiz-decr',.05),('nose-scale-depth-incr',.08),('nose-scale-vert-incr',.12),('nose-hump-decr',.2),('nose-point-width-decr',.1),('nose-point-up',.15),('nose-greek-incr',.35),('nose-nostrils-width-decr',.2),('nose-volume-incr',.12),
     ('mouth-scale-vert-decr',.35),('mouth-lowerlip-volume-decr',.3),('mouth-upperlip-volume-decr',.3),('mouth-scale-horiz-incr',.1),
     ('eyebrows-trans-down',.45),('eyebrows-trans-forward',.15),('forehead-temple-incr',.1),('neck-scale-horiz-decr',.1)]
    for s in 'lr':
        T+=[(s+'-eye-scale-incr',.8),(s+'-eye-height2-incr',.14),(s+'-eye-height1-incr',.15),(s+'-eye-height3-incr',.25),(s+'-eye-epicanthus-out',.6),(s+'-eye-corner2-up',.15),(s+'-cheek-bones-incr',.5),(s+'-cheek-volume-decr',.5),(s+'-cheek-inner-decr',.3),(s+'-eye-bag-decr',.4)]
    for n,w in T: 
        if w: tgt(V,'/'+n,w)
    return V,Q,M,N
def norm():
    V,Q,M,N=make()
    P=np.c_[V[:,0],-V[:,2],V[:,1]]
    E=P[sorted({a for i in range(len(Q)) if N[M[i]]=='helper-l-eye' for a in Q[i]})]; c=(E.min(0)+E.max(0))/2
    I=2*abs(c[0]); P=(P-[0,c[1],c[2]])/I
    return P,Q,M,N
