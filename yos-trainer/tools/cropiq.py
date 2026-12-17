import json, os, sys
import numpy as np
from PIL import Image
from iqspec import SPEC
out='crops_l'; os.makedirs(out, exist_ok=True)
BOTTOM=1100
def lv(a):
    a=a.astype(np.float32); a=np.clip((a-50)*255/(238-50),0,255)
    a=255*(a/255)**1.3
    return a.astype(np.uint8)
meta=[]
for ci_,(name,pages,key) in enumerate(SPEC):
    q=0
    for p,cols in pages.items():
        im=np.array(Image.open(f'/home/claude/src_pdf/iqhi/q-{p:03d}.png').convert('L'))
        H,W=im.shape; d=439 if p%2 else 471
        a=lv(im)
        if p%2: a[1108:,W-140:]=255
        else: a[1095:,:160]=255; a[1105:,180:760]=255
        for c in (0,1):
            xa,xb=(45,d-8) if c==0 else (d+8,W-40)
            reg=a[:,xa:xb]; rowink=(reg<200).sum(1)>1
            items=cols.get(c,[])
            segs=[]
            plain=[s for s in items if not isinstance(s,tuple)]
            for i,s in enumerate(items):
                if isinstance(s,tuple): segs.append(s); continue
                nxt=[t for t in plain if t>s]
                segs.append((s, nxt[0]-14 if nxt else (1140 if p%2 else 1118), None))
            for (y0,y1,qq) in segs:
                if qq is None: q+=1; qq=q
                else: q=qq
                top=max(y0-12, (130 if c==1 else 118) if p%2 else 106)
                sub=reg[top:y1-6]
                ink=sub<200
                rows=np.where(ink.sum(1)>1)[0]; colsx=np.where(ink.sum(0)>1)[0]
                if not len(rows): print('empty',name,p,c,y0); continue
                ya_,xa_=max(rows[0]-8,0),max(colsx[0]-8,0)
                crop=sub[ya_:rows[-1]+9, xa_:colsx[-1]+9]
                box=[xa+xa_, top+ya_, xa+xa_+crop.shape[1], top+ya_+crop.shape[0]]
                fn=f'l{ci_:02d}_{qq:02d}.png'
                Image.fromarray(crop).save(f'{out}/{fn}')
                meta.append(dict(file=fn, page=p, box=[int(v) for v in box], chap=ci_, chapter=name, q=qq, a='ABCDE'.index(key[qq-1]), h=int(crop.shape[0]), w=int(crop.shape[1])))
json.dump(meta,open(f'{out}/meta.json','w'),ensure_ascii=False)
print(len(meta))
