import sys,json,numpy as np,re
src=open('an/align.py').read(); i=src.index("T=[mf(tts(p))"); exec(src[:i].replace("sr,u=wavfile.read('an/user.wav')","sr,u=wavfile.read('an/user.wav')"))
import soundfile as sf
k,n=sys.argv[1:3]; seg=json.load(open(f'an/seg_{k}.json')); y,s=sf.read(f'out/new/golos_{n}.wav'); y=resample_poly(y[:,0],1,3)
G={'n':('neutral',P[:2]),'j':('joy',P[2:4]),'a':('anger',P[4:7]),'s':('serious',P[7:])}; Ls=[]; W0=[0.];W1=[0.]; ui=0
for l,(emo,ph) in G.items():
    a,b=seg[l]; t=', '.join(ph); R_=mf(tts(t)); U_=mf(y[int(a*16000):int(b*16000)]); sc,path=dtw(U_,R_); m={}; [m.setdefault(j,i_) for i_,j in path]
    # reference letter times: from silence-free runs of the reference voice, letters spread by weight inside every phrase
    x=tts(t); e=np.convolve(abs(x),np.ones(480)/480,'same')[::160]; q=e<e.max()*.03; runs=[];st=0;c=0
    gaps=[];g0=None
    for ii,v in enumerate(q):
        if v and g0 is None:g0=ii
        if not v and g0 is not None: gaps.append((ii-g0,g0,ii)); g0=None
    nb=len(re.findall(',',t)); gaps=sorted(sorted(gaps)[-nb:],key=lambda z:z[1]); parts=[z.strip() for z in t.split(',')]
    ed=[0]+[v for g in gaps for v in g[1:]]+[len(e)]; rr=[(ed[2*z],ed[2*z+1]) for z in range(len(parts))]
    vis=[]; f=lambda z: float(np.interp(z,sorted(m),[m[w] for w in sorted(m)]))/max(len(U_)-1,1)*(b-a)+a
    pr=[]
    for (r0,r1),p in zip(rr,parts):
        c=[ch for ch in p if ch.isalpha()]; w=np.array([W(z) for z in c]); cs=r0+np.r_[0,np.cumsum(w)]/w.sum()*(r1-r0)
        t_=[f(min(z,len(R_)-1)) for z in cs]; pr.append((t_[0],t_[-1],p)); vis+=[[round(p0,3),round(max(q0,p0+.03),3),V.get(z,'C')] for z,p0,q0 in zip(c,t_[:-1],t_[1:]) if W(z)>0]
    Ls.append(dict(emo=emo,vis=vis,runs=[[round(p0,2),round(p1,2),p] for p0,p1,p in pr],start=round(a,3),end=round(b,3)))
    # phrase starts/ends map new time -> timing the gestures were written for
    joined=' '.join(ph); idx=0
    for p in ph:
        kk=p.count(',')+1; p0,p1=pr[idx][0],pr[idx+kk-1][1]; idx+=kk; W0+=[p0,p1]; W1+=[R[ui][0]+PAD,R[ui][1]+PAD]; ui+=1
dur=len(y)/16000; W0.append(dur);W1.append(18.18); e=np.sqrt(np.convolve(y**2,np.ones(530)/530,'same'))[::160]; e/=np.percentile(e,96)
for z in range(1,len(W0)): W0[z]=max(W0[z],W0[z-1]+.02)
json.dump(dict(dur=dur,lines=Ls,env=[round(float(v),3) for v in e],warp=[[round(float(v),3) for v in W0],W1]),open('an/speech_user.json','w'),ensure_ascii=False)
for L in Ls: print(L['emo'],L['runs'])
print(dur)
