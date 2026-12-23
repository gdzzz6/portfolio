import subprocess,numpy as np,json,re
from scipy.io import wavfile
from scipy.signal import resample_poly
L=[('neutral','Здравствуйте. Я расскажу вам одну историю.',95,96,100,.35),
('joy','Я вырос высоко в горах. Там каждое утро начиналось с песни и смеха!',108,118,105,.45),
('anger','Но однажды пришли те, кто хотел всё это отнять! Нет! Мы не отступили!',104,92,130,.55),
('serious','С тех пор я знаю: пока мы помним, кто мы, нас не сломить.',88,86,100,.6)]
SR=48000; out=[np.zeros(int(.7*SR))]; T=.7; info=[]
V={'а':'A','я':'A','о':'O','ё':'O','у':'U','ю':'U','э':'E','е':'E','и':'I','ы':'I','м':'M','б':'M','п':'M','ф':'F','в':'F'}
W=lambda c: 1.7 if c in 'аяоёуюэеиы' else (.0 if c in 'ьъ' else .8)
for emo,t,r,p,vol,gap in L:
    subprocess.run(['RHVoice-test','-p','aleksandr','-r',str(r),'-t',str(p),'-v',str(vol),'-o','an/t.wav'],input=t.encode(),check=True)
    sr,x=wavfile.read('an/t.wav'); x=x.astype(float)/32768; x=resample_poly(x,SR,sr)
    h=SR//100; e=np.sqrt(np.convolve(x**2,np.ones(h*2)/(h*2),'same'))[::h]; on=e>e.max()*.035
    i0=np.argmax(on); i1=len(on)-np.argmax(on[::-1]); x=x[i0*h:i1*h]; on=on[i0:i1]
    # speech runs separated by pauses >= 110 ms
    runs=[];s=0;k=0
    while k<len(on):
        if not on[k]:
            j=k
            while j<len(on) and not on[j]: j+=1
            if j-k>=11: runs.append((s,k)); s=j
            k=j
        else: k+=1
    runs.append((s,len(on)))
    ph=[q.strip() for q in re.split(r'[.,!:]+',t.lower()) if q.strip()]
    # map phrases to runs: merge the shortest pauses until the counts agree
    while len(runs)>len(ph):
        g=[runs[i+1][0]-runs[i][1] for i in range(len(runs)-1)]; i=int(np.argmin(g)); runs[i:i+2]=[(runs[i][0],runs[i+1][1])]
    if len(runs)<len(ph): ph=[' '.join(ph)] if len(runs)==1 else ph[:len(runs)-1]+[' '.join(ph[len(runs)-1:])]
    vis=[]
    for (a,b),q in zip(runs,ph):
        c=[ch for ch in q if ch.isalpha()]; w=np.array([W(z) for z in c]); cs=np.r_[0,np.cumsum(w)]/w.sum()*(b-a)/100
        for z,u,v in zip(c,cs[:-1],cs[1:]): 
            if v>u: vis.append([round(T+a/100+u,3),round(T+a/100+v,3),V.get(z,'C')])
    d=len(x)/SR; info.append(dict(emo=emo,text=t,start=round(T,3),end=round(T+d,3),runs=[[round(T+a/100,2),round(T+b/100,2),q] for (a,b),q in zip(runs,ph)],vis=vis))
    out+= [x*(.8/np.abs(x).max())*{'neutral':.8,'joy':.92,'anger':1,'serious':.82}[emo],np.zeros(int(gap*SR))]; T+=d+int(gap*SR)/SR
out.append(np.zeros(int(.9*SR))); T+=.9
y=np.concatenate(out)
env=np.sqrt(np.convolve(y**2,np.ones(1600)/1600,'same'))[::SR//100]; env/=np.percentile(env,97)
wavfile.write('an/voice_raw.wav',SR,(y*32767).astype('int16'))
json.dump(dict(dur=T,lines=info,env=[round(float(v),3) for v in env]),open('an/speech.json','w'),ensure_ascii=False)
for i in info: print(i['emo'],i['start'],i['end'],i['runs'])
print('dur',T)
