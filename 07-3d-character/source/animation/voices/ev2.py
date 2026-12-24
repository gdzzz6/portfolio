import glob,torch,torchaudio as ta,re,difflib,logging,soundfile as sf,numpy as np,parselmouth
logging.disable(50)
from transformers import pipeline
asr=pipeline('automatic-speech-recognition','openai/whisper-small',device='cpu')
R=dict(n='здравствуйте я расскажу вам одну историю',j='я вырос высоко в горах там каждое утро начиналось с песни и смеха',a='но однажды пришли те кто хотел все это отнять нет мы не отступили',s='с тех пор я знаю пока мы помним кто мы нас не сломить')
import sys
for p in sorted(glob.glob(sys.argv[1])):
    x,s=sf.read(p,dtype='float32'); y=ta.functional.resample(torch.tensor(x),s,16000).numpy(); t=asr(y,generate_kwargs=dict(language='russian',task='transcribe'))['text']; q=re.sub('[^а-я ]','',t.lower().replace('ё','е')).strip()
    S=parselmouth.Sound(x.astype(float),s); f=S.to_pitch(None,60,320).selected_array['frequency']; f=f[f>0]; h=S.to_harmonicity(minimum_pitch=60).values; h=h[h>-100]; r=R[p.split('_')[-1][0]]
    print(p[7:-4],f'{difflib.SequenceMatcher(None,r,q,autojunk=False).ratio():.3f} dur {len(x)/s:.1f} f0 {np.median(f):.0f} HNR {np.median(h):.1f}',t,flush=True)
