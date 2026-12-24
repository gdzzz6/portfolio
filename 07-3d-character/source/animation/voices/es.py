import sys,torch,soundfile as sf,time,logging
logging.disable(50); torch.set_num_threads(2)
from f5_tts.infer.utils_infer import infer_process,load_model,load_vocoder
from f5_tts.model import DiT
T=dict(n='Здр+авствуйте! Я расскаж+у вам одн+у ист+орию.',j='Я в+ырос высок+о в гор+ах. Там к+аждое +утро начин+алось с п+есни и см+еха!',a='Но одн+ажды пришл+и те, кто хот+ел всё +это отн+ять! Нет! Мы не отступ+или!',s='С тех пор я зн+аю: пок+а мы п+омним, кто мы, нас не слом+ить.')
m=load_model(DiT,dict(dim=1024,depth=22,heads=16,ff_mult=2,text_dim=512,conv_layers=4),'nn/es/m.pt',vocab_file='nn/es/vocab.txt',device='cpu'); v=load_vocoder(is_local=True,local_path='nn/es',device='cpu')
sp=float(sys.argv[3]) if len(sys.argv)>3 else .9
for job in sys.argv[2].split(','):
    r,l=job.split(':'); t=time.time(); torch.manual_seed(5)
    w,sr,_=infer_process(f'nn/acc/v2rs_{r}.wav',T[r]+' ',T[l],m,v,nfe_step=32,cfg_strength=2.0,speed=sp,device='cpu',cross_fade_duration=.1); sf.write(f'nn/esout/{sys.argv[1]}_{l}.wav',w,sr); print(job,round(len(w)/sr,2),round(time.time()-t),'s',flush=True)
