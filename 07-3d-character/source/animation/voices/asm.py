import numpy as np,soundfile as sf,json,pedalboard as pb,pyloudnorm as pl
from scipy.signal import resample_poly
N={'B':'1_nizkii_spokoinyi','E':'2_yasnyi_otkrytyi','A':'3_teplyi_dushevnyi','D':'4_vyrazitelnyi'}; SR=48000; m=pl.Meter(SR)
for k,n in N.items():
    out=[np.zeros(int(.6*SR))]; T=.6; seg={}
    for l,gap,g in(('n',.55,0),('j',.6,.5),('a',.75,1.2),('s',1.1,-.3)):
        x,s=sf.read(f'nn/tts/{k}_{l}.wav'); x=resample_poly(x,SR//s,1); e=np.convolve(abs(x),np.ones(960)/960,'same'); w=np.where(e>e.max()*.025)[0]; a,b=max(0,w[0]-1900),min(len(x),w[-1]+4800); x=x[a:b]; f=480; x[:f]*=np.linspace(0,1,f); x[-2*f:]*=np.linspace(1,0,2*f)
        x*=10**((-19+g-m.integrated_loudness(x))/20); seg[l]=[T,T+len(x)/SR]; out+=[x,np.zeros(int(gap*SR))]; T+=len(x)/SR+int(gap*SR)/SR
    y=np.concatenate(out); y=pb.Pedalboard([pb.HighpassFilter(60),pb.PeakFilter(140,1.2,.9),pb.PeakFilter(3500,1.0,1.0)])(y.astype('float32')[None],SR)[0]; y=y*10**((-18-m.integrated_loudness(y))/20); y=pb.Pedalboard([pb.Compressor(threshold_db=-9,ratio=5,attack_ms=1.5,release_ms=90)])(y.astype('float32')[None],SR)[0]; y*=min(10**((-18-m.integrated_loudness(y))/20),.95/abs(y).max())
    sf.write(f'out/new/golos_{n}.wav',np.c_[y,y],SR,subtype='PCM_16'); json.dump(seg,open(f'an/seg_{k}.json','w')); print(n,round(len(y)/SR,2),{a:[round(v,2) for v in b] for a,b in seg.items()},'LUFS',round(m.integrated_loudness(y),1))
