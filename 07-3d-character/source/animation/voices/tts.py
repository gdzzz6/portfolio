import sys,time,torch,torchaudio as ta,logging,json
logging.disable(50); torch.set_num_threads(int(sys.argv[1]))
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
S='\u0301'
L=[('n',f'Здра{S}вствуйте! Я расскажу{S} вам одну{S} исто{S}рию.',.45),('j',f'Я вы{S}рос высоко{S} в гора{S}х. Там ка{S}ждое у{S}тро начина{S}лось с пе{S}сни и сме{S}ха!',.7),
('a',f'Но одна{S}жды пришли{S} те, кто хоте{S}л всё э{S}то отня{S}ть! Нет! Мы не отступи{S}ли!',.85),('s',f'С тех пор я зна{S}ю: пока{S} мы по{S}мним, кто мы, нас не сломи{S}ть.',.4)]
m=ChatterboxMultilingualTTS.from_local('nn/ml','cpu'); print('loaded',flush=True)
for k in sys.argv[2:]:
    for n,t,e in L:
        t0=time.time(); torch.manual_seed(11); w=m.generate(t,'ru',audio_prompt_path=f'nn/ref/{k}.wav',exaggeration=e,cfg_weight=.35,temperature=.7); ta.save(f'nn/tts/{k}_{n}.wav',w,m.sr); print(k,n,round(w.shape[-1]/m.sr,2),'took',round(time.time()-t0),flush=True)
