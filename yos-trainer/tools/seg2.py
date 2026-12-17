import sys, json, glob, os
import numpy as np
from PIL import Image
def analyze(path):
    im=np.array(Image.open(path).convert('L')); H,W=im.shape
    ink=im<185
    y0,y1=int(H*.09),int(H*.875)
    body=ink[y0:y1]
    mid=body[:,int(W*.4):int(W*.6)]
    # divider: column with most ink
    d=int(W*.4)+int(mid.sum(0).argmax())
    res=[]
    for xa,xb in [(int(W*.06),d-6),(d+6,int(W*.95))]:
        reg=body[:,xa:xb]; cs=reg.sum(0)
        xs=np.where(cs>6)[0]
        if not len(xs): res.append(dict(x=[xa,xb],nx=xa,starts=[])); continue
        x0=xs[0]
        strip=reg[:,x0:x0+18].sum(1)>0
        starts=[]; y=0; n=len(strip)
        while y<n:
            if strip[y]:
                s=y
                while y<n and strip[y]: y+=1
                if y-s>=8: starts.append(s+y0)
                y+=20
            else: y+=1
        res.append(dict(x=[xa,xb],nx=int(xa+x0),starts=starts))
    return dict(W=W,H=H,d=d,cols=res)
out={os.path.basename(p):analyze(p) for p in sorted(glob.glob(sys.argv[1]))}
json.dump(out,open(sys.argv[2],'w'))
for k,v in out.items(): print(k,v['d'],[(c['nx'],c['starts']) for c in v['cols']])
