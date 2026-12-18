"""Step 3: python3 ev.py $WORK/p_8_8_16.pkl [compare.png] - scores the fitted model against the video."""
import numpy as np, pickle, sys, os
WK=os.environ.get('WORK','/tmp/wfit')
from scipy.ndimage import gaussian_filter
from PIL import Image
P=653;S0=100
A=np.load(WK+'/f30.npy')[S0:S0+P].astype(np.float32)
bg=np.load(WK+'/bg30.npy')
p=pickle.load(open(sys.argv[1],'rb'))
K,NT2,NX1=p['o'].shape; NT=(NT2-1)//2; NX=NX1-1
H,X=180,320
xs=np.linspace(0,1,X); ys=np.arange(H)[:,None]
XB=np.stack([np.cos(np.pi*k*xs) for k in range(NX+1)],0)
def tb(t):
    k=np.arange(1,NT+1); t=np.atleast_1d(t)
    return np.concatenate([np.ones((len(t),1)),np.cos(2*np.pi*t[:,None]*k),np.sin(2*np.pi*t[:,None]*k)],1)
def render(t):
    TB=tb(t); c=(TB@p['c']@XB)[0]; tr=np.ones((H,X))
    for k in range(K):
        y=c+(TB@p['o'][k]@XB)[0]; a=1/(1+np.exp(-(TB@p['a'][k]@XB)[0])); w=np.exp(p['w'][k])
        tr*=1-a[None]*np.exp(-0.5*((ys-y[None])/w)**2)
    al=1-tr; return bg*(1-al)+255*al, al
def ssimmap(a,b):
    C1=(0.01*255)**2;C2=(0.03*255)**2;g=lambda z:gaussian_filter(z,1.5)
    ma,mb=g(a),g(b);va=g(a*a)-ma*ma;vb=g(b*b)-mb*mb;cab=g(a*b)-ma*mb
    return ((2*ma*mb+C1)*(2*cab+C2))/((ma*ma+mb*mb+C1)*(va+vb+C2))
sf=[];sb=[];cr=[];crb=[]
idx=range(3,P,15)
for i in idx:
    M,al=render(i/P); Sm=ssimmap(A[i],M)
    wa=A[i]-bg; band=gaussian_filter((wa>12).astype(float),6)>0.02
    sf.append(Sm.mean()); sb.append(Sm[band].mean())
    cr.append(np.corrcoef(wa.ravel(),(M-bg).ravel())[0,1])
    crb.append(np.corrcoef(gaussian_filter(wa,2).ravel(),gaussian_filter(M-bg,2).ravel())[0,1])
print('SSIM full %.3f | SSIM wave-band %.3f | corr %.3f | corr(blur2) %.3f'%(np.mean(sf),np.mean(sb),np.mean(cr),np.mean(crb)))
if len(sys.argv)>2:
    rows=[]
    for i in [50,250,450]:
        M,_=render(i/P); rows+= [A[i],M]
    Image.fromarray(np.clip(np.concatenate(rows,0),0,255).astype(np.uint8)).resize((640,360*6//1)).save(sys.argv[2])
