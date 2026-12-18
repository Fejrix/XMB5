"""Step 1: python3 prep.py <noir_wave.mp4>  -> $WORK/f30.npy (46 s, 320x180 grey, 30 fps) and $WORK/c30.npy (rough wave centre line)."""
import numpy as np, subprocess, sys, os
from scipy.ndimage import gaussian_filter
W=os.environ.get('WORK','/tmp/wfit'); os.makedirs(W,exist_ok=True)
raw=subprocess.run(['ffmpeg','-loglevel','error','-t','46','-i',sys.argv[1],'-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
A=np.frombuffer(raw,np.uint8).reshape(-1,180,320); np.save(W+'/f30.npy',A)
F=A.astype(np.float32); bg=np.percentile(F[::5],10,axis=0)
Ws=gaussian_filter(np.clip(F-bg,0,None),(0,3,3)); ys=np.arange(180)[None,:,None]
np.save(W+'/c30.npy',(Ws*ys).sum(1)/(Ws.sum(1)+1e-3))
def cc(x,y): x=x.ravel()-x.mean(); y=y.ravel()-y.mean(); return (x@y)/np.sqrt((x@x)*(y@y))
best=max(range(600,700),key=lambda L: np.mean([cc(F[i],F[i+L]) for i in range(0,len(F)-L,40)]))
print('loop length in frames:',best,'(fit.py expects 653)')
