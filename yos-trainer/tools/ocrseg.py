import sys, json, glob, os, re, subprocess, io, csv
import numpy as np
from PIL import Image

def words(img):
    buf = io.BytesIO(); img.save(buf, 'PNG')
    r = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', '4', '-l', 'eng', 'tsv'], input=buf.getvalue(), capture_output=True)
    rows = list(csv.DictReader(io.StringIO(r.stdout.decode('utf8', 'ignore')), delimiter='\t', quoting=csv.QUOTE_NONE))
    out = []
    for w in rows:
        t = (w.get('text') or '').strip()
        if t and w['conf'] not in ('-1',):
            out.append(dict(t=t, x=int(w['left']), y=int(w['top']), w=int(w['width']), h=int(w['height']), line=(w['block_num'], w['par_num'], w['line_num'])))
    return out

def page(path, seg):
    im = Image.open(path).convert('L')
    a = np.array(im); H, W = a.shape
    d = seg['d']
    cols = []
    for (xa, xb) in [(0, d - 3), (d + 3, W)]:
        sub = im.crop((xa, 0, xb, H))
        ws = words(sub)
        ink = (np.array(sub) < 110)
        cs = ink[int(H*.13):int(H*.9)].sum(0)
        xs = np.where(cs > 15)[0]
        left = xs[0] if len(xs) else 0
        nums = [w for w in ws if re.fullmatch(r'\d{1,2}[.,]?', w['t']) and w['x'] < left + 40 and 8 <= w['h'] <= 30 and H*.11 < w['y'] < H*.9]
        # first word on a line: ensure next word on same line exists to the right
        opts = [w for w in ws if re.match(r'^[A][)\]]', w['t'])]
        cols.append(dict(xa=xa, xb=xb, left=int(left), nums=[(w['t'], w['y']) for w in nums], opts=[w['y'] for w in opts]))
    return cols

if __name__ == '__main__':
    seg = json.load(open(sys.argv[1]))
    out = {}
    for name in sorted(seg):
        out[name] = page(os.path.join(sys.argv[2], name), seg[name])
        print(name, [ [n for n in c['nums']] for c in out[name]], [len(c['opts']) for c in out[name]], flush=True)
    json.dump(out, open(sys.argv[3], 'w'))
