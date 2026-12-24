import numpy as np, pedalboard as pb, pyloudnorm as pl, parselmouth
from pedalboard import time_stretch
from scipy.io import wavfile
from scipy.signal import resample_poly,sosfiltfilt,butter
from fractions import Fraction
sr,x=wavfile.read('an/src.wav'); x=sosfiltfilt(butter(2,55,'hp',fs=sr,output='sos'),x.astype(float)); f=240; x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
x=np.r_[np.zeros(int(.5*sr)),x,np.zeros(sr)]; SR=48000
def tape(p):  # play the tape at speed p: pitch and timbre move together, nothing is synthesised
    fr=Fraction(p).limit_denominator(400); y=resample_poly(x,2*fr.denominator,fr.numerator,window=('kaiser',12)); return y
def st(y,speed,semi=0,form=True): return time_stretch(y.astype('float32')[None],SR,stretch_factor=speed,pitch_shift_in_semitones=semi,high_quality=True,transient_mode='smooth',transient_detector='soft',preserve_formants=form)[0].astype(float)
S=.9375
V={
 '1_rasskazchik':(tape(S),S,[(130,1.8,.9),(320,-1.2,1.1),(3200,1.8,1.0),(8500,1.5,.7)]),
 '2_molodoi_energichnyi':(tape(1.0375),1.0375,[(150,1.0,.9),(300,-1.5,1.1),(3800,2.4,1.0),(9000,2.0,.7)]),
 '3_teplyi_glubokii':(st(tape(.89),S/.89),S,[(115,2.2,.9),(280,-1.5,1.1),(2800,2.2,1.0),(8000,2.2,.7)]),
 '4_drugoi_tembr':(st(tape(.90),S/.90,1.6),S,[(140,1.5,.9),(450,-2.0,1.0),(2600,2.6,1.1),(8500,2.0,.7)]),
}
m=pl.Meter(SR)
def an(y,s):
    snd=parselmouth.Sound(y,s); p=snd.to_pitch(None,60,300).selected_array['frequency']; p=p[p>0]; h=snd.to_harmonicity(minimum_pitch=60).values; h=h[h>-100]
    pp=parselmouth.praat.call(snd,'To PointProcess (periodic, cc)',60,300); j=parselmouth.praat.call(pp,'Get jitter (local)',0,0,.0001,.02,1.3)
    fm=snd.to_formant_burg(maximum_formant=5000); F=[np.nanmedian([fm.get_value_at_time(k,t) for t in np.arange(1,snd.duration-1,.03)]) for k in(2,3)]
    return f'f0 {np.median(p):.0f} HNR {np.median(h):.1f} jitter {j*100:.2f}% F2 {F[0]:.0f} F3 {F[1]:.0f}'
print('src',an(x,sr))
for n,(y,s,eq) in V.items():
    b=pb.Pedalboard([pb.HighpassFilter(55)]+[pb.PeakFilter(f_,g,q) for f_,g,q in eq[:3]]+[pb.HighShelfFilter(*eq[3])]+[pb.Compressor(threshold_db=-20,ratio=1.8,attack_ms=12,release_ms=180)])
    z=b(y.astype('float32')[None],SR)[0].astype(float); z*=.84/abs(z).max()
    n0=int(round((18.183/s)*SR)); z=z[:n0]; z=np.r_[z,np.zeros(max(0,n0-len(z)))]
    wavfile.write(f'out/voices/golos_{n}.wav',SR,(np.c_[z,z].clip(-1,1)*32767).astype('int16')); print(n,an(z,SR),'dur',round(len(z)/SR,2),'LUFS',round(m.integrated_loudness(z),1),'peak',round(abs(z).max(),2))
