import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
rng=np.random.default_rng(4)
R=Image.open('ref1.png').convert('RGB'); S=np.asarray(R).astype(float)
def px(X,Z): return 541+187*X, 470-187*Z
def samp(x,y):
    return np.stack([nd.map_coordinates(S[...,c],[y,x],order=3,mode='nearest') for c in range(3)],-1).clip(0,255)
def sharp(a): 
    b=np.stack([nd.gaussian_filter(a[...,c],2.2) for c in range(3)],-1); return (a+.7*(a-b)).clip(0,255)
def save(a,n): Image.fromarray(a.clip(0,255).astype('uint8')).save(f'tex/{n}.png')
def nrm(a,n,k):
    h=nd.gaussian_filter(a.mean(-1)/255,1.6); h=np.sqrt(h); gy,gx=np.gradient(h); v=np.stack([-gx*k,gy*k,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); save((v*.5+.5)*255,n)
def tweed(h,w):
    n=nd.gaussian_filter(rng.random((h,w)),(3.5,.7)); y,x=np.mgrid[:h,:w]
    n2=nd.map_coordinates(n,[(y+x*.35)%h,x],order=1,mode='wrap'); n2=(n2-n2.min())/(n2.max()-n2.min())
    t=(n2>.62)*22*(n2-.3)+13; return np.stack([t*1.05,t,t],-1)
# ---- coat 4096x2048: left half front, right half back; X -4.2..4.2 Z -5.6..-1.2
W=H=2048; xs=np.linspace(-4.2,4.2,W); zs=np.linspace(-1.2,-5.6,H); X,Z=np.meshgrid(xs,zs); ix,iy=px(X,Z)
img=sharp(samp(ix,iy)); base=tweed(H,W)
def ss(a,b,v): t=((v-a)/(b-a)).clip(0,1); return t*t*(3-2*t)
shoulder=np.interp(np.abs(ix-541),[0,330,440,541],[880,905,935,985])
m=ss(4,60,ix)*ss(4,60,1086-ix)*ss(0,14,iy-shoulder)
low=1440
# rows below the picture: repeat the 195px placket motif
iy2=np.where(iy>low,iy-195*2,iy); ext=sharp(samp(ix,iy2)); mid=ss(-8,8,235-np.abs(ix-532))
img=np.where((iy>low)[...,None],ext*mid[...,None]+base*(1-mid[...,None]),img)
front=img*m[...,None]+base*(1-m[...,None])
# back: scrolls moved inwards
back=tweed(H,W)
for sgn in(1,-1):
    bx=ix+sgn*120*np.where(sgn*(ix-541)<0,-1,-1)*-1 if 0 else None
for side in(-1,1):
    sx=541+side*(np.abs(ix-541)+120); half=(np.sign(ix-541)==side)|(ix==541)
    c=sharp(samp(sx,np.minimum(iy,1445))); mm=half*ss(255,275,np.abs(sx-541))*ss(0,40,543-np.abs(sx-541))*ss(960,1000,iy)*ss(0,30,1440-iy)
    back=back*(1-mm[...,None])+np.maximum(c,back)*mm[...,None]
coat=np.concatenate([front,back],1); save(coat,'coat'); nrm(coat,'coat_n',5)
# ---- cap band: +-36deg mirrored, tiled 5x in geometry
w,h=1024,768; u=np.linspace(-1,1,w); v=np.linspace(0,1,h); U,Vv=np.meshgrid(u,v)
t=np.abs(U)*math.radians(36.2); bx=542+272*np.sin(t); by=100+Vv*146+44*(1-np.cos(t))
band=sharp(samp(bx,by)); save(band,'band'); nrm(band,'band_n',5)
# ---- dome, azimuthal
n=1536; y,x=np.mgrid[:n,:n]; X=(x-n/2)/(n/2); Y=(y-n/2)/(n/2); r=np.hypot(X,Y); a=np.arctan2(X,Y)
d=tweed(n,n)
D=Image.fromarray(d.clip(0,255).astype('uint8')); 
def crop(cx,cy,hw,hh,s): 
    gx,gy=np.meshgrid(np.linspace(cx-hw,cx+hw,s),np.linspace(cy-hh,cy+hh,int(s*hh/hw))); return Image.fromarray(sharp(samp(gx,gy)).astype('uint8'))
def paste(im,ang,rad,rot=0,shape='d'):
    w,h=im.size; k=Image.new('L',(w*2,h*2),0); q=ImageDraw.Draw(k)
    if shape=='d': q.polygon([(w,0),(2*w,h),(w,2*h),(0,h)],fill=255)
    else: q.ellipse([4,4,2*w-4,2*h-4],fill=255)
    k=k.resize((w,h)).filter(ImageFilter.GaussianBlur(2)); im=im.rotate(ang+rot,expand=True,resample=3); k=k.rotate(ang+rot,expand=True,resample=3)
    cx=n/2+rad*n/2*math.sin(math.radians(ang)); cy=n/2+rad*n/2*math.cos(math.radians(ang)); D.paste(im,(int(cx-im.size[0]/2),int(cy-im.size[1]/2)),k)
red=crop(190,1240,78,78,300); iv=crop(413,1046,56,62,330); go=crop(413,1238,56,66,300); gr=crop(413,1137,54,40,250)
for i in range(4):
    paste(iv,i*90,.66); paste(red,i*90+45,.62,shape='o')
    paste(gr,i*90+22.5,.83); paste(gr,i*90-22.5,.83)
paste(go,0,0)
d=np.asarray(D).astype(float)
def rope(mask_d,wid,col,phase):
    k=np.exp(-(mask_d/wid)**4)*(.55+.45*np.sin(phase)); d[:]=d*(1-k[...,None])+np.array(col)*k[...,None]
gold=(205,164,86); ivory=(232,214,176); crim=(120,20,32)
rope((r-.955)*n/2,7,ivory,a*150+r*90); rope((r-.985)*n/2,7,crim,a*160-r*90)
rope((r-.27)*n/2,7,gold,a*50+r*90)
for i in range(4):
    al=(a-math.radians(i*90+22.5)+math.pi)%(2*math.pi)-math.pi
    for q in(0,45):
        al=(a-math.radians(i*90+22.5+q)+math.pi)%(2*math.pi)-math.pi; dist=np.where(np.abs(al)<1,np.sin(al)*r*n/2,999)
        dist=np.where((r>.27)&(r<.73),dist,999); rope(dist,6,gold if q==0 else crim,r*170+dist*.4)
save(d,'dome'); nrm(d,'dome_n',4)
# ---- collar tile: unwarp left collar piece
def quad(c,w,h):
    u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)); tl,tr,br,bl=map(np.array,c)
    p=(1-v)[...,None]*((1-u)[...,None]*tl+u[...,None]*tr)+v[...,None]*((1-u)[...,None]*bl+u[...,None]*br); return sharp(samp(p[...,0],p[...,1]))
c=quad([(352,800),(470,888),(482,1000),(334,902)],700,560)   # ends at the front edge
b=quad([(352,800),(425,850),(425,952),(334,902)],440,560)
col=np.concatenate([b[:,::-1],b,c],1); save(col,'collar'); nrm(col,'collar_n',5); print('collar',col.shape,b.shape[1]*2/col.shape[1])
# ---- shirt: linen with grey stitching
h,w=512,2048; im=Image.new('RGB',(w*2,h*2),(247,246,243)); q=ImageDraw.Draw(im)
for yy in(60,84): 
    for xx in range(0,w*2,34): q.line([(xx,yy),(xx+22,yy)],fill=(120,118,116),width=4)
for xx in range(0,w*2,170):
    for o,c_ in((0,150),(14,190)):
        q.polygon([(xx+85,150+o),(xx+160-o,260),(xx+85,370-o),(xx+10+o,260)],outline=(c_,)*3,width=6)
    q.line([(xx,150),(xx+30,190),(xx,230)],fill=(175,)*3,width=6); q.line([(xx,370),(xx+30,330),(xx,290)],fill=(175,)*3,width=6)
im.resize((w,h),3).save('tex/shirt.png')
# ---- hair strips: 8 variants, u across, v along
w,h=2048,1024; im=Image.new('RGB',(w,h),(7,7,9)); q=ImageDraw.Draw(im)
for k in range(8):
    x0=k*256
    for j in range([5,9,3,7,2,8,4,6][k]):
        cx=x0+rng.uniform(40,216); y0=rng.uniform(.02,.6)*h; L=rng.uniform(.15,.4)*h; bend=rng.uniform(-18,18); g=int(rng.uniform(80,235)); wd=rng.uniform(1.2,3.6)
        for s in np.linspace(0,1,70):
            r_=wd*math.sin(math.pi*s)**.7+.3; X_=cx+bend*s*s; Y_=y0+L*s; q.ellipse([X_-r_,Y_-r_*3,X_+r_,Y_+r_*3],fill=(g,g,g))
im.save('tex/hair.png')
# ---- face: planar X -1.6..1.6, Z -2.9..1.5 (scale 640/unit)
K=640; w,h=int(3.2*K),int(4.4*K); X,Z=np.meshgrid(np.linspace(-1.6,1.6,w),np.linspace(1.5,-2.9,h)); ix,iy=px(X,Z)
f=np.full((h,w,3),250.); src=samp(ix,iy); L=src.mean(-1); L=((L-60)/(225-60)).clip(0,1)*250
def ell(x0,x1,y0,y1): return ss(1,.86,np.maximum(np.abs((ix-(x0+x1)/2)/((x1-x0)/2)),np.abs((iy-(y0+y1)/2)/((y1-y0)/2))))
m=np.maximum(ell(482,592,546,622),np.maximum(ell(470,616,618,665),ell(505,575,664,692))); f=f*(1-m[...,None])+L[...,None]*m[...,None]
im=Image.fromarray(f.astype('uint8')).resize((w*2,h*2),3); q=ImageDraw.Draw(im)
def P(X,Z): return ((X+1.6)*K*2,(1.5-Z)*K*2)
def stroke(p0,c,p1,wd,col=(8,8,10),tap=.6,both=False):
    for s in np.linspace(0,1,90):
        x=(1-s)**2*p0[0]+2*s*(1-s)*c[0]+s*s*p1[0]; z=(1-s)**2*p0[1]+2*s*(1-s)*c[1]+s*s*p1[1]
        r=wd*((1-s)**tap if not both else math.sin(math.pi*min(max(s,.02),.98))**tap)*K*2; a,b=P(x,z); r=max(r,.8); q.ellipse([a-r,b-r,a+r,b+r],fill=col)
for g in(-1,1):
    # brow
    for i in range(260):
        s=rng.random(); bx=.15+.72*s; bz=.185+.10*s-.17*max(0,s-.62)**1.4*2+rng.uniform(-.045,.045)*(.55+.45*min(1,s*4))*(1-.5*s); l=.17
        stroke((g*bx,bz),(g*(bx+l*.5),bz+.035),(g*min(bx+l,.98),bz+.03-.08*s),.0085)
    # cheek hatch, jaw hatch
    for i in range(46):
        s=i/45; z=-.42-.95*s; xo=1.0-.26*max(0,s-.45); L_=.36*math.sin(math.pi*min(1,.18+s*.8))
        stroke((g*xo,z+.17),(g*(xo-L_*.5),z+.04),(g*(xo-L_),z-.07+rng.uniform(-.02,.02)),.0042,tap=.8)
    # inner socket hatch, lines below the eye
    for i in range(6):
        a,b_=.285-.017*i,.115-.03*i; stroke((g*a,b_),(g*(a-.03),b_-.03),(g*(a-.06),b_-.075),.0026)
    for i in range(1): stroke((g*(.34+.05*i),-.17-.022*i),(g*(.52+.02*i),-.225-.022*i),(g*(.72-.03*i),-.175-.022*i),.0026,both=True)
    # neck tendons
    for i in range(4): stroke((g*(.62-.03*i),-1.72-.04*i),(g*(.46-.028*i),-2.05),(g*(.30-.026*i),-2.36+.04*i),.0030,both=True)
im.resize((w,h),3).save('tex/face.png')
# ---- eye: planar 0..1 over eyeball
n=512; im=Image.new('RGB',(n*2,n*2),(246,245,242)); q=ImageDraw.Draw(im); c=n
def ci(r,col): q.ellipse([c-r,c-r,c+r,c+r],fill=col)
ri=238; ci(ri,(12,12,14)); ci(ri-22,(66,64,66))
for i in range(120):
    a=i/120*2*math.pi+rng.uniform(-.02,.02); r0,r1=100,ri-24-rng.uniform(0,40); q.line([(c+r0*math.cos(a),c+r0*math.sin(a)),(c+r1*math.cos(a),c+r1*math.sin(a))],fill=(14,14,16) if i%2 else (150,148,146),width=4)
q.pieslice([c-ri+10,c-ri+10,c+ri-10,c+ri-10],190,350,fill=(16,16,18)); ci(104,(4,4,5)); q.ellipse([c+30,c-90,c+92,c-34],fill=(255,)*3)
im.resize((n,n),3).save('tex/eye.png')
