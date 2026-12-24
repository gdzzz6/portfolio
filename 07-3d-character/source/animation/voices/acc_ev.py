import sys,glob,torch,torchaudio as ta,soundfile as sf,numpy as np,logging,parselmouth
logging.disable(50); torch.set_num_threads(4)
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
n='jonatasgrosman/wav2vec2-large-xlsr-53-russian'; P=Wav2Vec2Processor.from_pretrained(n); M=Wav2Vec2ForCTC.from_pretrained(n).eval(); V=P.tokenizer.get_vocab()
g={}; s=open('nn/gop.py').read(); exec(s[s.index('R=dict'):s.index('def score')])
def feat(p):
    x,sr=sf.read(p,dtype='float32'); x=x if x.ndim==1 else x[:,0]; y=ta.functional.resample(torch.tensor(x),sr,16000); r=R[p.split('_')[-1][0]]
    with torch.no_grad(): o=M(P(y.numpy(),sampling_rate=16000,return_tensors='pt').input_values,output_hidden_states=True)
    lp=o.logits.log_softmax(-1); ids=[V['|'] if c==' ' else V[c] for c in r]; al,sc=ta.functional.forced_align(lp,torch.tensor([ids]),blank=P.tokenizer.pad_token_id); sp=ta.functional.merge_tokens(al[0],sc[0].exp(),blank=P.tokenizer.pad_token_id)
    H=torch.stack([o.hidden_states[k][0] for k in(8,11,14)]); H=H-H.mean(1,keepdim=True); c=np.array([(z.start+z.end)/2 for z in sp]); F=torch.stack([H[:,max(0,int(q)-1):int(q)+2].mean(1) for q in c],1); F=F/F.norm(dim=-1,keepdim=True)
    S=parselmouth.Sound(y.numpy().astype(float),16000).to_pitch(.02,60,330); f=np.array([S.get_value_at_time((q+.5)*.02) for q in c]); f=np.log2(f/np.nanmedian(f)); d=np.diff(c); return F,f,np.log(d/np.median(d)+.05)
N={k:[feat(f'nn/nat/{v}_{k}.wav') for v in('dmitri','ruslan','denis')] for k in 'ja'}
def cmp(a,L):
    r=[]
    for b in L:
        ok=~np.isnan(a[1])&~np.isnan(b[1]); r.append([float((a[0]*b[0]).sum(-1).mean()),np.corrcoef(a[1][ok],b[1][ok])[0,1],np.corrcoef(a[2],b[2])[0,1]])
    return np.mean(r,0)
print('native baseline',np.mean([cmp(N[k][i],[N[k][j] for j in range(3) if j!=i]) for k in 'ja' for i in range(3)],0).round(3))
G={}
for p in sorted(sum([glob.glob(q) for q in sys.argv[1:]],[])): G.setdefault(p[:-6],[]).append(cmp(feat(p),N[p.split('_')[-1][0]]))
for k,v in sorted(G.items(),key=lambda z:-np.mean(z[1],0)[0]): print(k,'sound %.3f  melody %.2f  rhythm %.2f'%tuple(np.mean(v,0)),flush=True)
