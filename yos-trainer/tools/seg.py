import sys, json, glob, os
import numpy as np
from PIL import Image

def analyze(path, dark=110, top_frac=0.12, bot_frac=0.93):
    im = np.array(Image.open(path).convert('L'))
    H, W = im.shape
    ink = im < dark
    y0, y1 = int(H*top_frac), int(H*bot_frac)
    body = ink[y0:y1]
    # divider: vertical column in middle with long ink run
    mid = body[:, int(W*0.4):int(W*0.6)]
    colsum = mid.sum(0)
    d = int(W*0.4) + int(colsum.argmax())
    res = []
    for (xa, xb) in [(int(W*0.02), d-4), (d+4, int(W*0.98))]:
        reg = body[:, xa:xb]
        cs = reg.sum(0)
        xs = np.where(cs > 15)[0]
        if len(xs) == 0: continue
        x0 = xs[0]
        strip = reg[:, x0:x0+22].sum(1) > 0
        # blobs in strip
        starts = []
        y = 0; n = len(strip)
        while y < n:
            if strip[y]:
                s = y
                while y < n and strip[y]: y += 1
                if y - s >= 8: starts.append(s)
                # merge: skip region 25px
                y += 25
            else:
                y += 1
        res.append(dict(x=[int(xa+x0), int(xb)], starts=[int(s+y0) for s in starts]))
    return dict(W=W, H=H, d=d, cols=res)

if __name__ == '__main__':
    out = {}
    for p in sorted(glob.glob(sys.argv[1])):
        out[os.path.basename(p)] = analyze(p)
    json.dump(out, open(sys.argv[2], 'w'), indent=1)
    for k, v in out.items():
        print(k, v['d'], [len(c['starts']) for c in v['cols']])
