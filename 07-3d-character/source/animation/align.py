import numpy as np,subprocess,json
from scipy.io import wavfile
from scipy.signal import resample_poly
from scipy.fft import dct
PAD=.5; SR=48000
R=[(.09,.50),(1.36,2.81),(3.11,4.32),(4.78,7.04),(7.44,10.42),(10.77,11.02),(11.35,12.14),(12.45,14.18),(14.87,15.44),(15.71,16.47)]
P=['здравствуйте','я расскажу вам одну историю','я вырос высоко в горах','там каждое утро начиналось с песни и смеха','но однажды пришли те, кто хотел всё это отнять','нет','мы не отступили','с тех пор я знаю, пока мы помним','кто мы','нас не сломить']
E=['neutral']*2+['joy']*2+['anger']*3+['serious']*3
def mf(x,sr=16000):
    n=400;h=160; f=np.array([x[i:i+n]*np.hanning(n) for i in range(0,len(x)-n,h)]); S=abs(np.fft.rfft(f,512))**2
    m=lambda q:2595*np.log10(1+q/700); pts=700*(10**(np.linspace(m(80),m(7600),28)/2595)-1); b=np.fft.rfftfreq(512,1/sr); fb=np.array([np.clip(np.minimum((b-a)/(c-a),(d-b)/(d-c)),0,None) for a,c,d in zip(pts,pts[1:],pts[2:])])
    c=dct(np.log(S@fb.T+1e-9),axis=1,norm='ortho')[:,1:13]; return (c-c.mean(0))/(c.std(0)+1e-6)
sr,u=wavfile.read('an/user.wav'); u=resample_poly(u.astype(float)/32768,1,3)
def tts(t,p='aleksandr'):
    subprocess.run(['RHVoice-test','-p',p,'-o','an/t.wav'],input=t.encode(),check=True); s,x=wavfile.read('an/t.wav'); x=resample_poly(x.astype(float)/32768,2,3); e=np.convolve(abs(x),np.ones(320)/320,'same'); k=np.where(e>e.max()*.03)[0]; return x[k[0]:k[-1]]
def dtw(A,B):
    D=np.linalg.norm(A[:,None]-B[None],axis=2); n,m=D.shape; C=np.full((n+1,m+1),np.inf); C[0,0]=0
    for i in range(1,n+1):
        for j in range(1,m+1): C[i,j]=D[i-1,j-1]+min(C[i-1,j-1],C[i-1,j]+.5,C[i,j-1]+.5)
    i,j=n,m; path=[]
    while i>0 and j>0:
        path.append((i-1,j-1)); k=np.argmin([C[i-1,j-1],C[i-1,j],C[i,j-1]]); i,j=(i-1,j-1) if k==0 else (i-1,j) if k==1 else (i,j-1)
    return C[n,m]/(n+m),path[::-1]
V={'а':'A','я':'A','о':'O','ё':'O','у':'U','ю':'U','э':'E','е':'E','и':'I','ы':'I','м':'M','б':'M','п':'M','ф':'F','в':'F'}
W=lambda c: 1.7 if c in 'аяоёуюэеиы' else (.0 if c in 'ьъ' else .8)
T=[mf(tts(p)) for p in P]; U=[mf(u[int(a*16000):int(b*16000)]) for a,b in R]
rank=[]; lines={}
for i,(a,b) in enumerate(R):
    sc=[dtw(U[i],t)[0] if .45<len(U[i])/len(t)<1.9 else 9 for t in T]; rank.append((i,int(np.argmin(sc)),round(sc[i],2),round(sorted(sc)[1],2)))
    _,path=dtw(U[i],T[i]); m={}; [m.setdefault(j,i_) for i_,j in path]
    c=[ch for ch in P[i] if ch.isalpha()]; w=np.array([W(z) for z in c]); cs=np.r_[0,np.cumsum(w)]/w.sum()*(len(T[i])-1)
    t=np.interp(cs,sorted(m),[m[k] for k in sorted(m)])/max(len(U[i])-1,1)*(b-a)+a+PAD
    L=lines.setdefault(E[i],dict(emo=E[i],vis=[],runs=[])); L['runs'].append([round(a+PAD,2),round(b+PAD,2),P[i]])
    L['vis']+=[[round(float(p),3),round(float(max(q,p+.02)),3),V.get(z,'C')] for z,p,q in zip(c,t[:-1],t[1:]) if W(z)>0]
print('run, best phrase, score, second:',rank)
Ls=list(lines.values())
for l in Ls: l['start'],l['end']=l['runs'][0][0],l['runs'][-1][1]
dur=16.68+PAD+1.0; y=np.r_[np.zeros(int(PAD*16000)),u,np.zeros(16000)]; e=np.sqrt(np.convolve(y**2,np.ones(530)/530,'same'))[::160]; e/=np.percentile(e,96)
json.dump(dict(dur=dur,lines=Ls,env=[round(float(v),3) for v in e]),open('an/speech_user.json','w'),ensure_ascii=False); print('dur',dur)
