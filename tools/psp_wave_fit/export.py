"""python3 export.py $WORK/p_8_8_16.pkl -> theme/psp_noir_wave_model.json and theme/particles/psp_strand.png
(paste the JSON into XMB_PSP_NOIR in theme/theme.js and xmb_patch/xmb_extension.js)."""
import pickle, json, sys, os, numpy as np
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
p=pickle.load(open(sys.argv[1],'rb')); r=lambda a,n: np.round(np.asarray(a,float),n).tolist()
m={'period':653/30,'w':320,'h':180,'nt':(p['c'].shape[0]-1)//2,'nx':p['c'].shape[1]-1,'c':r(p['c'],3),'o':r(p['o'],3),'a':r(p['a'],3),'s':r(np.exp(p['w']),3)}
open(R+'/theme/psp_noir_wave_model.json','w').write(json.dumps(m,separators=(',',':')))
y=np.arange(128)+0.5; g=np.exp(-0.5*((y-64)/16)**2)[:,None]*np.clip(1-np.abs(y-64)/64,0,1)[None,:]
im=np.zeros((128,128,4),np.uint8); im[...,:3]=255; im[...,3]=np.round(g*255)
Image.fromarray(im,'RGBA').save(R+'/theme/particles/psp_strand.png')
