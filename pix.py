"""Мини-библиотека для пиксель-арта: маски, палитры-«рампы», контур, свет и тень."""
from PIL import Image, ImageDraw

def rgb(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def ramp(*hexes):            # (контур, тень, основной, свет)
    return tuple(rgb(h) for h in hexes)

def rnd(x, y, s=0):          # детерминированный шум 0..99
    n = (x*374761393 + y*668265263 + s*2246822519) & 0xffffffff
    n = ((n ^ (n >> 13))*1274126177) & 0xffffffff
    return (n ^ (n >> 16)) % 100

class Art:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (w, h), (0,0,0,0))
        s.px = s.im.load()
    def mask(s): 
        m = Image.new('1', (s.w, s.h), 0); return m, ImageDraw.Draw(m)
    def put(s, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            if len(c) == 4 and c[3] < 255:
                b = s.px[x,y]; a = c[3]/255
                if b[3] == 0: s.px[x,y] = c
                else: s.px[x,y] = tuple(int(c[i]*a + b[i]*(1-a)) for i in range(3)) + (b[3],)
            else: s.px[x,y] = c
    def part(s, m, r, tex=None, outline=True, depth=2):
        p = m.load(); W, H = s.w, s.h
        def inside(x, y): return 0 <= x < W and 0 <= y < H and p[x,y]
        bb = m.getbbox()
        if not bb: return
        line, shade, base, hi = r
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                if not p[x,y]: continue
                if outline and not (inside(x-1,y) and inside(x+1,y) and inside(x,y-1) and inside(x,y+1)):
                    c = line
                elif not inside(x+depth+1,y) or not inside(x,y+depth): c = shade
                elif not inside(x-depth,y) or not inside(x,y-depth): c = hi
                else:
                    c = base
                    if tex:
                        t = tex(x, y)
                        if t: c = t
                s.put(x, y, c)
    def poly(s, pts, r, **k):
        m, d = s.mask(); d.polygon(pts, fill=1); s.part(m, r, **k)
    def ell(s, box, r, **k):
        m, d = s.mask(); d.ellipse(box, fill=1); s.part(m, r, **k)
    def box(s, box, r, rad=0, **k):
        m, d = s.mask(); d.rounded_rectangle(box, rad, fill=1); s.part(m, r, **k)
    def limb(s, pts, widths, r, **k):
        """Конечность: трапеции между суставами + круглые суставы."""
        m, d = s.mask()
        for i in range(len(pts)-1):
            (x0,y0),(x1,y1) = pts[i], pts[i+1]
            dx, dy = x1-x0, y1-y0; L = max((dx*dx+dy*dy)**.5, 1)
            nx, ny = -dy/L, dx/L; a, b = widths[i]/2, widths[i+1]/2
            d.polygon([(x0+nx*a,y0+ny*a),(x1+nx*b,y1+ny*b),(x1-nx*b,y1-ny*b),(x0-nx*a,y0-ny*a)], fill=1)
        for (x,y),w in list(zip(pts,widths))[1:-1]:
            d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2), fill=1)
        x,y = pts[0]; w = widths[0]; d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2), fill=1)
        s.part(m, r, **k)
    def line(s, pts, c, w=1):
        m, d = s.mask(); d.line(pts, fill=1, width=w)
        p = m.load(); bb = m.getbbox()
        if not bb: return
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                if p[x,y]: s.put(x, y, c)
    def rect(s, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1)+1):
            for x in range(int(x0), int(x1)+1): s.put(x, y, c)
    def grid(s, x, y, rows, pal, flip=False):
        for j, row in enumerate(rows):
            if flip: row = row[::-1]
            for i, ch in enumerate(row):
                if ch in pal: s.put(x+i, y+j, pal[ch])
    def paste(s, other, x, y):
        s.im.alpha_composite(other.im, (int(x), int(y))); s.px = s.im.load()
    def save(s, path): s.im.save(path)
