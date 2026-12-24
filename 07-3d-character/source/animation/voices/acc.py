import sys,time,torch,torchaudio as ta,logging,copy
logging.disable(50); torch.set_num_threads(2)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS,Conditionals
src=open('nn/tts.py').read(); exec(src[src.index("S='"):src.index("m=Chat")])
m=ChatterboxMultilingualTTS.from_local('nn/ml','cpu')
def cond(p): m.prepare_conditionals(p,exaggeration=.5); return m.conds
A=cond('nn/ref/A.wav')
C={'v1':(A,A,.0),'v2dm':(cond('nn/ref/ru_dmitri.wav'),A,.35),'v2rs':(cond('nn/ref/ru_ruslan.wav'),A,.35),'v2me':(cond('nn/src_slow.wav'),A,.35),'v3dm':(cond('nn/ref/ru_dmitri.wav'),A,.0)}
for k in sys.argv[1:]:
    a,b,cfg=C[k]
    for n,t,e in L[1:3]:
        m.conds=Conditionals(copy.deepcopy(a.t3),b.gen); torch.manual_seed(11); w=m.generate(t,'ru',exaggeration=e,cfg_weight=cfg,temperature=.7); ta.save(f'nn/acc/{k}_{n}.wav',w,m.sr); print(k,n,round(w.shape[-1]/m.sr,1),flush=True)
