v/bin/python - <<'P'
import json,subprocess
N=561; ps=[]
for k in range(4):
    it=[dict(f=f,o=f'vf/{f:04d}.jpg') for f in range(k,N,4)]
    ps.append(subprocess.Popen(['timeout','1500','node','shoot.cjs',json.dumps(dict(w=1080,h=1350,items=it))]))
[p.wait() for p in ps]
P
ls vf | wc -l
