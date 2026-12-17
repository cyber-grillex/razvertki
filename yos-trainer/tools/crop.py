import json, sys, os
import numpy as np
from PIL import Image
pick=json.load(open(sys.argv[1])); src=sys.argv[2]; out=sys.argv[3]; prefix=sys.argv[4]
fix=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
os.makedirs(out, exist_ok=True)
def clean(a):
    a=a.astype(np.float32)
    a=np.clip((a-70)*255/(175-70),0,255)
    return a.astype(np.uint8)
meta=[]
for k in sorted(pick):
    im=np.array(Image.open(os.path.join(src,k)).convert('L'))
    H,W=im.shape
    c=clean(im)
    for ci,col in enumerate(pick[k]):
        if k in fix and str(ci) in fix[k]: col['starts']=fix[k][str(ci)]
        xa,xb=col['x']
        nx=col.get('nx')
        if ci==0: xb-=28; xa=max(nx-14,0) if nx is not None else xa+15
        else: xa+=6; xb=W-20
        reg=c[:,xa:xb]
        rowink=(reg<128).sum(1)>1
        st=col['starts']
        bounds=[]
        for y in st:
            yy=y
            # go up until a blank run of >=18px
            run=0
            while yy>130:
                if rowink[yy]: run=0
                else:
                    run+=1
                    if run>=18: break
                yy-=1
            bounds.append(yy+run//2 if run>=18 else y-10)
        def maxrun(row):
            r=np.diff(np.concatenate(([0],row.astype(np.int8),[0])))
            st_=np.where(r==1)[0]; en=np.where(r==-1)[0]
            return (en-st_).max() if len(st_) else 0
        dk=reg<170
        wide=[y for y in range(reg.shape[0]) if dk[y].sum()>120 and maxrun(dk[y])>140]
        wide=[r for r in wide if st and r>st[-1]+40]
        endlim=min([int(H*0.95)]+[int(r)-6 for r in wide])
        # stop at key grid: a row with very long ink (table line) below last start
        for i,b in enumerate(bounds):
            e=bounds[i+1] if i+1<len(bounds) else endlim
            sub=reg[b:e]
            ink=sub<128
            rows=np.where(ink.sum(1)>1)[0]
            # trailing: cut at first gap>=60 after options; keep up to last ink before a long gap
            if len(rows)==0: continue
            # split into chunks by gaps >= 70
            chunks=[[rows[0],rows[0]]]
            for r in rows[1:]:
                if r-chunks[-1][1]>=70: chunks.append([r,r])
                else: chunks[-1][1]=r
            y0,y1=chunks[0][0],chunks[0][1]
            for ch in chunks[1:]:
                # include further chunks only if not last-question-to-footer junk
                y1=ch[1] if (i+1<len(bounds)) else y1
            cols_=np.where(ink[y0:y1+1].sum(0)>0)[0]
            x0,x1=cols_[0],cols_[-1]
            ya_,yb_,xa_,xb_=max(y0-8,0),y1+9,max(x0-8,0),x1+9
            crop=sub[ya_:yb_, xa_:xb_]
            box=[int(xa+xa_),int(b+ya_),int(xa+xa_+crop.shape[1]),int(b+ya_+crop.shape[0])]
            name=f"{prefix}{k[:-4]}_{ci}{i}.png"
            Image.fromarray(crop).save(os.path.join(out,name))
            meta.append(dict(page=k,col=ci,i=i,file=name,box=box,h=int(crop.shape[0]),w=int(crop.shape[1])))
json.dump(meta,open(os.path.join(out,'meta.json'),'w'))
print(len(meta))
