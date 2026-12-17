import json, os
import numpy as np
from PIL import Image
OUT='/home/claude/yos/img'
for f in os.listdir(OUT): os.remove(os.path.join(OUT,f))
X2='/home/claude/src_pdf/x2/'
def clean_m(a):
    a=a.astype(np.float32); a=np.clip((a-70)*255/(175-70),0,255); return a.astype(np.uint8)
def clean_l(a):
    a=a.astype(np.float32); a=np.clip((a-50)*255/(238-50),0,255); a=255*(a/255)**1.3; return a.astype(np.uint8)
cache={}
def page(name):
    if name not in cache: cache.clear(); cache[name]=np.array(Image.open(X2+name).convert('L'))
    return cache[name]
def save(a, fn):
    im=Image.fromarray(a).quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(os.path.join(OUT,fn), optimize=True)
tasks=[]
# ---- math: keys
KEYS={'t6-3':'BDACECCEACDBCBDA','t6-5':'DCABACABEBEEDADD','t7-3':'CCBCACDEAAAABEDC','t7-5':'AEBEBBCCCBCAADCE',
't7-7':'EEBADEEABEADAACC','t8-3':'BEAAACBCCEBECCCA','t8-5':'DBABCBAEDBDDBAEC','t9-03':'CBBCECAACBCDBEBC',
't9-05':'EABDCAAEAEDEEDAE','t9-07':'ACCCAEAEDECAECDC','t9-09':'AEDADCCCBBDBCCDA','t9-11':'CABEECECCBBDCDED',
't9-13':'BCDADAAEEBCDDCCE','t9-15':'CAACEEDBBBAAACBC','t9-17':'DBBDABCCEABACBAB','t9-19':'CABDAEDCBBADDDEE',
't9-21':'CEABBBACCCDACABC','t9-23':'DDACCBAACAECBECB'}
TOPIC={'t6':'Простые множители','t7':'Делимость','t8':'НОД и НОК','t9':'Рациональные числа'}
mm=json.load(open('crops_m/meta.json'))
for m in mm:
    pg=m['page'][:-4]; book,num=pg.split('-'); n=int(num)
    first = (n%2==0)   # even page = questions 1-8, odd = 9-16
    keypage=f"{book}-{n+1:0{len(num)}d}" if first else pg
    qn=(0 if first else 8)+m['col']*4+m['i']+1
    if book=='t9' and not first and m['i']%2==1: continue
    if book=='t9' and first and m['i']%2==1: continue
    x0,y0,x1,y1=[2*v for v in m['box']]
    a=clean_m(page(m['page'])[y0:y1,x0:x1])
    fn='m_'+m['file'][1:].replace('.png','.png')
    save(a,fn)
    tasks.append(dict(id='m_'+pg+'_'+str(qn), sec='math', topic=TOPIC[book], img='img/'+fn, a='ABCDE'.index(KEYS[keypage][qn-1])))
# ---- logic
ml=json.load(open('crops_l/meta.json'))
for m in ml:
    x0,y0,x1,y1=[2*v for v in m['box']]
    a=clean_l(page(f"q-{m['page']:03d}.png")[y0:y1,x0:x1])
    fn='l_'+m['file'][1:]
    save(a,fn)
    tasks.append(dict(id='l'+m['file'][1:-4], sec='logic', topic=m['chapter'], img='img/'+fn, a=m['a']))
json.dump(tasks,open('/home/claude/work/tasks_new.json','w'),ensure_ascii=False)
from collections import Counter
print(Counter(t['sec'] for t in tasks)); print(Counter(t['topic'] for t in tasks))
