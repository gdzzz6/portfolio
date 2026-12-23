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
handm=None
BONES={'root':((0,1.6,-11.5),None),'chest':((0,1.7,-8.5),'root'),'neck':((0,1.55,-2.35),'chest'),'head':((0,1.35,-1.75),'neck')}
for s_,c_ in(('l',1),('r',-1)): BONES['eye_'+s_]=((c_*.5,0.0,0.0),'head')
def draw_hand(H):
    from PIL import Image,ImageDraw
    K=520; W_,H_=int(8*K),int(5.2*K); im=Image.new('RGB',(W_,H_),(250,250,250)); q=ImageDraw.Draw(im)
    J={k:[((p-H['O'])@H['A'],(p-H['O'])@H['F']) for p in js] for k,js in H['js'].items()}
    def ln(pts,wd,back,tap=.6,col=(10,9,11)):
        p=np.array(pts,float); t=np.linspace(0,1,len(p)); T_=np.linspace(0,1,260); c=np.polyfit(t,p,min(3,len(p)-1)); 
        for t_ in T_:
            a,f=np.polyval(c[:,0],t_),np.polyval(c[:,1],t_); r=wd*math.sin(math.pi*min(max(t_,.03),.97))**tap*K; x=(a+2+(4 if back else 0))*K; y=(3.6-f)*K; q.ellipse([x-r,y-r,x+r,y+r],fill=col)
    for k,js in J.items():
        js=np.array(js); hw=[.17,.155,.165,.155,.13][k-1]
        for j in(0,1,2):
            if k==1 and j==0: continue
            d=js[j+1]-js[j]; d/=np.linalg.norm(d); n=np.array([d[1],-d[0]]); c=js[j]+(d*.10 if j==0 else 0)
            if j: # finger folds on the palm side, knuckle wrinkles on the back
                for o in((-.022,.026) if j==1 else (0,)): ln([c-n*hw*.8+d*(o+.012),c+d*(o-.012),c+n*hw*.8+d*(o+.012)],.0085,False)
                for o,w in((-.05,.45),(0,.6),(.05,.42)): ln([c-n*hw*w+d*(o+.014),c+d*(o-.014),c+n*hw*w+d*(o+.014)],.0062,True)
            else: 
                c=js[0]+d*.42; ln([c-n*hw*.95,c-d*.02,c+n*hw*.95],.0085,False); c=js[0]; ln([c-n*hw*.7-d*.03,c+d*.05,c+n*hw*.7-d*.03],.0065,True)
        d=js[3]-js[2]; L_=np.linalg.norm(d); d/=L_; n=np.array([d[1],-d[0]]); c=js[3]-d*.02; w=hw*.60; l_=.17   # nail
        th=np.linspace(0,2*math.pi,200); e=[(c+n*w*np.sign(math.cos(a))*abs(math.cos(a))**.75+d*l_*np.sign(math.sin(a))*abs(math.sin(a))**.8) for a in th]
        q.line([((a+6)*K,(3.6-f)*K) for a,f in e],fill=(10,9,11),width=11)
        ln([c-n*w*.55-d*l_*.55,c-d*l_*.40,c+n*w*.55-d*l_*.55],.004,True)
    k2,k3,k4,k5=[np.array(J[k][0]) for k in(2,3,4,5)]; t1,t2=np.array(J[1][0]),np.array(J[1][1])
    ln([k5*.82+k2*.02+[-.16,.0],k4*.93,k3*.98,(k2+k3)/2+[0,.10]],.0095,False)        # heart line
    ln([k2*.88+[.22,0],k2*.80+[0,-.02],k3*.76,k5*.66],.0090,False)                     # head line
    ln([k2*.88+[.22,0],k2*.74,k3*.48+[.02,0],k3*.22+[.10,0]],.0100,False)              # life line
    for k in(k2,k3,k4,k5): ln([k*.90,k*.72,k*.52],.0040,True)
    im.resize((W_//2,H_//2),3).save(T+'hand.png')
SKIN={}; INFO={}
def rotmin(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v_=np.cross(a,b); c_=a@b; K=np.array([[0,-v_[2],v_[1]],[v_[2],0,-v_[0]],[-v_[1],v_[0],0]]); return np.eye(3)+K+K@K/(1+c_)
for s_,sg in(('l',1),('r',-1)):
    mir=np.array([sg,1,1]); Sx,Ex,Wx=SH*mir,EL*mir,WR*mir; fd=_g*mir
    Em,Wm=JT(s_+'-elbow'),JT(s_+'-hand'); fm=(Wm-Em)/np.linalg.norm(Wm-Em); R_=rotmin(fm,fd); HS=.90
    def tr(p):
        a_=(p-Wm)@fm; r_=p-Wm-np.outer(np.atleast_1d(a_),fm).reshape(np.shape(p)); k_=np.clip(-np.asarray(a_)/.9,0,1)*.45   # forearm slims down inside the cuff
        return ((p-Wm)-r_*(k_[...,None] if np.ndim(k_) else k_))@R_.T*HS+Wx+fd*.42
    q_=[Q[i] for i in range(len(Q)) if N[M[i]]=='body' and P[Q[i],0].mean()*sg>3 and ((P[Q[i]]-Wm)@fm).min()>-1.25 and np.linalg.norm(P[Q[i]]-Wm,axis=1).max()<6 and all(bn[SI[a_][int(np.argmax(SW[a_]))]].startswith(('wrist','finger','metacarpal','lowerarm')) for a_ in Q[i])]
    u_=sorted({a for f_ in q_ for a in f_}); mm={a:i for i,a in enumerate(u_)}
    ho=obj('hand_'+s_,tr(P[u_]),[[mm[a] for a in f_] for f_ in q_],handm,uv=np.zeros((len(u_),2)))
    gn=['hand_b_'+s_]+[f'f{k}{j}_{s_}' for k in range(1,6) for j in range(1,4)]+['armF_'+s_]
    WT=np.zeros((len(u_),17))
    for i,a in enumerate(u_):
        for bi,w in zip(SI[a],SW[a]):
            if w<=0: continue
            nm=bn[bi]; nm=nm.split('____')[0]; k=0
            if nm.startswith('finger'): k=1+(int(nm[6])-1)*3+int(nm[8])-1
            WT[i,k]+=w
    al_=((P[u_]-Wm)@fm); fr_=np.clip((-.10-al_)/.75,0,1); fr_=fr_*fr_*(3-2*fr_); WT/=WT.sum(1,keepdims=True); WT*=(1-fr_)[:,None]; WT[:,16]=fr_
    for k in range(17): g_=ho.vertex_groups.new(name=gn[k]); [g_.add([int(i)],float(WT[i,k]),'REPLACE') for i in np.where(WT[:,k]>.001)[0]]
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
    # hand frame: F along the fingers, A towards the thumb, N out of the palm
    A_=np.cross(d3,pn); A_/=np.linalg.norm(A_); A_=A_ if A_@(F_[2][0]-F_[5][0])>0 else -A_
    O_=Wx+fd*.42; HF=dict(O=O_,F=d3,A=A_,N=pn,js=F_); 
    if s_=='l': draw_hand(HF); handm=mat('hand','hand',rough=.75)
    ho=bpy.data.objects['hand_'+s_]; ho.data.materials.clear(); ho.data.materials.append(handm)
    hv_=np.array([v_.co for v_ in ho.data.vertices])-O_; ca,cf=hv_@A_,hv_@d3; lu=ho.data.uv_layers[0]
    for p_ in ho.data.polygons:
        pal=np.array(p_.normal)@pn>0
        for li in p_.loop_indices:
            i_=ho.data.loops[li].vertex_index; u0=min(max((ca[i_]+2)/4,.002),.998); lu.data[li].uv=((u0+(0 if pal else 1))/2,min(max((cf[i_]+1.6)/5.2,.002),.998))
    INFO[s_]['A']=gl(A_)
    ringtube('cuff_'+s_,Wx-fd*.62,fd,.60,.585,.72,capm); ringtube('shirtcuff_'+s_,Wx+fd*.06,fd,.475,.455,.20,shm)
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
