import json, sys
from PIL import Image, ImageDraw
meta=json.load(open(sys.argv[1]+'/meta.json')); per=int(sys.argv[3]); cols=int(sys.argv[4]); w=int(sys.argv[5])
for s in range(0,len(meta),per):
    part=meta[s:s+per]; tiles=[]
    for m in part:
        im=Image.open(sys.argv[1]+'/'+m['file']).convert('RGB')
        sc=w/max(im.width,1); sc=min(sc,1.0)
        im=im.resize((int(im.width*sc),int(im.height*sc)))
        t=Image.new('RGB',(w,im.height+16),'white'); t.paste(im,(0,16))
        ImageDraw.Draw(t).text((2,2),f"{s+part.index(m)} {m['file']}",fill='red')
        ImageDraw.Draw(t).rectangle([0,0,w-1,t.height-1],outline='blue')
        tiles.append(t)
    rows=[tiles[i:i+cols] for i in range(0,len(tiles),cols)]
    H=sum(max(t.height for t in r) for r in rows)
    c=Image.new('RGB',(cols*w,H),'white'); y=0
    for r in rows:
        for j,t in enumerate(r): c.paste(t,(j*w,y))
        y+=max(t.height for t in r)
    c.save(f"{sys.argv[2]}_{s//per}.png")
    print(c.size)
