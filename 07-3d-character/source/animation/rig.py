# ================= cuffs, hands, skeleton
def ringtube(name,c,ax,r0,r1,L,m,rep=2.5,n=48):
    ax=np.array(ax)/np.linalg.norm(ax); a=np.cross(ax,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(ax,a); Pp=[];uv=[];rows_=[(0,r0*.9),(0,r0),(.5,(r0+r1)/2+.015),(1,r1),(1,r1*.86),(.75,r1*.8)]
    vv=[0,.02,.5,.98,1,1]
    for (t,r),w in zip(rows_,vv):
        for i in range(n+1): h=2*math.pi*i/n; Pp.append(c+ax*L*t+r*(a*math.cos(h)+b*math.sin(h))); uv.append((i/n*rep,1-w))
    k=n+1; return obj(name,Pp,[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(len(rows_)-1) for j in range(n)],m,uv=uv)
capm=bpy.data.materials['cap']; shm=mat('shirt_cuff',col=(.93,.92,.90),rough=.9)
import json as _j
raw=_j.load(open(mhlib.B)); bn=[b_['name'] for b_ in raw['bones']]; SI=np.array(raw['skinIndices']).reshape(-1,4)[:len(P)]; SW=np.array(raw['skinWeights']).reshape(-1,4)[:len(P)]
def JT(n_): k=N.index('joint-'+n_); return P[sorted({a for q_,m_ in zip(Q,M) if m_==k for a in q_})].mean(0)
handm=mat('hand',col=(.955,.955,.955),rough=.75)
BONES={'root':((0,1.6,-11.5),None),'chest':((0,1.7,-8.5),'root'),'neck':((0,1.55,-2.35),'chest'),'head':((0,1.35,-1.75),'neck')}
for s_,c_ in(('l',1),('r',-1)): BONES['eye_'+s_]=((c_*.5,0.0,0.0),'head')
SKIN={}; INFO={}
def rotmin(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v_=np.cross(a,b); c_=a@b; K=np.array([[0,-v_[2],v_[1]],[v_[2],0,-v_[0]],[-v_[1],v_[0],0]]); return np.eye(3)+K+K@K/(1+c_)
for s_,sg in(('l',1),('r',-1)):
    mir=np.array([sg,1,1]); Sx,Ex,Wx=SH*mir,EL*mir,WR*mir; fd=_g*mir
    Em,Wm=JT(s_+'-elbow'),JT(s_+'-hand'); fm=(Wm-Em)/np.linalg.norm(Wm-Em); R_=rotmin(fm,fd); HS=.95
    tr=lambda p:(p-Wm)@R_.T*HS+Wx+fd*.42
    q_=[Q[i] for i in range(len(Q)) if N[M[i]]=='body' and P[Q[i],0].mean()*sg>3 and ((P[Q[i]]-Wm)@fm).min()>-.55 and np.linalg.norm(P[Q[i]]-Wm,axis=1).max()<6]
    u_=sorted({a for f_ in q_ for a in f_}); mm={a:i for i,a in enumerate(u_)}
    ho=obj('hand_'+s_,tr(P[u_]),[[mm[a] for a in f_] for f_ in q_],handm,uv=np.zeros((len(u_),2)))
    gn=['hand_b_'+s_]+[f'f{k}{j}_{s_}' for k in range(1,6) for j in range(1,4)]
    WT=np.zeros((len(u_),16))
    for i,a in enumerate(u_):
        for bi,w in zip(SI[a],SW[a]):
            if w<=0: continue
            nm=bn[bi]; nm=nm.split('____')[0]; k=0
            if nm.startswith('finger'): k=1+(int(nm[6])-1)*3+int(nm[8])-1
            WT[i,k]+=w
    WT/=WT.sum(1,keepdims=True)
    for k in range(16): g_=ho.vertex_groups.new(name=gn[k]); [g_.add([int(i)],float(WT[i,k]),'REPLACE') for i in np.where(WT[:,k]>.001)[0]]
    sub(ho,1); SKIN[ho.name]='done'
    BONES['armU_'+s_]=(Sx,'chest'); BONES['armF_'+s_]=(Ex,'armU_'+s_); BONES['hand_b_'+s_]=(Wx+fd*.42,'armF_'+s_)
    F_={}
    for k in range(1,6):
        js=[tr(JT(f'{s_}-finger-{k}-{j}')) for j in(1,2,3,4)]; F_[k]=js
        for j in range(1,4): BONES[f'f{k}{j}_{s_}']=(js[j-1],'hand_b_'+s_ if j==1 else f'f{k}{j-1}_{s_}')
    d3=(F_[3][0]-(Wx+fd*.42)); d3/=np.linalg.norm(d3); across=F_[2][0]-F_[5][0]; pn=np.cross(d3,across); pn/=np.linalg.norm(pn)
    bend=(F_[3][3]-F_[3][0]); bend-=(bend@d3)*d3
    if bend@pn<0: pn=-pn
    gl=lambda p:[float(p[0]),float(p[2]),float(-p[1])]
    INFO[s_]=dict(S=gl(Sx),E=gl(Ex),W=gl(Wx+fd*.42),F=gl(d3),N=gl(pn),fingers={k:[gl(x) for x in js] for k,js in F_.items()},bend=float(abs(bend@pn)))
    ringtube('cuff_'+s_,Wx-fd*.62,fd,.60,.585,.72,capm); ringtube('shirtcuff_'+s_,Wx+fd*.06,fd,.50,.49,.17,shm)
_j.dump(INFO,open(T+'../an/rig.json','w'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(((x-a)/(b-a)).clip(0,1))
def groups(o,W_):
    for k,w in W_.items():
        g_=o.vertex_groups.new(name=k)
        for i in np.where(w>.002)[0]: g_.add([int(i)],float(w[i]),'REPLACE')
for o in list(bpy.context.collection.objects):
    if o.name in SKIN: continue
    p=np.array([v_.co for v_ in o.data.vertices]); one=np.ones(len(p)); n_=o.name; z=p[:,2]
    if n_.startswith(('cuff','shirtcuff')): W_={'armF_'+n_[-1]:one}
    elif n_.startswith('eye_'): W_={n_:one}
    elif n_=='head' or n_.startswith('shirt_collar') : 
        h=ss(-2.25,-1.55,z)*(n_=='head'); c_=1-ss(-2.75,-2.1,z) if n_=='head' else .75*one; W_={'head':h,'neck':(1-h)*(1-c_),'chest':(1-h)*c_}
    elif n_.startswith('hair'): h=.30+.70*ss(-2.5,-1.0,z); W_={'head':h,'chest':1-h}
    elif n_.startswith(('cap','teeth','lash')): W_={'head':one}
    elif n_=='coat':
        W_={'chest':one*1.0}
        for s_,sg in(('l',1),('r',-1)):
            q=p*[sg,1,1]; t=(q-SH)@_d; da=arm(q); e=((abs(q[:,0])/2.4)**2.6+(abs(q[:,1]-1.72)/1.32)**2.6+(np.maximum(0,q[:,2]+3.7)/1.25)**2.6+1e-9)**(1/2.6); dt=(e-1)*1.25
            a=ss(-.55,.75,t)*ss(-.35,.30,dt-da)*(q[:,0]>1.2); a=np.where(t>1.6,np.where(dt-da>0.02,1,a),a); fo=ss(-.55,.55,(q-EL)@_g)
            W_['armU_'+s_]=a*(1-fo); W_['armF_'+s_]=a*fo; W_['chest']=W_['chest']-a
    else: W_={'chest':one}
    groups(o,W_)
S=.115
arm_=bpy.data.armatures.new('rig'); ao=bpy.data.objects.new('rig',arm_); 
meshes=[o for o in bpy.context.collection.objects]
bpy.context.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT'); eb={}
for k,(h,pa) in BONES.items():
    b_=arm_.edit_bones.new(k); b_.head=Vector(np.array(h,float)*S); b_.tail=b_.head+Vector((0,0,.02)); eb[k]=b_
    if pa: b_.parent=eb[pa]
bpy.ops.object.mode_set(mode='OBJECT')
for o in meshes:
    p=np.array([v_.co for v_ in o.data.vertices])*S; o.data.vertices.foreach_set('co',p.astype('f').ravel()); o.data.update()
    if o.name in KEYS:
        o.shape_key_add(name='Basis')
        for k,D in KEYS[o.name].items():
            sk=o.shape_key_add(name=k); sk.data.foreach_set('co',(p+D*S).astype('f').ravel())
    o.parent=ao; m_=o.modifiers.new('rig','ARMATURE'); m_.object=ao
bpy.ops.wm.save_as_mainfile(filepath=T+'../anim.blend')
bpy.ops.export_scene.gltf(filepath=T+'../site_an/character_rigged.glb',export_format='GLB',export_image_format='JPEG',export_jpeg_quality=92,export_morph=True,export_morph_normal=False,export_skins=True,export_animations=False,export_influence_nb=4)
print('done',INFO['l'])
