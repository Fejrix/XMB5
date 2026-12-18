"""Step 4: score what the PS5 draws. Dump the theme's keyframes first (see README) to $WORK/frames.json."""
import json,numpy as np,sys,os
WK=os.environ.get('WORK','/tmp/wfit'); HERE=os.path.dirname(os.path.abspath(__file__))
from scipy.ndimage import gaussian_filter
sys.argv=['x',WK+'/p_8_8_16.pkl']
exec(open(HERE+'/ev.py').read().split('sf=[];')[0])
J=json.load(open(WK+'/frames.json')); NK=48; sc=6
sw=J['sw']/sc; NS=len(J['S'][0]['p'])
def at(arr,t):
    u=t*NK; i0=int(u); fr=u-i0; return arr[i0]*(1-fr)+arr[i0+1]*fr
def drender(t):
    tr=np.ones((H,X))
    for S in J['S']:
        sg=S['s']/sc; h=max(8,round(S['s']*8))/sc
        for j,P in enumerate(S['p']):
            if max(P['o'])<0.003: continue
            yc=at(np.array(P['y']),t)/sc; r=np.deg2rad(at(np.array(P['r']),t)); o=at(np.array(P['o']),t)
            xc=j*sw; x0=int(max(0,xc-sw)); x1=int(min(X,xc+sw+1)); xx=np.arange(x0,x1)+0.0
            # rotated texture: local coords
            dx=xx[None,:]-xc; dy=ys-yc
            lx= np.cos(r)*dx+np.sin(r)*dy; ly=-np.sin(r)*dx+np.cos(r)*dy
            f=np.clip(1-np.abs(lx)/(sw+1/sc),0,1)*(np.abs(ly)<h/2)
            al=o*f*np.exp(-0.5*(ly/sg)**2)
            tr[:,x0:x1]*=1-al
    al=1-tr; return bg*(1-al)+255*al, al
#END
sf=[];sb=[];cr=[]
for i in range(3,P,15):
    M,_=drender(i/P); Sm=ssimmap(A[i],M); wa=A[i]-bg
    band=gaussian_filter((wa>12).astype(float),6)>0.02
    sf.append(Sm.mean()); sb.append(Sm[band].mean()); cr.append(np.corrcoef(wa.ravel(),(M-bg).ravel())[0,1])
print('JS keyframes: SSIM full %.3f | band %.3f | corr %.3f'%(np.mean(sf),np.mean(sb),np.mean(cr)))
from PIL import Image
rows=[]
for i in [50,250,450]:
    M,_=drender(i/P); rows+=[A[i],M]
Image.fromarray(np.clip(np.concatenate(rows,0),0,255).astype(np.uint8)).resize((640,2160)).save(WK+'/js_cmp.png')
