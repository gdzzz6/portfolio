import bpy,math,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
from head import norm
T='/tmp/claude-0/s/663887126243/scratchpad/tex/'
rng=np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
import warnings; warnings.filterwarnings('ignore')
def mat(n,tex=None,nm=None,col=(1,1,1),rough=.8,metal=0,ns=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+tex+'.png'); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if nm:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+nm+'.png'); t.image.colorspace_settings.name='Non-Color'
        k=nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value=ns; nt.links.new(t.outputs[0],k.inputs[1]); nt.links.new(k.outputs[0],b.inputs['Normal'])
    return m
def obj(name,P,F,m,uv=None,luv=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(P).tolist(),[],[list(map(int,f)) for f in F]); me.update()
    if uv is not None or luv is not None:
        l=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
        d=np.asarray(luv) if luv is not None else np.asarray(uv)[vi]; l.data.foreach_set('uv',d.astype('f').ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.materials.append(m)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def sub(o,l=2): s=o.modifiers.new('s','SUBSURF'); s.levels=l; apply(o)
# ================= HEAD
P,Q,M,N=norm()
import head_old
_o=head_old.norm()[0]; _b=sorted({a for i in range(len(Q)) if N[M[i]]=='body' for a in Q[i]})
_b=np.array([a for a in _b if abs(_o[a,0])<.004 and _o[a,1]<.1 and _o[a,2]>-2.1 and _o[a,2]<.2])
def anchor(z):   # the same mesh points mark nose base, lips and chin after the morphs change
    k=_b[np.argsort(abs(_o[_b,2]-z))[:2]]; return z+(P[k,2]-_o[k,2]).mean()
AN=[-9,-4,-2.7]+[anchor(z) for z in(-2.02,-1.6,-1.25,-.78,-.3)]+[0,3]; print('anchors',np.round(AN,2))
zw=PC(AN,[-9,-4,-2.6,-1.66,-1.34,-1.035,-.755,-.29,0,3])
isH=P[:,2]>-3.2; P[isH,2]=zw(P[isH,2]); k_=((-.62-P[:,2])/.8).clip(0,1)*((1.0-P[:,1])/.7).clip(0,1); P[:,0]*=1-(.165+.05*((-1.05-P[:,2])/.5).clip(0,1))*k_*k_*(3-2*k_)
nk=((-1.25-P[:,2])/.45).clip(0,1)*((P[:,1]-.0)/.5).clip(0,1)*((P[:,2]+3.0)/.5).clip(0,1); P[:,0]*=1-.15*nk
def part(sel,cond=None):
    q=[Q[i] for i in range(len(Q)) if N[M[i]] in sel and (cond is None or cond(P[Q[i]]))]
    u=sorted({a for f in q for a in f}); m={a:i for i,a in enumerate(u)}; return P[u].copy(),[[m[a] for a in f] for f in q]
hp,hf=part(['body'],lambda p:p[:,2].min()>-3.05 and abs(p[:,0]).max()<1.7 and not (p[:,2].mean()<-1.95 and p[:,1].mean()>1.45) and not (p[:,2].mean()>-.9 and p[:,1].mean()>1.9) and p[:,2].mean()<1.22)
skin=mat('skin','face',rough=.75)
fuv=lambda p:np.c_[((p[:,0]+1.6)/3.2).clip(.002,.998),((p[:,2]+2.9)/4.4).clip(.002,.998)]
head=obj('head',hp,hf,skin,uv=fuv(hp)); sub(head,2)
me=head.data; hv=np.array([v.co for v in me.vertices]); uv=fuv(hv); nn=np.array([v.normal for v in me.vertices])
bk=(nn[:,1]>.15)|(hv[:,1]>1.1); uv[bk]=[.5,.985]
# mouth interior / nostrils stay inked by the texture; back-facing parts go to blank paper
vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
L=uv[vi]; st=0
for p in me.polygons:
    k=[vi[i] for i in p.loop_indices]
    if bk[k].any(): 
        for i in p.loop_indices:L[i]=[.5,.985]
me.uv_layers[0].data.foreach_set('uv',L.astype('f').ravel())
# Adam's apple: moderate bump, softer above, firmer edge below
fm=(hv[:,1]<1.25)&(hv[:,2]<-1.6)&(nn[:,1]<.1); dz_=hv[:,2]+2.03
hv[:,1]-=.125*fm*np.exp(-(hv[:,0]/.135)**2)*np.exp(-(dz_/np.where(dz_>0,.19,.10))**2)
me.vertices.foreach_set('co',hv.astype('f').ravel()); me.update()
hb=BVHTree.FromPolygons([Vector(v) for v in hv],[list(p.vertices) for p in me.polygons])
# front depth map: gives the jaw line to tex.py so ink sits exactly on the jaw edge
gx_=np.linspace(-.84,.84,85); jz=[]
for x_ in gx_:
    zs_=np.arange(-1.08 if abs(x_)>.5 else -1.32,-1.9,-.008); d_=np.array([(lambda h_: h_[0].y if h_[0] else np.nan)(hb.ray_cast(Vector((x_,-3,z_)),Vector((0,1,0)))) for z_ in zs_])
    st_=np.nan_to_num(np.diff(d_)); jz.append(zs_[int(np.argmax(st_))] if st_.max()>.03 else np.nan)
jz=np.array(jz); jz=np.nanmean([jz,jz[::-1]],0); ok_=~np.isnan(jz)
for _ in range(4):   # smooth even curve, outliers dropped
    c_=np.polyfit(gx_[ok_]**2,jz[ok_],3); r_=abs(np.polyval(c_,gx_**2)-jz); ok_=np.nan_to_num(r_,nan=9)<.06
print('jaw raw',np.round(jz[::7],2)); jz=np.polyval(c_,gx_**2); print('jaw',np.round(jz[::7],2),ok_.sum())
np.save(T+'../jaw.npy',np.c_[gx_,jz])
eye=mat('eye','eye',rough=.15)
for s in('l','r'):
    e,f=part([f'helper-{s}-eye']); c=(e.min(0)+e.max(0))/2; h=(e.max(0)-e.min(0)).max()/2
    e=c+(e-c)*.985
    sub(obj('eye_'+s,e,f,eye,uv=np.c_[(e[:,0]-c[0])/h*.66+.5,(e[:,2]-c[2]-.0)/h*.66+.5]),1)
ink=mat('ink',col=(.004,.004,.005),rough=.7)
for s in('l','r'):
    for k in('2',):
        e,f=part([f'helper-{s}-eyelashes-{k}']); ax_=abs(e[:,0]); e[:,0]=np.sign(e[:,0])*np.where(ax_>.74,.74+(ax_-.74)*.75,ax_); o=obj(f'lash_{s}{k}',e,f,ink); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.012; apply(o)
# ================= COAT SDF
def cap(p,a,b,ra,rb):
    a=np.array(a);b=np.array(b); d=b-a; h=(((p-a)@d)/(d@d)).clip(0,1); return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=(.5+.5*(b-a)/k).clip(0,1); return b+(a-b)*h-k*h*(1-h)
def coat(p):
    q=p.copy(); q[...,0]=abs(q[...,0]); x,y,z=q[...,0],q[...,1],q[...,2]
    e=((x/2.4)**2.6+(abs(y-1.72)/1.32)**2.6+(np.maximum(0,z+3.7)/1.25)**2.6+1e-9)**(1/2.6)
    d=(e-1)*1.25
    d=smin(d,cap(q,(.55,1.72,-2.72),(2.5,1.8,-3.22),.62,.72),.45)
    d=smin(d,cap(q,(2.62,1.82,-3.4),(3.0,1.62,-7),.76,.66),.28)
    d=smin(d,cap(q,(0,1.75,-2.62),(0,1.62,-3.3),.72,1.22),.35)
    # folds: armpit, sleeve
    w=np.exp(-((x-2.0)/.5)**2)*(1/(1+np.exp(-(-3.7-z)*4)))
    d=d-.035*w*np.sin((x*1.6+z*.55)*5.2)-.02*np.exp(-((x-3.0)/.7)**2)*np.sin(z*4.2+y*2.2+x)/(1+np.exp((z+3.9)*8))
    # raised placket and centre opening
    f=1/(1+np.exp((y-1.3)*9)); band=1/(1+np.exp((x-1.2)*60)); gap=np.exp(-(x/.06)**4)*(z<-2.8)
    return d-.035*f*band+.07*f*gap
s=.045; gx=np.arange(-4.25,4.26,s); gy=np.arange(.1,3.4,s); gz=np.arange(-5.45,-1.4,s)
G=np.stack(np.meshgrid(gx,gy,gz,indexing='ij'),-1); D=coat(G); D[...,0]=.02
v,f,_,_=marching_cubes(D,0); v=v*s+[gx[0],gy[0],gz[0]]
# snap to surface
def grad(p,h=1e-3): return np.stack([(coat(p+h*np.eye(3)[i])-coat(p-h*np.eye(3)[i]))/(2*h) for i in range(3)],-1)
in_=v[:,2]>gz[0]+s*1.5
for _ in range(2):
    g=grad(v[in_]); v[in_]-=(coat(v[in_])/(g**2).sum(-1).clip(.2))[:,None]*g
c=v[f].mean(1); g=grad(c); fr=(g[:,1]<.12)
fl=f[:, ::1]; 
nrm=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); 
if (nrm*g).sum()<0: f=f[:,::-1]
U=lambda p,front:np.c_[((p[:,0]+4.2)/8.4).clip(.002,.998)*.5 if front else 1-((p[:,0]+4.2)/8.4).clip(.002,.998)*.5,((p[:,2]+5.6)/4.4).clip(.002,.998)]
LU=np.where(np.repeat(fr,3)[:,None],U(v[f.ravel()],1),U(v[f.ravel()],0))
co=obj('coat',v,f,mat('coat','coat','coat_n',rough=.85,ns=.8),luv=LU)
print('coat tris',len(f))
# ================= COLLARS
def coatr(ang,z,c0):   # radius from axis where the coat surface is met
    d=np.array([math.sin(ang),-math.cos(ang),0]); r=np.linspace(.2,2.6,400); p=np.array([0,c0,z])+r[:,None]*d; s_=coat(p); k=np.where(s_<0)[0]; return r[k[-1]] if len(k) else None
def neckpush(p,mg):
    q=Vector(p); axis=Vector((0,1.45,p[2])); d=(q-axis); r=d.length; d.normalize(); h=hb.ray_cast(axis+d*2.4,-d)
    if h[0] is not None and p[2]<-1.45 :
        rr=(h[0]-axis).length+mg
        if r<rr and rr<1.5: return np.array(axis+d*rr)
    return np.array(p)
def collar(name,m,phi0b,phi0t,zb,zt,rt,mg,push,thick,U,n=120,k=10,sink=.02,bow=0):
    Pp=[];uv=[]
    for i in range(n+1):
        s_=-1+2*i/n
        for j in range(k+1):
            t=j/k; ph0=phi0b+(phi0t-phi0b)*t; ph=math.pi+s_*(math.pi-ph0)   # pi = back
            q=abs(s_)
            z=zb(q)*(1-t)+zt(q)*t
            rb=coatr(ph,zb(q),1.45) or rt; rb=min(max(rb-sink,.75),1.55)
            r=rb*(1-t)+rt*t+bow*math.sin(math.pi*t)
            # slightly elliptical
            p=np.array([math.sin(ph)*r,1.45-math.cos(ph)*r*1.0,z]); p=neckpush(p,mg)
            Pp.append(p); uv.append(U(s_,t))
    F=[[i*(k+1)+j,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1,i*(k+1)+j+1] for i in range(n) for j in range(k)]
    P_=np.array(Pp).reshape(n+1,k+1,3)
    for _ in range(6): P_[1:-1]=(P_[:-2]+2*P_[1:-1]+P_[2:])/4
    o=obj(name,P_.reshape(-1,3),F,m,uv=np.array(uv)); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=thick; so.offset=1; so.use_even_offset=True
    b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=2; b.limit_method='ANGLE'; apply(o); return o
wa=.557
def UC(s_,t):   # 3 repeats of mirrored tile, last piece = framed end
    q=abs(s_); e=.56
    if q>e: u=wa+(q-e)/(1-e)*(1-wa)*.995
    else: u=(abs(((q/e)*1.0)))*wa*.5+wa*.5
    return (u,1-(1-t)*.985-.0)
def UCf(s_,t): u,v_=UC(s_,t); return (u,t*.98+.01)
collar('collar',mat('collar','collar','collar_n',rough=.85),.30,.44,PC([0,.5,.8,1],[-1.95,-2.2,-2.62,-2.84]),PC([0,.5,.8,1],[-1.22,-1.55,-2.0,-2.30]),1.06,.10,1,.05,UCf)
collar('shirt_collar',mat('shirt','shirt',rough=.9),.012,.085,PC([0,.5,.8,1],[-1.95,-2.2,-2.55,-2.85]),PC([0,.5,.8,.93,1],[-1.10,-1.47,-1.90,-2.14,-2.34]),.88,.035,1,.03,lambda s_,t:(abs(s_)*2,t),sink=.07)
# ================= CAP
cc=np.array([0,1.22]); rx,ry=1.47,1.80; zb,zm=1.10,1.88; n=160
def ring(r,z,uvf):
    a=np.linspace(-math.pi,math.pi,n+1); return np.c_[rx*r*np.sin(a),cc[1]-ry*r*np.cos(a),np.full(n+1,z)],np.array([uvf(t) for t in a])
def loft(name,rows,m):
    Pp=np.concatenate([r[0] for r in rows]); uv=np.concatenate([r[1] for r in rows]); w=n+1
    return obj(name,Pp,[[i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j] for i in range(len(rows)-1) for j in range(n)],m,uv=uv)
rows=[]
for t in np.linspace(0,1,10): rows.append(ring(1.0+.012*(1-t)+.012*math.sin(math.pi*t),zb+(zm-zb)*t,lambda a,t=t:(a/(2*math.radians(36))+.5,t)))
band=loft('cap_band',rows,mat('cap','band','band_n',rough=.85))
rows=[]
prof=[(1.0,zm),(.985,zm+.05),(.95,zm+.11)]+[(r,zm+.11+.40*(1-(r/.95)**2.1)) for r in np.linspace(.9,0.001,16)]
arc=np.r_[0,np.cumsum([math.hypot((prof[i+1][0]-prof[i][0])*1.5,prof[i+1][1]-prof[i][1]) for i in range(len(prof)-1)])]; arc=1-arc/arc[-1]
for (r,z),q in zip(prof,arc): rows.append(ring(r,z,lambda a,q=q:(.5+.497*q*math.sin(a),.5-.497*q*math.cos(a))))
dome=loft('cap_dome',rows,mat('cap_top','dome','dome_n',rough=.85))
rows=[ring(1.0,zb,lambda a:(0,0)),ring(.95,zb+.0,lambda a:(0,0)),ring(.9,zb+.5,lambda a:(0,0)),ring(.01,zb+.55,lambda a:(0,0))]
under=loft('cap_under',rows,ink)
capobjs=[band,dome,under]
def tube(name,pts,rad,m,closed=False,k=8,uv=None):
    pts=np.asarray(pts,float); n_=len(pts); rad=np.broadcast_to(rad,n_); Pp=[]
    tg=np.gradient(pts,axis=0) if not closed else (np.roll(pts,-1,0)-np.roll(pts,1,0)); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    ref=np.array([0,1,0.]) 
    for p,t_,r in zip(pts,tg,rad):
        a=np.cross(t_,ref); 
        if np.linalg.norm(a)<.2:a=np.cross(t_,[0,0,1.])
        a/=np.linalg.norm(a); b=np.cross(t_,a)
        for i in range(k): h=2*math.pi*i/k; Pp.append(p+r*(math.cos(h)*a+math.sin(h)*b))
    e=n_ if closed else n_-1; F=[[i*k+j,((i+1)%n_)*k+j,((i+1)%n_)*k+(j+1)%k,i*k+(j+1)%k] for i in range(e) for j in range(k)]
    if not closed: F+=[list(range(k))[::-1],[(n_-1)*k+j for j in range(k)]]
    return Pp,F
def join(name,parts,m):
    Pp=[];F=[]
    for p,f_ in parts: b=len(Pp); Pp+=list(p); F+=[[i+b for i in q] for q in f_]
    return obj(name,Pp,F,m)
def ropering(r,z,rad,tw):
    out=[]
    for k_ in(0,1):
        a=np.linspace(0,2*math.pi,421)[:-1]; ph=a*tw+k_*math.pi
        out.append(tube('',np.c_[(rx*r+rad*.6*np.cos(ph))*np.sin(a),cc[1]-(ry*r+rad*.6*np.cos(ph))*np.cos(a),z+rad*.6*np.sin(ph)],rad*.62,None,True,6))
    return out
red=mat('cord',col=(.16,.012,.022),rough=.7)
capobjs.append(join('cap_cord',ropering(1.012,zb,.026,60)+ropering(1.002,zm+.012,.022,60),red))
for o in capobjs:   # tilt back a little
    a=math.radians(-3.5); R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); pv=np.array([0,1.12,1.1])
    p=np.array([v_.co for v_ in o.data.vertices]); o.data.vertices.foreach_set('co',((p-pv)@R.T+pv).astype('f').ravel()); o.data.update()
# ================= HAIR
rxh=PC([-3.2,-2.4,-1.8,-1.0,-.3,.5,1.1,1.6],[1.75,1.72,1.52,1.52,1.62,1.58,1.38,1.2])
ryh=PC([-3.2,-2.4,-1.8,-1.0,-.3,.5,1.1,1.6],[1.55,1.5,1.45,1.6,1.8,1.88,1.72,1.5])
yc=PC([-3.2,-1.8,-.5,1.1],[1.6,1.5,1.3,1.22])
def hull(th,z,k=1.0,o=0): return np.array([(rxh(z)*k+o)*math.sin(th),yc(z)-(ryh(z)*k+o)*math.cos(th),z])
HP=[];HF=[];HU=[]
def outside(p,mg=.03):
    for _ in range(3):
        d=coat(p[None])[0]
        if d<mg and p[2]>-5: g_=grad(p[None])[0]; p=p+g_/max(np.linalg.norm(g_),.3)*(mg-d)
    return p
def lock(pts,wid,th,up=None,var=None,vr=(0,1)):
    pts=np.array(pts); n_=len(pts); t_=np.gradient(pts,axis=0); t_/=np.linalg.norm(t_,axis=1,keepdims=True)
    var=rng.integers(8) if var is None else var; b=len(HP); s_=np.linspace(0,1,n_)
    w=wid*np.minimum(1,.25+s_*3)*(1-s_**2.3)**.9+.002; prof=[(-1,0),(-.55,.75),(0,1),(.55,.75),(1,0),(0,-.7)]
    for i in range(n_):
        c0=np.array([0,yc(pts[i,2]),pts[i,2]]); o_=(pts[i]-c0) if up is None else up; o_=o_-t_[i]*(o_@t_[i]); o_/=np.linalg.norm(o_)+1e-9; a=np.cross(t_[i],o_)
        for j,(x,y) in enumerate(prof):
            HP.append(pts[i]+a*x*w[i]/2+o_*y*th*w[i]/wid); HU.append(((var+.04+.92*(x+1)/2)/8,1-(vr[0]+(vr[1]-vr[0])*s_[i])))
    k=6
    for i in range(n_-1):
        for j in range(k): HF.append([b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j])
def fall(th,z0,L,wid,drift,flick,lift,k0=1.,th_=.05,n_=15,wave=.05,curl=.12):
    ph=rng.uniform(0,6); pts=[]
    for s_ in np.linspace(0,1,n_):
        z=z0-L*s_+curl*max(0,s_-.72)**1.5*4*L*.5; a=th+drift*s_**1.4+wave*math.sin(ph+s_*4.5)*s_
        p=hull(a,z,k0,lift*math.sin(math.pi*min(1,s_*.9))-(.17 if z0<.95 else .02)*math.exp(-s_*8)+flick*s_**4); pts.append(outside(p))
    lock(pts,wid,th_)
# inner solid mass
a0=math.radians(39); ths=np.linspace(a0,2*math.pi-a0,60); zz=np.linspace(1.35,-1.95,30); 
IP=[outside(hull(math.pi+(t-math.pi)*(1-.24*min(1,max(0,-.2-z)/1.4)),z,.93-.10*max(0,(-z-1.2))/.75),.0) for z in zz for t in ths]
IF=[[i*60+j,i*60+j+1,(i+1)*60+j+1,(i+1)*60+j] for i in range(29) for j in range(59)]
o=obj('hair_core',IP,IF,ink); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.12; so.offset=-1; apply(o)
def ang(side,t): return side*t
# layers from bottom up: (z0, count per side, length range, width, flick, lift)
for z0,cnt,Lr,wd,fl,li in[(-.7,26,(1.45,2.0),.30,.30,.02),(-.2,26,(1.3,1.9),.30,.36,.05),(.25,24,(1.2,1.9),.32,.42,.08),(.7,24,(1.0,1.7),.33,.58,.13),(1.18,26,(1.0,1.7),.34,.54,.15),(1.2,24,(1.7,2.5),.34,.36,.16)]:
    for sd in(-1,1):
        for i in range(cnt):
            lo=math.radians(41 if z0<.5 else 34); t=lo+(math.pi-lo)*(i+rng.uniform(.1,.9))/cnt
            L_=rng.uniform(*Lr); 
            if z0-L_<-2.5 and t<1.9: L_=z0+2.5-rng.uniform(0,.3)
            fall(sd*t,z0+rng.uniform(-.15,.02 if z0>1 else .15),L_,wd*rng.uniform(.7,1.15),sd*rng.uniform(-.05,.2) if t<2.6 else rng.uniform(-.15,.15),fl*rng.uniform(.5,1.35),li,k0=rng.uniform(.96,1.0),curl=rng.uniform(.04,.42))
# loose spikes at the silhouette
for i in range(120):
    sd=rng.choice([-1,1]); t=rng.uniform(.75,2.5); z0=rng.uniform(-1.6,1.0); fall(sd*t,z0,rng.uniform(.5,.95),rng.uniform(.07,.15),sd*rng.uniform(0,.12),rng.uniform(.35,.62),.09,th_=.025,n_=12,curl=rng.uniform(.2,.6))
# cheek curtain: thin strands framing the face
for sd in(-1,1):
    for i in range(16):
        z0=rng.uniform(-.1,1.1); L_=rng.uniform(1.0,1.7); t=math.radians(rng.uniform(33,42)); fall(sd*t,z0,L_,rng.uniform(.10,.2),sd*rng.uniform(-.10,.02),rng.uniform(-.02,.12),.02,th_=.03,wave=.07,curl=.03)
part_x=.15
for sd in(-1,1):
    for i in range(34): t=math.radians(rng.uniform(33,80)); fall(sd*t,1.2,rng.uniform(.8,1.7),rng.uniform(.10,.19),sd*rng.uniform(-.05,.12),rng.uniform(.1,.4),.13,th_=.035,curl=rng.uniform(.03,.3))
# bangs, parted just right of centre
def bang(x0,x1,zt,wid,out,th_=.035,sag=.0,zs=1.36):
    pts=[]
    for s_ in np.linspace(0,1,16):
        x=x0+(x1-x0)*s_**1.5+math.copysign(.11,x1-part_x)*(s_**4-.5*math.sin(math.pi*s_)*abs(x1-part_x)); z=zs+(zt-zs)*s_; 
        yf=1.22-1.70*math.sqrt(max(.05,1-(x/1.62)**2)); h=hb.ray_cast(Vector((x,-3,min(z,1.3))),Vector((0,1,0)))
        yh=h[0].y if h[0] else 0; y=min(yf+.02,yh-.05)-out*math.sin(math.pi*min(1,s_*.85))-.02*s_
        kz=min(1,max(0,(z-.92)/.16)); xi=math.copysign(min(abs(x),1.25),x); x=x*(1-kz)+xi*kz; yi=1.24-1.60*math.sqrt(1-(xi/1.37)**2); y=y*(1-kz)+max(y,yi)*kz
        pts.append([x,y,z])
    pts=np.array(pts); pts[1:-1,1]=(pts[:-2,1]+pts[1:-1,1]+pts[2:,1])/3; lock(pts,wid,th_,up=np.array([.25*x0,-1,.1]))
for sd in(-1,1):
    for lay in range(3):
        for i in range(12):
            q=(i+rng.uniform(.0,.9))/12; x0=part_x+sd*(.03+1.05*q)
            x1=part_x+sd*(.21+.17*(sd<0)*0+1.12*q**.85+.05*rng.uniform(-1,1)); zt=.44-.02*lay-.52*q**1.0+rng.uniform(-.14,.12)
            if q<.12: zt=max(zt,.30)
            bang(x0,x1,zt,rng.uniform(.17,.27),.03+.035*lay+rng.uniform(0,.03))
    for i in range(18):   # fine tips across the brows and eyes
        q=rng.uniform(.08,1); x0=part_x+sd*(.05+.95*q); bang(x0,part_x+sd*(.24+1.05*q),.20-.42*q**.8+rng.uniform(-.14,.12),rng.uniform(.035,.075),.05+rng.uniform(0,.05),th_=.014)
    for i in range(3): bang(part_x+sd*rng.uniform(.0,.05),part_x+sd*rng.uniform(.07,.17),rng.uniform(.68,.85),rng.uniform(.1,.16),.08)
hair=obj('hair',HP,HF,mat('hair','hair',rough=.5),uv=np.array(HU))
bm_=hair.data; print('hair tris',2*len(HF))
# ================= CLASPS
gold=mat('metal',col=(.52,.36,.14),rough=.32,metal=1)
def sy(x,z,off):   # y of coat front at x,z
    y=np.linspace(-.2,1.6,500); d=coat(np.c_[np.full(500,x),y,np.full(500,z)]); k=np.where(d<0)[0]; return y[k[0]]-off
def spiral(cx,cz,r0,r1,a0,a1,n_=26): a=np.linspace(a0,a1,n_); r=np.linspace(r0,r1,n_); return np.c_[cx+r*np.cos(a),cz+r*np.sin(a)]
for ci,zc in enumerate((-3.38,-4.42)):
    parts=[]
    base=min(sy(.1,zc,.05),sy(.2,zc,.05),sy(.45,zc,.05)) ; 
    yy=lambda x:max(min(sy(abs(x),zc,.045),sy(min(abs(x)+.05,.5),zc,.045)),base-.0) if abs(x)>.09 else base
    def T2(p2,rad,o=0): parts.append(tube('',np.array([[x,yy(x)-o,zc+z] for x,z in p2]),rad,None))
    for sd in(-1,1):
        m_=lambda a:a*np.array([sd,1])
        T2(m_(np.c_[np.linspace(.03,.24,8),np.zeros(8)]),.026,.02)
        for v_ in(-1,1):
            w=lambda a:a*np.array([sd,v_])
            t=np.linspace(0,1,24); T2(w(np.c_[.17+.31*t,.115*np.sin(math.pi*t**.75)*(1-t*.25)]),.013)       # leaf outline
            T2(w(spiral(.225,.062,.058,.012,-2.6,3.6)),.012,.012); T2(w(spiral(.335,.052,.045,.010,3.6,-2.2)),.011,.012)
            T2(w(spiral(.16,.085,.040,.010,-1.4,4.6)),.011,.008); T2(w(np.c_[.24+.2*t,.028*np.sin(math.pi*t)]),.010,.014)
        T2(m_(np.c_[np.linspace(.40,.53,8),np.zeros(8)]),np.linspace(.024,.003,8),.005)
    # barrel
    z_=np.linspace(-.115,.115,40); r_=.052+.010*np.cos(z_*0)*(np.abs(np.abs(z_)-.085)<.018)+.012*(np.abs(z_)<.022)
    parts.append(tube('',np.c_[np.zeros(40),np.full(40,base-.03),zc+z_],r_,None,k=20))
    join(f'clasp_{ci}',parts,gold)
# ================= export
for o in bpy.context.collection.objects:
    o.data.validate()
S=.115   # to metres
for o in bpy.context.collection.objects: o.scale=(S,)*3
bpy.context.view_layer.update()
for o in bpy.context.collection.objects: o.select_set(True)
bpy.context.view_layer.objects.active=head; bpy.ops.object.transform_apply(scale=True,location=False,rotation=False)
bpy.ops.wm.save_as_mainfile(filepath=T+'../char.blend')
bpy.ops.export_scene.gltf(filepath=T+'../character.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=90)
print('tris',sum(len(o.data.loops)-2*len(o.data.polygons) for o in bpy.context.collection.objects))
