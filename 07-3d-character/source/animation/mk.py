import os,shutil
def sub(s,L):
    for a,b in L: assert s.count(a)>=1,a; s=s.replace(a,b)
    return s
os.makedirs('tex_an',exist_ok=True)
t=open('tex.py').read()
t=sub(t,[("zs=np.linspace(-1.2,-5.6,H)","zs=np.linspace(-1.2,-12.2,H)"),
("iy2=np.where(iy>low,iy-195*2,iy); ext=sharp(samp(ix,iy2));","iy2=np.where(iy>low,iy-195*np.ceil((iy-low)/195),iy); ext=sharp(samp(ix,iy2)); tt_=(iy-1440)%880; iys=np.where(iy>low,np.where(tt_<440,1440-tt_,1000+(tt_-440)),iy); side_=sharp(samp(ix,iys));"),
("ext*mid[...,None]+base*(1-mid[...,None]),img)","ext*mid[...,None]+side_*(1-mid[...,None]),img)"),
("im.resize((w,h),3).save('tex/face.png')","a_,b_=P(-1.56,1.46); q.rectangle([a_,b_,a_+130,b_+130],fill=(5,4,5)); im.resize((w,h),3).save('tex/face.png')")])
t=t.replace("'tex/","'tex_an/").replace("f'tex/","f'tex_an/"); open('tex_anim.py','w').write(t)
b=open('build.py').read()
i=b.index("# ================= export"); b=b[:i]
b=sub(b,[("/tex/'","/tex_an/'"),
# --- morph bookkeeping
("P,Q,M,N=norm()\n","P,Q,M,N=norm()\nP0=P.copy()\n"),
("def part(sel,cond=None):","""P1=P.copy(); slope=(zw(P0[:,2]+1e-3)-zw(P0[:,2]-1e-3))/2e-3; xfac=np.where(abs(P0[:,0])>1e-3,P1[:,0]/np.where(abs(P0[:,0])>1e-3,P0[:,0],1),1)
import mhlib
_V,_,_,_=mhlib.load()
from head import make
_Vm=make()[0]; _E=np.c_[_Vm[:,0],-_Vm[:,2],_Vm[:,1]][sorted({a for i in range(len(Q)) if N[M[i]]=='helper-l-eye' for a in Q[i]})]; IPD=2*abs((_E.min(0)+_E.max(0))/2)[0]
U_='expression/units/caucasian/'
MORPH={'blink':[('eye-left-closure',1),('eye-right-closure',1)],'wide':[('eye-left-opened-up',1),('eye-right-opened-up',1)],'squint':[('eye-left-slit',1),('eye-right-slit',1)],
'browDown':[('eyebrows-left-down',1),('eyebrows-right-down',1)],'browUp':[('eyebrows-left-up',1),('eyebrows-right-up',1)],'browInner':[('eyebrows-left-inner-up',1),('eyebrows-right-inner-up',1)],
'open':[('mouth-open',1)],'smile':[('mouth-corner-puller',1)],'sad':[('mouth-depression',1)],'snarl':[('mouth-upward-retraction',1),('nose-left-elevation',.6),('nose-right-elevation',.6)],'pucker':[('mouth-protusion',1)],'part':[('mouth-part-later',1)],'press':[('mouth-compression',1)],'wideMouth':[('mouth-retraction',1)]}
def delta(lst):
    R=np.zeros_like(P)
    for n_,w in lst:
        ks=[k for k in mhlib.Z.files if k.endswith(U_+n_+'.index')]; assert len(ks)==1,(n_,ks); k=ks[0]; R[mhlib.Z[k]]+=w*1e-3*mhlib.Z[k[:-5]+'vector'].astype(float)
    R=np.c_[R[:,0],-R[:,2],R[:,1]]/IPD; R[:,0]*=xfac; R[:,2]*=slope; return R
DEL={k:delta(v) for k,v in MORPH.items()}
KEYS={}
def partidx(sel,cond=None):
    q=[Q[i] for i in range(len(Q)) if N[M[i]] in sel and (cond is None or cond(P[Q[i]]))]
    u=sorted({a for f in q for a in f}); m={a:i for i,a in enumerate(u)}; return np.array(u),[[m[a] for a in f] for f in q]
def morphs(o,sel,cond,levels,solid=0):   # same modifiers on every expression -> exact vertex deltas
    u,f=partidx(sel,cond); base=np.array([v.co for v in o.data.vertices])
    def run(X):
        me_=bpy.data.meshes.new('t'); me_.from_pydata(X.tolist(),[],f); o_=bpy.data.objects.new('t',me_); bpy.context.collection.objects.link(o_)
        if levels: s_=o_.modifiers.new('s','SUBSURF'); s_.levels=levels
        if solid: s_=o_.modifiers.new('t','SOLIDIFY'); s_.thickness=solid
        apply(o_); r=np.array([v.co for v in o_.data.vertices]); bpy.data.objects.remove(o_); return r
    b0=run(P[u]); assert len(b0)==len(base); KEYS[o.name]={k:run(P[u]+D[u])-b0 for k,D in DEL.items()}
def part(sel,cond=None):"""),
("hp,hf=part(['body'],lambda p:","hcond=(lambda p:"),("skin=mat('skin'","hp,hf=part(['body'],hcond)\nskin=mat('skin'"),
("eye=mat('eye','eye',rough=.15)","""morphs(head,['body'],hcond,2)
# mouth cavity: everything hidden behind the lips becomes black
cav=np.zeros(len(hv),bool)
for i_ in np.where((abs(hv[:,0])<.85)&(hv[:,2]>-1.7)&(hv[:,2]<-.45)&(hv[:,1]<1.9))[0]:
    h_=hb.ray_cast(Vector((hv[i_,0],-3,hv[i_,2])),Vector((0,1,0)))
    if h_[0] is None or hv[i_,1]-h_[0].y<(.010 if abs(hv[i_,0])>.18 and -1.2<hv[i_,2]<-.9 else .03): continue
    n_=Vector(nn[i_]); r_=hb.ray_cast(Vector(hv[i_])+n_*.004,n_,2.4 if nn[i_,1]<-.4 and hv[i_,1]>.5 else 1.1)   # cavity walls face another wall
    if r_[0] is not None: cav[i_]=True
dep=np.full(len(hv),0.0)
for i_ in np.where((abs(hv[:,0])<1.1)&(hv[:,2]>-2.0)&(hv[:,2]<-.3)&(hv[:,1]<2.2))[0]:
    h_=hb.ray_cast(Vector((hv[i_,0],-3,hv[i_,2])),Vector((0,1,0))); dep[i_]=hv[i_,1]-h_[0].y if h_[0] is not None else 0
ed_=np.array([e_.vertices[:] for e_ in me.edges]); n0=cav.sum()
for _ in range(60):   # flood the cavity along the surface, the lips themselves (depth 0) stop it
    g_=np.zeros(len(hv),bool); g_[ed_[cav[ed_[:,0]],1]]=True; g_[ed_[cav[ed_[:,1]],0]]=True; g_&=(dep>.022)&~cav
    if not g_.any(): break
    cav|=g_
print('flood',n0,'->',cav.sum())
for p in me.polygons:
    if sum(cav[vi[i]] for i in p.loop_indices)>=2:
        for i in p.loop_indices: L[i]=[(-1.51+1.6)/3.2,(1.41+2.9)/4.4]
me.uv_layers[0].data.foreach_set('uv',L.astype('f').ravel()); print('cavity',cav.sum())
teeth=mat('teeth',col=(.84,.83,.81),rough=.4)
tx=np.linspace(-.33,.33,33); ty=[]
for x_ in tx:
    h_=hb.ray_cast(Vector((x_,-3,-.99)),Vector((0,1,0))); ty.append(h_[0].y+.24)
ty=np.polyval(np.polyfit(tx**2,ty,2),tx**2)
tb=-1.062+.05*(tx/.33)**2
o_=obj('teeth_upper',[(x_,y_,z_) for x_,y_,b_ in zip(tx,ty,tb) for z_ in(-.80,-.95,b_)],[[i*3+j,i*3+3+j,i*3+4+j,i*3+1+j] for i in range(32) for j in(0,1)],teeth); KEYS[o_.name]={}
eye=mat('eye','eye',rough=.15)"""),
("so.thickness=.012; apply(o)","so.thickness=.012; apply(o); morphs(o,[f'helper-{s}-eyelashes-{k}'],None,0,.012)"),
# --- coat with sleeves to the wrist
("def coat(p):","SH=np.array([2.62,1.82,-3.4]); _d=np.array([.36,0,-.93]); _d/=np.linalg.norm(_d); EL=SH+4.3*_d; _g=np.array([.30,-.06,-.95]); _g/=np.linalg.norm(_g); WR=EL+3.9*_g\ndef arm(q):\n    t=((q-SH)@_d); return smin(cap(q,SH,EL,.76,.64),cap(q,EL,WR,.64,.52),.15)+.030*np.sin(t*4.4+q[...,1]*2.0)*np.exp(-((t-4.2)/1.3)**2)+.018*np.sin(t*2.9+q[...,1]*3)\ndef coat(p):"),
("d=smin(d,cap(q,(2.62,1.82,-3.4),(3.0,1.62,-7),.76,.66),.28)","d=smin(d,arm(q),.24)"),
("-.02*np.exp(-((x-3.0)/.7)**2)*np.sin(z*4.2+y*2.2+x)/(1+np.exp((z+3.9)*8))",""),
("s=.045; gx=np.arange(-4.25,4.26,s); gy=np.arange(.1,3.4,s); gz=np.arange(-5.45,-1.4,s)","s=.062; gx=np.arange(-6.4,6.41,s); gy=np.arange(-.1,3.5,s); gz=np.arange(-12.0,-1.4,s)"),
("D[...,0]=.02","D=np.maximum(D,((G*[0,1,1]+np.abs(G[...,:1])*[1,0,0])-WR)@_g); D[...,0]=.02"),
("in_=v[:,2]>gz[0]+s*1.5","in_=(v[:,2]>gz[0]+s*1.5)&((((v*[0,1,1]+np.abs(v[:,:1])*[1,0,0])-WR)@_g)<-s)"),
("((p[:,2]+5.6)/4.4)","((p[:,2]+12.2)/11.0)"),
("co=obj('coat',","""ac=v[f.ravel()]*[0,1,1]+np.abs(v[f.ravel(),:1])*[1,0,0]; ta=(ac-SH)@_d; sl=np.repeat((ta.reshape(-1,3).min(1)>1.0)&(arm(ac).reshape(-1,3).max(1)<.05),3)
LU[sl]=np.c_[.955+.03*np.cos(np.arctan2(ac[sl,1]-1.8,ac[sl,0]-SH[0]-ta[sl]*.36)),.10+.8*(ta[sl]/9)]
co=obj('coat',"""),
("enumerate((-3.38,-4.42))","enumerate([-3.38-1.043*i for i in range(8)])"),
])
b+=open('rig.py').read()
open('build_anim.py','w').write(b)
