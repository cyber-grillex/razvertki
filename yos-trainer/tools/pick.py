import json, sys
seg=json.load(open(sys.argv[1])); ocr=json.load(open(sys.argv[2]))
skip=set(sys.argv[4].split(',')) if len(sys.argv)>4 else set()
res={}
for k in sorted(seg):
    if k in skip: continue
    v=seg[k]; H=v['H']; cols=[]
    for ci,c in enumerate(v['cols']):
        cand=list(c['starts'])+[y for t,y in ocr[k][ci]['nums']]
        cand=sorted(cand); ded=[]
        for y in cand:
            if not ded or y-ded[-1]>30: ded.append(y)
        ded=[y for y in ded if 140<y<H*0.88]
        out=[]
        for i,y in enumerate(ded):
            if i+1<len(ded) and ded[i+1]-y<70: continue
            out.append(y)
        cols.append(dict(x=[c['x'][0], c['x'][1]] if ci==0 else [v['d']+3, v['W']], starts=out))
    cols[0]['x']=[0, v['d']-3]
    res[k]=cols
    n=[len(c['starts']) for c in cols]
    if n!=[4,4]: print(k, [c['starts'] for c in cols])
json.dump(res,open(sys.argv[3],'w'))
