import json,subprocess,numpy as np,onnxruntime as ort,soundfile as sf
V=json.load(open('nn/ko/config.json'))['vocab']; s=ort.InferenceSession('nn/ko/model.onnx'); print([i.name for i in s.get_inputs()])
L=lambda n:np.fromfile(f'nn/ko/voices/{n}.bin',np.float32).reshape(-1,1,256)
M={'A':(('am_michael',.6),('am_fenrir',.4)),'B':(('am_fenrir',.5),('am_onyx',.5)),'C':(('am_puck',.6),('am_liam',.4)),'D':(('bm_george',.45),('am_michael',.55)),'E':(('am_eric',.5),('am_puck',.5)),'F':(('am_echo',.5),('am_fenrir',.5))}
T=['Listen, my friend. I want to tell you a story, and I promise it will be worth your time.','When I was young, my father told me that a kind word is stronger than any sword.','So take a breath, look around, and remember who you are.']
for k,mix in M.items():
    st=sum(w*L(n) for n,w in mix); out=[]
    for t in T:
        p=subprocess.run(['espeak-ng','-q','--ipa','-v','en-us',t],capture_output=True,text=True).stdout.strip().replace('\n',', ').replace('ɝ','ɜɹ').replace('ɚ','əɹ').replace('ː','ː')
        ids=[V[c] for c in p if c in V]; a=s.run(None,{'input_ids':np.array([[0,*ids,0]],np.int64),'style':st[len(ids)].astype(np.float32),'speed':np.array([.92],np.float32)})[0].ravel(); out+=[a,np.zeros(5000,np.float32)]
    y=np.concatenate(out); sf.write(f'nn/ref/{k}.wav',y,24000); print(k,len(y)/24000)
