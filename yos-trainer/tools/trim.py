import json, sys, os
import numpy as np
from PIL import Image
def maxrun(row):
    r=np.diff(np.concatenate(([0],row.astype(np.int8),[0])))
    s=np.where(r==1)[0]; e=np.where(r==-1)[0]
    return (e-s).max() if len(s) else 0
d=sys.argv[1]; meta=json.load(open(d+'/meta.json')); n=0
for m in meta:
    p=d+'/'+m['file']; a=np.array(Image.open(p)); ink=a<128
    rows=np.where(ink.sum(1)>0)[0]
    bands=[]
    for r in rows:
        if bands and r-bands[-1][1]<=3: bands[-1][1]=r
        else: bands.append([r,r])
    changed=False
    while len(bands)>2:
        b0,b1=bands[-1]
        lt=(a[b0:b1+1]<235)
        cols=np.where(lt.sum(0)>0)[0]; ext=cols[-1]-cols[0]+1
        cov=(lt.sum(0)>0).sum()/ext
        zig = b1-b0<24 and ext>0.45*a.shape[1] and cov>0.75
        grid = any(maxrun(a[y]<170)>90 for y in range(b0,b1+1)) and b1-b0<60
        if zig or grid:
            bands.pop(); changed=True
        else: break
    if changed:
        y1=bands[-1][1]+9; a=a[:y1]
        cols=np.where((a<128).sum(0)>0)[0]; cx0=max(cols[0]-8,0); a=a[:,cx0:cols[-1]+9]
        bx=m['box']; m['box']=[int(bx[0]+cx0), int(bx[1]), int(bx[0]+cx0+a.shape[1]), int(bx[1]+a.shape[0])]
        Image.fromarray(a).save(p); m['h'],m['w']=int(a.shape[0]),int(a.shape[1]); n+=1
json.dump(meta,open(d+'/meta.json','w')); print('trimmed',n)
