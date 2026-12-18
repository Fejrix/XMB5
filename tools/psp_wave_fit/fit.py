"""Step 2: python3 fit.py NT NX K ITERS [STEP] [START.pkl] [fine]  (used: 4 4 8 150 12, then 6 6 12 1200 8, then 1300 fine,
then padded to 8 8 16 and 1000 fine with LR=0.01). Fits K light strands to one loop of the video; needs jax."""
import numpy as np, jax, jax.numpy as jnp, pickle, sys, time, os
WK=os.environ.get('WORK','/tmp/wfit')
from jax.scipy.signal import convolve2d
jax.config.update('jax_enable_x64',False)
P=653; S0=100
A=np.load(WK+'/f30.npy')[S0:S0+P].astype(np.float32)
bg=np.percentile(A,10,axis=0).astype(np.float32)
np.save(WK+'/bg30.npy',bg)
H,X=180,320
NT,NX=int(sys.argv[1]),int(sys.argv[2]); K=int(sys.argv[3]); iters=int(sys.argv[4])
step=int(sys.argv[5]) if len(sys.argv)>5 else 6
tid=np.arange(0,P,step); tgt=jnp.array(A[tid]); tph=jnp.array(tid/P,jnp.float32)
xs=jnp.linspace(0,1,X); ys=jnp.arange(H,dtype=jnp.float32)[:,None]
def tb(t):  # time basis (Tn, 2NT+1)
    k=jnp.arange(1,NT+1)
    return jnp.concatenate([jnp.ones((t.shape[0],1)),jnp.cos(2*jnp.pi*t[:,None]*k),jnp.sin(2*jnp.pi*t[:,None]*k)],1)
XB=jnp.stack([jnp.cos(jnp.pi*k*xs) for k in range(NX+1)],0)  # (NX+1,X)
def field(C,TB): return TB@C@XB   # C:(2NT+1,NX+1) -> (Tn,X)
def render(p,TB,with_bg=True):
    c=field(p['c'],TB)                      # (Tn,X)
    trans=jnp.ones((TB.shape[0],H,X))
    for k in range(K):
        y=c+field(p['o'][k],TB)
        a=jax.nn.sigmoid(field(p['a'][k],TB))
        w=jnp.exp(p['w'][k])
        al=a[:,None,:]*jnp.exp(-0.5*((ys[None]-y[:,None,:])/w)**2)
        trans=trans*(1-al)
    alpha=1-trans
    return (bg*(1-alpha)+255*alpha) if with_bg else alpha
def blur(I,s):
    if s<=0: return I
    r=int(3*s); g=jnp.exp(-0.5*(jnp.arange(-r,r+1)/s)**2); g=g/g.sum()
    I=jax.vmap(lambda im: jax.vmap(lambda row: jnp.convolve(row,g,mode='same'))(im))(I)
    I=jax.vmap(lambda im: jax.vmap(lambda col: jnp.convolve(col,g,mode='same'),in_axes=1,out_axes=1)(im))(I)
    return I
TB=tb(tph)
def loss(p,s):
    M=render(p,TB); return jnp.mean((blur(M,s)-blur(tgt,s))**2)
# init
rng=np.random.default_rng(0)
cy=np.load(WK+'/c30.npy')[S0:S0+P]
p={'c':np.zeros((2*NT+1,NX+1),np.float32),'o':np.zeros((K,2*NT+1,NX+1),np.float32),
   'a':np.zeros((K,2*NT+1,NX+1),np.float32),'w':np.zeros(K,np.float32)}
# init c from 10fps data least squares at phase
B=np.array(tb(jnp.array(np.arange(P)/P,jnp.float32)))
Xb=np.array(XB)
# solve c ~ B C Xb
C=np.linalg.lstsq(B,cy,rcond=None)[0]@np.linalg.pinv(Xb)
p['c']=C.astype(np.float32)
for k in range(K):
    p['o'][k,0,0]=(k-(K-1)/2)*30/K
    p['a'][k,0,0]=-1.5
    p['w'][k]=np.log([0.8,1.2,2.0,4.0,8.0,14.0][k%6])
if len(sys.argv)>6:
    p=pickle.load(open(sys.argv[6],'rb'))
p=jax.tree_util.tree_map(jnp.array,p)
g=jax.jit(jax.value_and_grad(loss),static_argnums=1)
m=jax.tree_util.tree_map(jnp.zeros_like,p); v=jax.tree_util.tree_map(jnp.zeros_like,p)
lr=float(__import__("os").environ.get("LR","0.02")); b1,b2=0.9,0.999
sched=[(0,iters)] if len(sys.argv)>7 else [(4,iters//3),(1.5,iters//3),(0,iters-2*(iters//3))]
it=0; t0=time.time()
for s,n in sched:
    for _ in range(n):
        it+=1
        L,gr=g(p,s)
        m=jax.tree_util.tree_map(lambda m,g:b1*m+(1-b1)*g,m,gr)
        v=jax.tree_util.tree_map(lambda v,g:b2*v+(1-b2)*g*g,v,gr)
        p=jax.tree_util.tree_map(lambda p,m,v:p-lr*(m/(1-b1**it))/(jnp.sqrt(v/(1-b2**it))+1e-8),p,m,v)
        if it%50==0: print(it,s,float(L),round(time.time()-t0),flush=True)
pickle.dump(jax.tree_util.tree_map(np.array,p),open(WK+'/p_%d_%d_%d.pkl'%(NT,NX,K),'wb'))
