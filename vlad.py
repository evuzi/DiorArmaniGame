"""Влад: голова, лица, позы и 10 нарядов. Каждый наряд рисуется отдельной функцией
(свой силуэт, воротник, рукава, низ, обувь, аксессуары) и даёт свой лист кадров."""
import os, sys, math
from pix import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
W, H, CX = 96, 150, 48

# ====== ВНЕШНОСТЬ ВЛАДА (меняйте здесь, потом: python3 tools/build.py) ======
SKIN  = ramp('#5a2e2a', '#c4826a', '#eab095', '#ffd0b4')
HAIR  = ramp('#130c0c', '#251816', '#3d2a22', '#72503a')
EYE   = rgb('#7f9484')   # серо-зелёные
STUBBLE = True        # лёгкая щетина
INK   = rgb('#2a1618')

# ---------------- голова ----------------
def head(a, ox, oy, expr, hair=True):
    """ox,oy — центр лица. Высота головы ~46 px."""
    # уши
    for sx in (-1, 1):
        a.ell((ox+sx*20-4, oy-4, ox+sx*20+4, oy+8), SKIN)
        a.line([(ox+sx*20-1, oy), (ox+sx*20+sx, oy+2), (ox+sx*20, oy+4)], SKIN[1])
    face = [(ox-18,oy-14),(ox-14,oy-22),(ox,oy-24),(ox+14,oy-22),(ox+18,oy-14),
            (ox+18,oy+5),(ox+15,oy+14),(ox+8,oy+21),(ox+4,oy+23),(ox-4,oy+23),(ox-8,oy+21),(ox-15,oy+14),(ox-18,oy+5)]
    stub = None
    if STUBBLE:
        def stub(x,y):
            if (y > oy+14 or (oy+10 <= y <= oy+11 and abs(x-ox) < 7)) and not (y < oy+18 and abs(x-ox) < 6 and y > oy+11) and (x+y) % 2 == 0:
                return rgb('#b98578')
    a.poly(face, SKIN, tex=stub, depth=3)
    # румянец
    for sx in (-1,1):
        cx = ox+sx*13
        for dx in range(-2,3):
            a.put(cx+dx, oy+7, rgb('#e88478',95))
        for dx in range(-1,2):
            a.put(cx+dx, oy+8, rgb('#e88478',65))
    face_features(a, ox, oy, expr)
    if hair: draw_hair(a, ox, oy)

def draw_hair(a, ox, oy):
    side = ramp('#130c0c', '#2a1c19', '#38271f', '#4a352a')
    for sx in (-1,1):   # коротко стриженные виски
        a.poly([(ox+sx*19,oy-19),(ox+sx*20,oy-6),(ox+sx*18,oy+1),(ox+sx*16,oy-6),(ox+sx*15,oy-17)], side,
               tex=lambda x,y: side[1] if (x+y)%2==0 else None)
    pts = [(ox-20,oy-12),(ox-20,oy-21),(ox-16,oy-27),(ox-9,oy-30),(ox-2,oy-34),(ox+8,oy-36),(ox+16,oy-33),
           (ox+20,oy-27),(ox+21,oy-13),(ox+17,oy-16),(ox+15,oy-19),(ox+7,oy-18),(ox-2,oy-18),(ox-9,oy-20),(ox-13,oy-17),(ox-17,oy-15)]
    def strands(x,y):
        k = ((x-ox) + (y-oy)*2) % 6      # пряди идут по диагонали вверх-вправо
        if k == 0 and y < oy-21 and rnd(x//3,y//2) > 25: return HAIR[3]
        if k == 3: return HAIR[1]
    a.poly(pts, HAIR, tex=strands)
    a.line([(ox-11,oy-20),(ox-12,oy-25),(ox-8,oy-29)], SKIN[1])          # пробор
    a.line([(ox-6,oy-24),(ox+2,oy-30),(ox+10,oy-32)], HAIR[3])
    a.line([(ox,oy-22),(ox+9,oy-27),(ox+17,oy-26)], HAIR[3])

def face_features(a, ox, oy, e):
    ey = oy - 1
    white, shine = rgb('#fdf6ec'), rgb('#ffffff')
    lip, mouth, tongue = rgb('#a9484a'), rgb('#5b1d27'), rgb('#e26a6a')
    for sx in (-1, 1):
        x = ox + sx*8
        if e in ('blink','sleep'):
            a.line([(x-4,ey+1),(x-2,ey+2),(x+2,ey+2),(x+4,ey+1)], INK)
        elif e in ('joy','chew'):
            a.line([(x-4,ey+2),(x-1,ey-1),(x+1,ey-1),(x+4,ey+2)], INK)
            a.line([(x-3,ey+2),(x-1,ey),(x+1,ey),(x+3,ey+2)], INK)
        elif e == 'disgust':
            a.line([(x-3*sx,ey-2),(x+2*sx,ey+1),(x-3*sx,ey+3)], INK)
        else:
            big = 1 if e == 'surprise' else 0
            top, bot = ey-1-big*2, ey+2+big
            if e == 'angry': top = ey
            a.rect(x-4, top+1, x+4, bot-1, white); a.rect(x-3, top, x+3, bot, white)
            a.line([(x-4,top),(x+4,top)], INK)
            a.line([(x-3,top-2),(x+3,top-2)], SKIN[1])
            px = x - sx                               # зрачки чуть к носу
            r = 1 if e == 'surprise' else 2
            ph = ey+1 if e != 'sad' else ey+2
            a.rect(px-r, max(ph-r,top+1), px+r-(1 if r==2 else 0), min(ph+r,bot), EYE)
            a.put(px-r+1, top+1, shine)
            a.rect(px-(r>1), ph, px, ph+(r>1), INK)
            a.line([(x-3,bot+1),(x+3,bot+1)], SKIN[1])
            if e == 'sad':
                a.line([(x-4,ey-2),(x+4,ey-2)], SKIN[1]); 
    # брови
    for sx in (-1,1):
        x = ox + sx*8; b = oy-7
        inner, outer = x-sx*5, x+sx*5
        if e in ('angry','disgust'): pts = [(outer,b-2),(x,b),(inner,b+3)]
        elif e == 'sad':             pts = [(outer,b+2),(x,b),(inner,b-2)]
        elif e == 'surprise':        pts = [(outer,b-2),(x,b-4),(inner,b-3)]
        elif e in ('joy','chew'):    pts = [(outer,b),(x,b-2),(inner,b-1)]
        else:                        pts = [(outer,b+1),(x,b),(inner,b+2)]
        a.line(pts, HAIR[1], 2)
    # нос: длинный, прямой, кончик розоватый
    a.line([(ox+2,oy-2),(ox+2,oy+7)], SKIN[1])
    a.line([(ox,oy-1),(ox,oy+6)], SKIN[3])
    a.rect(ox-1,oy+6,ox+1,oy+8, rgb('#e39a88'))
    a.line([(ox-3,oy+8),(ox-2,oy+9),(ox+2,oy+9),(ox+3,oy+8)], SKIN[1])
    a.put(ox-2,oy+9,SKIN[0]); a.put(ox+2,oy+9,SKIN[0])
    # рот
    y = oy+13
    if e in ('idle','blink'):
        a.line([(ox-5,y+2),(ox-3,y+1),(ox+3,y+1),(ox+5,y+2)], rgb('#8a3a3e'))
        a.line([(ox-2,y),(ox+2,y)], rgb('#c4706c'))
        a.line([(ox-3,y+2),(ox+3,y+2)], rgb('#d0807a'))
        a.line([(ox-2,y+4),(ox+2,y+4)], SKIN[1])
    elif e == 'joy':
        a.poly([(ox-8,y-2),(ox+8,y-2),(ox+5,y+4),(ox+2,y+5),(ox-2,y+5),(ox-5,y+4)], (INK,mouth,mouth,mouth))
        a.rect(ox-6,y-1,ox+6,y,white); a.rect(ox-2,y+3,ox+2,y+4,tongue)
    elif e == 'sad':
        a.line([(ox-6,y+3),(ox-3,y),(ox+3,y),(ox+6,y+3)], lip)
        a.rect(ox-12,oy+5,ox-11,oy+8,rgb('#8fd3f4')); a.put(ox-12,oy+6,shine)
    elif e == 'angry':
        a.box((ox-7,y-2,ox+7,y+3), (INK,white,white,white), rad=1)
        a.line([(ox-6,y),(ox+6,y)], INK)
        for k in (-3,0,3): a.line([(ox+k,y-1),(ox+k,y+2)], rgb('#b9a9a0'))
    elif e == 'surprise':
        a.ell((ox-4,y-2,ox+4,y+6), (INK,mouth,mouth,mouth)); a.rect(ox-2,y+3,ox+2,y+4,tongue)
    elif e == 'eat':
        a.ell((ox-7,y-3,ox+7,y+7), (INK,mouth,mouth,mouth))
        a.rect(ox-4,y-2,ox+4,y-1,white); a.rect(ox-4,y+4,ox+4,y+5,tongue)
    elif e == 'chew':
        a.line([(ox-6,y),(ox-2,y+2),(ox+2,y),(ox+6,y+1)], lip, 2)
        a.ell((ox+9,oy+8,ox+17,oy+15), (SKIN[1],SKIN[2],SKIN[2],SKIN[3]))
    elif e == 'sleep':
        a.ell((ox-2,y,ox+2,y+3), (lip,mouth,mouth,mouth))
    elif e == 'disgust':
        a.poly([(ox-6,y+1),(ox+6,y-2),(ox+4,y+4),(ox-3,y+5)], (INK,mouth,mouth,mouth))
        a.rect(ox-2,y+3,ox+2,y+6,tongue); a.put(ox,y+5,lip)
        for k in (-14,-12,12,14): a.line([(ox+k,oy-22),(ox+k,oy-16)], rgb('#7c9b62',150))

# ---------------- позы ----------------
# локоть и кисть для левой стороны (правая зеркалится)
POSES = {
 'down':   (((24,92),(24,108)), ((24,92),(24,108))),
 'breath': (((23,92),(23,108)), ((23,92),(23,108))),
 'joy':    (((15,66),(12,46)),  ((15,66),(12,46))),
 'joy2':   (((14,70),(9,56)),   ((14,70),(9,56))),
 'angry':  (((17,88),(31,83)),  ((17,88),(31,83))),   # руки в боки/сжаты
 'sad':    (((27,93),(31,108)), ((27,93),(31,108))),
 'surp':   (((18,84),(10,76)),  ((18,84),(10,76))),
 'eat':    (((24,92),(24,108)), ((22,90),(38,73))),
 'eat2':   (((24,92),(24,108)), ((21,92),(35,82))),
 'stop':   (((20,84),(14,68)),  ((22,90),(30,76))),
}
# кадр: (выражение, поза, смещение верха, подпрыгивание, сдвиг X)
FRAMES = [
 ('idle0','idle','down',0,0,0), ('idle1','idle','breath',1,0,0), ('blink','blink','down',0,0,0),
 ('joy0','joy','joy',0,0,0), ('joy1','joy','joy2',-1,4,0),
 ('sad','sad','sad',3,0,0), ('angry0','angry','angry',0,0,-1), ('angry1','angry','angry',0,0,1),
 ('surprise','surprise','surp',-2,0,0), ('eat0','eat','eat',0,0,0), ('eat1','chew','eat2',1,0,0),
 ('disgust0','disgust','stop',0,0,-1), ('disgust1','disgust','stop',1,0,1),
 ('sleep0','sleep','down',0,0,0), ('sleep1','sleep','breath',1,0,0),
]

class Pose:
    def __init__(s, key, dy):
        s.dy = dy; L, R = POSES[key]
        s.sh = [(33,70+dy),(63,70+dy)]
        s.el = [(L[0][0],L[0][1]+dy),(W-R[0][0],R[0][1]+dy)]
        s.ha = [(L[1][0],L[1][1]+dy),(W-R[1][0],R[1][1]+dy)]
        s.key = key

def lerp(p,q,t): return (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)

def neck(a, dy):
    a.box((42, 55+dy, 54, 70+dy), SKIN)
    a.rect(43, 59+dy, 53, 61+dy, SKIN[1])

def hand(a, p, side, skin=SKIN, fist=False):
    x, y = int(p[0]), int(p[1])
    a.ell((x-5,y-4,x+5,y+6), skin)
    if not fist:
        a.line([(x-1,y+2),(x-1,y+5)], skin[1]); a.line([(x+2,y+2),(x+2,y+5)], skin[1])
    a.ell((x+(2 if side==0 else -6), y-4, x+(6 if side==0 else -2), y+1), skin)

def arms(a, P, sleeve, length=1.0, w=(13,11,9), tex=None, cuff=None, hands=True, hskin=SKIN, bare=None):
    """Рукава: length=1 до кисти, <0.5 короткий. length может быть (левый, правый)."""
    ls = length if isinstance(length, tuple) else (length, length)
    for i in (0,1):
        s, e, h = P.sh[i], P.el[i], P.ha[i]
        L = ls[i]
        if L < 1:
            a.limb([s,e,h], [9,8,7], bare or SKIN)
        if L <= .5: pts, ws = [s, lerp(s,e,L*2)], [w[0], w[1]]
        else: pts, ws = [s, e, lerp(e,h,(L-.5)*2)], list(w)
        if L > 0: a.limb(pts, ws, sleeve, tex=tex)
        if cuff and L >= 1:
            c0, c1 = lerp(e,h,.72), lerp(e,h,.92)
            a.limb([c0,c1], [w[2]+1, w[2]+1], cuff)
        if hands: hand(a, h, i, hskin)

def legs(a, cloth, top=104, bot=(138,138), wt=15, wb=12, tex=None, xs=(40,56), spread=1):
    for i,x in enumerate(xs):
        x2 = x + (-spread if i==0 else spread)
        a.limb([(x,top),(x2,bot[i])], [wt, wb], cloth, tex=tex)

def bare_legs(a, top=110, bot=137, hairy=False):
    for x in (41,55):
        a.limb([(x,top),(x,bot)], [10,7], SKIN)
        if hairy:
            for k in range(14):
                hx, hy = x-3+rnd(k,x)%7, top+8+rnd(x,k,3)%(bot-top-10)
                a.put(hx,hy,rgb('#7a4a38')); a.put(hx+1,hy-1,rgb('#7a4a38'))

def shoes(a, r, sole, kind='shoe', xs=(38,58), y=140):
    for i,x in enumerate(xs):
        d = -1 if i==0 else 1
        a.poly([(x-7,y-3),(x-3,y-5),(x+4,y-5),(x+7,y-3),(x+8+d,y+3),(x+6+d,y+5),(x-6+d,y+5),(x-8+d,y+3)], r)
        a.line([(x-7+d,y+4),(x+7+d,y+4)], sole, 2)

def torso_shape(dy, sw=18, ww=15, top=65, bot=108):
    return [(CX-6,top+dy-1),(CX+6,top+dy-1),(CX+sw-3,top+dy+2),(CX+sw,top+dy+9),
            (CX+ww,top+dy+24),(CX+ww+1,bot),(CX-ww-1,bot),(CX-ww,top+dy+24),(CX-sw,top+dy+9),(CX-sw+3,top+dy+2)]

def star4(a,x,y,c):
    for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): a.put(x+dx,y+dy,c)

# ================= НАРЯДЫ =================
# layer(a, P, expr, oy) рисует всё: ноги, торс, голову, головной убор, руки.

def o_rags(a, P, expr, oy):
    d = P.dy
    shirt = ramp('#2b2018','#5c4a38','#7d6850','#97825f')
    pants = ramp('#1c1a1e','#34323a','#49464e','#5d5a60')
    dirt = lambda x,y: rgb('#4a3826') if rnd(x//3,y//3,7) > 76 and rnd(x,y) > 30 else (rgb('#6a6a44') if rnd(x//4,y//4,9)>90 else None)
    bare_legs(a, 112, 138, True)
    # рваные штаны: одна штанина короткая
    a.poly([(32,102),(48,102),(47,116),(46,134),(43,129),(40,136),(37,130),(33,133)], pants, tex=dirt)
    a.poly([(48,102),(64,102),(62,122),(60,120),(57,126),(55,119),(52,123),(50,116),(48,108)], pants, tex=dirt)
    a.box((35,121,43,128), ramp('#2b1a10','#7a4a28','#a8683a','#c08450'))  # заплатка
    for k in range(36,43,2): a.put(k,120,rgb('#e8dcc0'))
    # один ботинок и один дырявый носок
    shoes(a, ramp('#1b100c','#3b2a20','#5a4030','#74543e'), rgb('#201410'), xs=(39,))
    a.box((51,134,65,145), ramp('#3a3a34','#8a887a','#aeac9a','#c6c4b2'), rad=4)
    a.ell((59,138,66,144), SKIN); a.line([(53,136),(63,136)], rgb('#8a4a3a'))
    t = torso_shape(d, 18, 15, 65, 106)
    t = t[:5] + [(64,107),(60,103),(56,109),(51,104),(46,111),(42,104),(37,108),(32,104)] + t[7:]
    neck(a, d)
    a.poly(t, shirt, tex=dirt)
    a.poly([(40,65+d),(48,73+d),(57,64+d),(53,63+d),(43,63+d)], SKIN, outline=True)   # растянутый ворот
    for (x,y,r) in ((38,86,4),(57,95,3),(55,76,2)):                                    # дыры
        a.poly([(x-r,y+d),(x-1,y-r+d),(x+r,y-1+d),(x+1,y+r+d),(x-2,y+r-2+d)], (rgb('#2b2018'),SKIN[1],SKIN[2],SKIN[2]))
    a.line([(33,101),(48,103),(63,101)], rgb('#c9b080'), 2)                            # верёвка-пояс
    a.line([(45,102),(42,113)], rgb('#c9b080')); a.line([(48,103),(49,115)], rgb('#c9b080'))
    head(a, CX, oy, expr)
    for x,y in ((35,7),(36,8),(38,8),(63,11),(64,12),(33,44),(34,45),(33,45)):         # чумазый
        a.put(x,oy-31+y if y<20 else oy+y-37, rgb('#6b5038',190))
    a.line([(CX-3,oy-30),(CX-6,oy-35),(CX-4,oy-37)], HAIR[1]); a.line([(CX+9,oy-27),(CX+15,oy-33)], HAIR[1])
    arms(a, P, shirt, length=(1.0 if False else .35, .82), tex=dirt)
    for i in (0,):
        x,y = P.sh[i]; x2,y2 = lerp(P.sh[i],P.el[i],.72)
        for k in (-4,0,3): a.line([(x2+k,y2),(x2+k-1,y2+4)], shirt[1])

def o_pajama(a, P, expr, oy):
    d = P.dy
    pj = ramp('#27345c','#6f8fc4','#93b6e4','#bdd8f6')
    trim = ramp('#4a4a6a','#c4c4da','#eeeef8','#ffffff')
    def tex(x,y):
        if (x % 11, (y - d) % 11) == (3,3) or (x%11,(y-d)%11) in ((2,3),(4,3),(3,2),(3,4)): return rgb('#ffe27a')
        if (x + 5) % 11 == 0 and (y-d) % 11 == 8: return rgb('#ffffff')
    legs(a, pj, 102, (137,137), 18, 17, tex=tex, spread=2)
    for x in (37,59): a.line([(x-9,135),(x+8,135)], trim[2], 2)
    # тапки-зайцы
    for x in (37,59):
        for ex in (-4,3): a.ell((x+ex-2,129,x+ex+3,141), ramp('#6a4a5a','#d8b8c4','#f6e4ea','#ffffff')); a.line([(x+ex,132),(x+ex,137)], rgb('#f09ab0'))
        a.ell((x-9,137,x+9,147), ramp('#6a4a5a','#d8b8c4','#f6e4ea','#ffffff'))
        a.put(x-3,141,INK); a.put(x+3,141,INK); a.put(x,143,rgb('#f07a96')); a.put(x-1,143,rgb('#f07a96'))
    neck(a, d)
    a.poly(torso_shape(d, 20, 18, 65, 110), pj, tex=tex)
    a.line([(48,70+d),(48,108)], pj[1])
    for y in (77,87,97): a.ell((46,y+d,50,y+4+d), ramp('#7a5a20','#d8a830','#ffd85a','#fff0a0'))
    a.poly([(41,64+d),(48,72+d),(45,77+d),(34,72+d),(35,66+d)], trim)
    a.poly([(55,64+d),(48,72+d),(51,77+d),(62,72+d),(61,66+d)], trim)
    a.box((53,82+d,63,92+d), pj); a.line([(53,84+d),(63,84+d)], trim[2])
    head(a, CX, oy, expr)
    cap = ramp('#27345c','#5a74b0','#7e9cd6','#aac6f0')
    a.poly([(CX-21,oy-15),(CX-18,oy-27),(CX-6,oy-35),(CX+10,oy-34),(CX+22,oy-27),(CX+31,oy-12),(CX+32,oy+1),(CX+27,oy-2),(CX+22,oy-13),(CX+20,oy-17),(CX,oy-21)], cap,
           tex=lambda x,y: trim[2] if (x+y)%9 < 2 else None)
    a.limb([(CX-21,oy-15),(CX,oy-21),(CX+21,oy-16)], [5,5,5], trim)
    a.ell((CX+26,oy-1,CX+37,oy+10), trim)
    arms(a, P, pj, 1.0, (14,13,12), tex=tex, cuff=trim)

def o_dior(a, P, expr, oy):   # роскошный: длинный кремовый сюртук
    d = P.dy
    coat = ramp('#4a3a30','#cbb592','#eeddb8','#fff4d8')
    silk = ramp('#3a0a1c','#7a1832','#a82846','#d8506a')
    gold = ramp('#5a3a08','#b8861c','#f0c040','#fff0a0')
    trou = ramp('#3a3438','#b9b2b4','#dcd6d4','#f6f2ee')
    legs(a, trou, 104, (138,138), 13, 14, xs=(41,55), spread=1)
    for x in (40,56): a.line([(x,112),(x,137)], trou[3])
    for i,x in enumerate((38,58)):
        dd = -3 if i==0 else 3
        a.poly([(x-6,136),(x+6,136),(x+8+dd*(i==1),142),(x+11*(1 if i else -1)+x*0,145),(x-8,145),(x-8+dd*(i==0),142)], gold)
        a.line([(x-4,139),(x+4,139)], silk[2], 2)
    neck(a, d)
    # полы сюртука до голени, расклешённые
    a.poly([(30,100),(46,102),(41,129),(22,127),(27,112)], coat)
    a.poly([(66,100),(50,102),(55,129),(74,127),(69,112)], coat)
    for pts in ([(41,128),(23,126)], [(55,128),(73,126)]): a.line(pts, gold[2], 2)
    brocade = lambda x,y: rgb('#e2cd9e') if ((x%8-4)**2 + ((y-d)%8-4)**2) in (4,5) else None
    a.poly(torso_shape(d, 21, 13, 65, 104), coat, tex=brocade)
    a.poly([(42,64+d),(54,64+d),(51,90+d),(45,90+d)], ramp('#6a5a60','#e8e0e4','#ffffff','#ffffff'))
    a.poly([(42,66+d),(48,70+d),(54,66+d),(56,72+d),(50,73+d),(53,86+d),(48,92+d),(43,86+d),(46,73+d),(40,72+d)], silk)
    a.ell((45,70+d,51,76+d), gold); a.put(48,73+d,rgb('#ffffff'))
    for sx in (-1,1):   # шалевые лацканы
        a.poly([(CX+sx*6,63+d),(CX+sx*13,66+d),(CX+sx*11,80+d),(CX+sx*3,97+d),(CX+sx*2,88+d),(CX+sx*7,74+d)], ramp('#5a3a08','#d0a850','#f4d880','#fff4c0'))
    a.box((33,97,63,104), silk); a.box((44,96,52,105), gold); a.box((46,99,50,102), silk)
    for y in (108,116):
        for x in (43,53): a.ell((x-2,y,x+2,y+4), gold)
    for x in (36,): a.poly([(x-3,79+d),(x+3,77+d),(x+4,82+d),(x-2,83+d)], silk)
    a.line([(55,84+d),(58,90+d),(62,88+d)], gold[2])
    a.ell((28,64+d,38,70+d), gold); a.ell((58,64+d,68,70+d), gold)          # эполеты
    head(a, CX, oy, expr)
    # берет с брошью и пером + тёмные очки на лбу
    a.ell((CX-21,oy-33,CX+17,oy-19), silk); a.line([(CX-20,oy-22),(CX+16,oy-23)], silk[0], 2)
    a.poly([(CX+9,oy-28),(CX+17,oy-42),(CX+24,oy-45),(CX+22,oy-37),(CX+13,oy-27)], coat)
    a.line([(CX+11,oy-28),(CX+22,oy-43)], coat[1]); a.ell((CX+6,oy-31,CX+13,oy-24), gold)
    for sx in (-1,1):
        a.box((CX+sx*8-6,oy-18,CX+sx*8+6,oy-12), (gold[0],rgb('#1a1420'),rgb('#2a2036'),gold[2]), rad=2)
        a.put(CX+sx*8-3,oy-16,rgb('#c8e8ff')); a.put(CX+sx*8-2,oy-16,rgb('#c8e8ff'))
    a.line([(CX-2,oy-16),(CX+2,oy-16)], gold[2])
    arms(a, P, coat, 1.0, (13,11,13), tex=brocade, cuff=gold)

def o_armani(a, P, expr, oy):  # строгий: угольный в тонкую полоску
    d = P.dy
    suit = ramp('#0c0e16','#22283a','#333b52','#4c5672')
    shirt = ramp('#4a5468','#c8d2e0','#f2f6fc','#ffffff')
    tie = ramp('#1a0408','#5a1018','#86202a','#b84048')
    pin = lambda x,y: rgb('#596380') if x % 4 == 0 else None
    legs(a, suit, 102, (139,139), 12, 9, tex=pin, xs=(41,55), spread=2)
    a.line([(40,110),(38,136)], suit[3]); a.line([(56,110),(58,136)], suit[3])
    shoes(a, ramp('#000000','#0e0c10','#1c1a22','#6a6a80'), rgb('#000000'), xs=(37,59), y=140)
    a.put(34,139,rgb('#ffffff')); a.put(62,139,rgb('#ffffff'))
    neck(a, d)
    a.poly(torso_shape(d, 21, 13, 65, 112), suit, tex=pin)
    a.poly([(40,64+d),(56,64+d),(48,89+d)], shirt)
    a.poly([(46,68+d),(50,68+d),(49,72+d),(51,86+d),(48,91+d),(45,86+d),(47,72+d)], tie)
    a.line([(46,81+d),(50,79+d)], rgb('#d8d8e0'))
    a.poly([(42,62+d),(48,68+d),(43,71+d),(39,65+d)], shirt); a.poly([(54,62+d),(48,68+d),(53,71+d),(57,65+d)], shirt)
    for sx in (-1,1):   # остроугольные лацканы с выемкой
        a.poly([(CX+sx*8,63+d),(CX+sx*15,70+d),(CX+sx*11,73+d),(CX+sx*14,76+d),(CX,92+d),(CX+sx*5,78+d)], ramp('#05060a','#191d2b','#262c40','#56607c'))
    for y in (95,101): a.ell((46,y+d,50,y+4+d), ramp('#000000','#101018','#202030','#8890a8'))
    a.line([(48,106),(46,112)], suit[0])
    a.poly([(55,80+d),(58,76+d),(60,80+d),(61,77+d),(63,80+d)], shirt)
    a.line([(33,98),(41,97)], suit[0]); a.line([(55,97),(63,98)], suit[0])
    head(a, CX, oy, expr)
    # зачёс назад поверх чёлки
    a.poly([(CX-20,oy-12),(CX-19,oy-24),(CX-8,oy-31),(CX+8,oy-32),(CX+19,oy-25),(CX+21,oy-12),(CX+15,oy-17),(CX+4,oy-15),(CX-3,oy-19),(CX-14,oy-16)], HAIR,
           tex=lambda x,y: HAIR[3] if (y*2-x)%6==0 else None)
    arms(a, P, suit, 1.0, (12,10,9), tex=pin, cuff=shirt)
    x,y = P.ha[1]
    wx,wy = lerp(P.el[1],P.ha[1],.66)
    a.box((wx-3,wy-2,wx+3,wy+2), ramp('#303038','#9098a8','#d8e0e8','#ffffff'))
    if P.key in ('down','breath','eat','eat2','sad'):
        x,y = P.ha[0]
        a.line([(x-5,y+8),(x-3,y+3),(x+3,y+3),(x+5,y+8)], rgb('#2a1a10'), 2)
        a.box((x-12,y+8,x+9,y+27), ramp('#1a0c06','#4a2a16','#6e4024','#96603a'), rad=2)
        a.line([(x-12,y+14),(x+9,y+14)], rgb('#2a1408')); a.box((x-3,y+12,x+1,y+16), ramp('#5a3a08','#b8861c','#f0c040','#fff0a0'))
        hand(a, P.ha[0], 0, fist=True)

def o_dress(a, P, expr, oy):   # смешное платье в горох
    d = P.dy
    pink = ramp('#6a1248','#d0438c','#f468aa','#ff9ccb')
    lace = ramp('#8a5a7a','#e8cce0','#fff4fc','#ffffff')
    dots = lambda x,y: rgb('#fff4fc') if ((x//1)%9 in (2,3) and (y-d)%9 in (2,3)) or ((x+4)%9 in (2,3) and (y-d+5)%9 in (2,3) and False) else None
    bare_legs(a, 112, 138, True)
    for x in (41,55):
        a.limb([(x,130),(x,140)], [9,8], lace); a.line([(x-4,131),(x+4,131)], rgb('#f468aa'))
    for x in (39,57):
        a.box((x-8,138,x+8,146), ramp('#3a0408','#8a101c','#d02030','#ff7a7a'), rad=4)
        a.line([(x-4,139),(x+4,139)], rgb('#5a0810'), 2)
    neck(a, d)
    a.poly(torso_shape(d, 15, 9, 65, 94), pink, tex=dots)
    # пышная юбка колоколом
    a.poly([(38,90+d),(58,90+d),(70,100),(82,121),(14,121),(26,100)], pink, tex=dots)
    for x in (30,39,48,57,66): a.line([(48+(x-48)*.35,93+d),(x,117)], pink[1])
    for x in range(17,81,8): a.ell((x-5,117,x+5,127), lace); a.put(x,123,pink[1])
    a.box((37,87+d,59,94+d), ramp('#1a5a3a','#2a9a66','#4cd094','#a0f4cc'))
    bow = ramp('#1a5a3a','#2a9a66','#4cd094','#a0f4cc')
    a.poly([(48,91+d),(38,86+d),(38,97+d)], bow); a.poly([(48,91+d),(58,86+d),(58,97+d)], bow); a.ell((45,88+d,51,94+d), bow)
    a.line([(46,94+d),(42,108)], bow[2], 2); a.line([(50,94+d),(54,108)], bow[2], 2)
    for k in range(-9,10,3): a.ell((48+k-2,68+d+int(5-(k*k)/18),48+k+1,71+d+int(5-(k*k)/18)), ramp('#8a7a8a','#d8d0e0','#fffaff','#ffffff'))
    head(a, CX, oy, expr)
    for sx in (-1,1):
        a.poly([(CX,oy-28),(CX+sx*19,oy-41),(CX+sx*22,oy-30),(CX+sx*18,oy-21)], pink, tex=dots)
        a.line([(CX+sx*5,oy-28),(CX+sx*15,oy-33)], pink[1])
    a.ell((CX-6,oy-34,CX+6,oy-23), pink)
    for sx in (-1,1): a.ell((CX+sx*21-2,oy+9,CX+sx*21+3,oy+14), ramp('#5a3a08','#b8861c','#f0c040','#fff0a0'))
    arms(a, P, lace, .0, hands=True)
    for i in (0,1):      # рукава-фонарики
        x,y = P.sh[i]; m = lerp(P.sh[i],P.el[i],.22)
        a.ell((m[0]-11,m[1]-9,m[0]+11,m[1]+10), pink, tex=dots)
        q = lerp(P.sh[i],P.el[i],.55)
        a.limb([lerp(P.sh[i],P.el[i],.47), q], [10,11], lace)

def o_sport(a, P, expr, oy):   # спортивный костюм из 90-х
    d = P.dy
    teal = ramp('#0a2a30','#12706e','#1ea49a','#58d8c4')
    purp = ramp('#1c0c38','#47248a','#6838c0','#9868ec')
    white = ramp('#4a4a58','#c8c8d4','#f4f4fa','#ffffff')
    legs(a, purp, 102, (133,133), 16, 13, spread=1)
    for x,s in ((34,-1),(62,1)):
        a.line([(x,108),(x+s*1,131)], white[2], 1); a.line([(x+s*3,108),(x+s*4,131)], white[2], 1)
    for x in (39,57): a.box((x-6,132,x+6,137), teal)
    shoes(a, white, rgb('#e0502a'), xs=(37,59), y=140)
    for x in (37,59):
        for k in (0,2): a.line([(x-3,137+k),(x+3,137+k)], rgb('#1ea49a'))
    neck(a, d)
    def jt(x,y):
        yy = y-d
        if 78 + abs(x-48)//2 <= yy <= 83 + abs(x-48)//2: return rgb('#f4f4fa')
        if 84 + abs(x-48)//2 <= yy <= 88 + abs(x-48)//2: return rgb('#f4c020')
        if yy > 88 + abs(x-48)//2: return rgb('#6838c0')
    a.poly(torso_shape(d, 21, 17, 65, 105), teal, tex=jt)
    a.box((31,102,65,108), purp, rad=2)
    for x in range(34,64,3): a.line([(x,103),(x,107)], purp[1])
    a.poly([(39,59+d),(47,66+d),(47,70+d),(36,68+d)], purp); a.poly([(57,59+d),(49,66+d),(49,70+d),(60,68+d)], purp)
    a.line([(48,67+d),(48,101)], white[1], 2); a.box((46,76+d,49,82+d), white)
    a.box((35,99,52,110), ramp('#3a0a0a','#a02818','#e04828','#ff8858'), rad=4); a.line([(38,103),(49,103)], rgb('#ffd0a0'))
    head(a, CX, oy, expr)
    a.limb([(CX-20,oy-13),(CX,oy-17),(CX+20,oy-13)], [6,7,6], ramp('#3a0a0a','#a02818','#e04828','#ff8858'))
    a.line([(CX-17,oy-14),(CX,oy-17),(CX+17,oy-14)], white[2])
    def st(x,y): return None
    arms(a, P, teal, 1.0, (14,12,10), cuff=purp)
    for i in (0,1):
        for off in (-2,1):
            a.line([(P.sh[i][0]+off,P.sh[i][1]),(P.el[i][0]+off,P.el[i][1]),lerp((P.el[i][0]+off,P.el[i][1]),P.ha[i],.6)], white[2])

def o_vatnik(a, P, expr, oy):  # ватник, ушанка, валенки
    d = P.dy
    vat = ramp('#161a12','#3a4230','#535c42','#6e785a')
    fur = ramp('#2a1a10','#5a3e28','#80603e','#a88660')
    felt = ramp('#1c1c20','#44444c','#606068','#82828a')
    q = lambda x,y: vat[1] if (x % 7 == 0) else (vat[3] if x % 7 == 1 else None)
    furt = lambda x,y: fur[3] if rnd(x,y,2)>72 else (fur[1] if rnd(x,y,3)>75 else None)
    legs(a, ramp('#14141c','#2a2a38','#3c3c4e','#525266'), 102, (128,128), 17, 15, spread=2)
    for x in (38,58):
        a.poly([(x-8,123),(x+8,123),(x+7,138),(x+10*(1 if x>48 else -1)+ (0),143),(x+8,147),(x-8,147),(x-10,143),(x-7,138)], felt,
               tex=lambda x,y: felt[3] if rnd(x,y,5)>85 else None)
        a.line([(x-7,126),(x+7,126)], felt[0])
    neck(a, d)
    a.poly(torso_shape(d, 23, 21, 64, 112), vat, tex=q)
    a.line([(48,70+d),(48,111)], vat[0])
    for y in (77,88,99): a.box((44,y+d,52,y+3+d), ramp('#1a1008','#4a3018','#6a4828','#96703c'))
    a.box((29,98,67,103), ramp('#1a0c06','#3a2414','#583822','#7a5434')); a.box((44,97,52,104), ramp('#3a3a3a','#8a8a8a','#c8c8c8','#ffffff'))
    a.poly([(38,61+d),(48,71+d),(58,61+d),(66,68+d),(56,77+d),(48,72+d),(40,77+d),(30,68+d)], fur, tex=furt)
    head(a, CX, oy, expr)
    a.poly([(CX-24,oy-13),(CX-22,oy-29),(CX-10,oy-37),(CX+10,oy-37),(CX+22,oy-29),(CX+24,oy-13)], ramp('#161616','#34343a','#4a4a52','#686872'))
    for sx in (-1,1):
        a.poly([(CX+sx*17,oy-17),(CX+sx*27,oy-14),(CX+sx*29,oy+9),(CX+sx*23,oy+16),(CX+sx*19,oy+7)], fur, tex=furt)
        a.line([(CX+sx*24,oy+15),(CX+sx*22,oy+25)], fur[1])
    a.box((CX-22,oy-24,CX+22,oy-13), fur, rad=4, tex=furt)
    st = rgb('#d82828'); a.rect(CX-2,oy-20,CX+2,oy-18,st); a.rect(CX-1,oy-22,CX+1,oy-16,st); a.put(CX,oy-19,rgb('#f8d840'))
    arms(a, P, vat, 1.0, (16,15,13), tex=q, hands=False)
    for i in (0,1):
        x,y = P.ha[i]
        a.box((x-6,y-5,x+6,y+8), ramp('#3a0c0c','#7a1c1c','#a83030','#d05858'), rad=5)
        a.line([(x-5,y-2),(x+5,y-2)], rgb('#f4e8d0'))

def o_chicken(a, P, expr, oy):  # костюм курицы
    d = P.dy
    y_ = ramp('#7a4a08','#e0a820','#ffd838','#fff290')
    feat = lambda x,y: y_[1] if ((x + ((y-d)//6)*4) % 8 in (0,1) and (y-d)%6==0) or ((x + ((y-d)//6)*4)%8==2 and (y-d)%6==1) else None
    org = ramp('#6a2a04','#d86010','#ff9020','#ffc060')
    for x in (40,56):
        a.limb([(x,120),(x,140)], [7,6], org)
        for k in (-8,0,8): a.limb([(x,140),(x+k,146)], [5,4], org)
    neck(a, d)
    # капюшон позади головы
    a.ell((CX-27,oy-34,CX+27,oy+27), y_, tex=feat)
    a.ell((24,64+d,72,126), y_, tex=feat)
    a.ell((35,76+d,61,120), ramp('#b8861c','#ffe890','#fff4c0','#fffce8'))
    for y in (86,96,106):
        for x in (43,48,53): a.line([(x-2,y+d//1),(x,y+2),(x+2,y)], rgb('#e8c060'))
    head(a, CX, oy, expr, hair=True)
    a.poly([(CX-21,oy-10),(CX-22,oy-25),(CX-10,oy-34),(CX+10,oy-34),(CX+22,oy-25),(CX+21,oy-10),(CX+14,oy-17),(CX,oy-19),(CX-14,oy-17)], y_, tex=feat)
    comb = ramp('#4a0408','#a81018','#e02830','#ff7070')
    for x,h in ((-10,9),(-1,13),(8,9)): a.ell((CX+x-5,oy-33-h,CX+x+5,oy-29), comb)
    a.poly([(CX-9,oy-20),(CX+9,oy-20),(CX,oy-13)], org); a.line([(CX-7,oy-19),(CX+7,oy-19)], org[1])
    for sx in (-1,1):
        a.ell((CX+sx*13-3,oy-28,CX+sx*13+3,oy-22), ramp('#000000','#000000','#101010','#303030')); a.put(CX+sx*13-1,oy-26,rgb('#ffffff'))
    for i in (0,1):   # крылья
        s,e,h = P.sh[i],P.el[i],P.ha[i]; k = -1 if i==0 else 1
        a.limb([s,e,h],[15,17,9], y_, tex=feat)
        for t in (.15,.5,.85):
            p = lerp(s,e,t)
            a.poly([(p[0]+k*5,p[1]-4),(p[0]+k*13,p[1]+8),(p[0]+k*3,p[1]+5)], y_)
        hand(a, h, i)

def o_knight(a, P, expr, oy):   # рыцарь кастрюль
    d = P.dy
    met = ramp('#20242c','#6a7484','#9aa6b6','#dfe8f2')
    enam = ramp('#4a0a0a','#9a1c1c','#c83030','#ee6a5a')
    rub = ramp('#0a140a','#1c3a22','#2c5834','#58925c')
    legs(a, ramp('#1a2038','#2c3862','#3c4c84','#586aa8'), 102, (130,130), 14, 12, spread=2)
    for x in (37,59):
        a.box((x-7,122,x+7,144), rub, rad=2); a.box((x-9 if x<48 else x-7,138,x+7 if x<48 else x+9,146), rub, rad=3)
        a.line([(x-6,125),(x+6,125)], rub[3])
    for x in (37,59): a.ell((x-7,108,x+7,121), met); a.put(x,114,met[0])   # наколенники-крышки
    neck(a, d)
    a.poly(torso_shape(d, 20, 16, 65, 108), ramp('#3a2414','#7a5030','#a87448','#d09c68'), tex=lambda x,y: rgb('#8a5c38') if (y-d)%4==0 else None)
    a.box((32,69+d,64,103), met, rad=3, tex=lambda x,y: met[3] if (x-y)%17 in (0,1) else None)   # противень
    for x,y in ((35,72),(61,72),(35,100),(61,100)): a.put(x,y+(d if y<90 else 0),met[0]); a.put(x+1,y+(d if y<90 else 0),met[3])
    a.ell((41,77+d,55,91+d), enam); 
    for dx,dy in ((0,0),(-3,0),(3,0),(0,-3),(0,3)): a.put(48+dx,84+dy+d,rgb('#ffe060'))
    a.limb([(31,66+d),(65,104)], [4,4], ramp('#1a0c06','#3a2010','#5a3418','#80502c'))
    head(a, CX, oy, expr)
    a.box((CX-23,oy-38,CX+23,oy-13), enam, rad=5, tex=lambda x,y: rgb('#fff4e8') if ((x%10-4)**2+((y)%9-4)**2)<=3 else None)
    a.box((CX-25,oy-16,CX+25,oy-11), met, rad=2)
    for sx in (-1,1):
        a.box((CX+sx*26-4,oy-30,CX+sx*26+4,oy-23), ramp('#000000','#0c0c10','#1c1c22','#484854'), rad=2)
    a.box((CX-6,oy-43,CX+6,oy-38), met, rad=2)
    arms(a, P, met, .9, (13,11,10), tex=lambda x,y: met[1] if y%5==0 else None, cuff=enam)
    x,y = P.ha[0]                                                # щит-крышка
    a.ell((x-16,y-12,x+10,y+14), met); a.ell((x-11,y-7,x+5,y+9), ramp('#3a404a','#8a94a4','#b8c2d0','#ffffff'))
    a.ell((x-7,y-3,x+1,y+5), ramp('#000000','#101014','#24242c','#585864'))
    x,y = P.ha[1]                                                # половник
    a.line([(x+1,y+5),(x+9,y-34)], met[0], 5); a.line([(x+1,y+5),(x+9,y-34)], met[2], 3)
    a.ell((x+3,y-48,x+19,y-33), met); a.ell((x+6,y-46,x+16,y-40), (met[0],met[1],met[1],met[1]))
    hand(a, P.ha[1], 1, fist=True)

def o_cosmo(a, P, expr, oy):    # космонавт из фольги
    d = P.dy
    foil = ramp('#30384a','#8c9ab4','#c2cee0','#f2f8ff')
    def cr(x,y):
        v = rnd((x+y//2)//4,(y-d)//4,11)
        if v > 72: return foil[3]
        if v < 24: return foil[1]
    red = ramp('#4a0404','#a81010','#e02828','#ff7858')
    legs(a, foil, 102, (132,132), 18, 16, tex=cr, spread=3)
    for x in (36,60):
        a.box((x-9,130,x+9,146), ramp('#101014','#2a2a34','#44444e','#70707c'), rad=5)
        a.box((x-9,129,x+9,133), red); a.line([(x-9,143),(x+9,143)], rgb('#101014'), 2)
    neck(a, d)
    a.poly(torso_shape(d, 23, 18, 64, 108), foil, tex=cr)
    a.box((35,74+d,61,94+d), ramp('#1a1a22','#4a4a58','#6a6a7a','#9a9aaa'), rad=3)
    for x,c in ((40,'#ff4040'),(48,'#40e060'),(56,'#40a0ff')): a.ell((x-3,78+d,x+2,83+d), (INK,rgb(c),rgb(c),rgb('#ffffff')))
    a.rect(39,86+d,57,90+d,rgb('#183818')); a.line([(40,89+d),(44,87+d),(48,89+d),(52,86+d),(56,88+d)], rgb('#60ff80'))
    a.limb([(36,90+d),(30,104),(42,106)], [4,4,4], red); a.limb([(60,90+d),(68,102),(56,107)], [4,4,4], red)
    a.box((33,99,63,105), red)
    head(a, CX, oy, expr)
    # банка-шлем
    glass = Art(W,H)
    glass.ell((CX-27,oy-37,CX+27,oy+22), ((rgb('#d8f4ff')),rgb('#a0d8f0',40),rgb('#c0ecff',28),rgb('#ffffff',60)))
    a.paste(glass,0,0)
    a.line([(CX-22,oy-16),(CX-18,oy-27),(CX-10,oy-32)], rgb('#ffffff',220), 2)
    a.line([(CX+21,oy+2),(CX+19,oy+10)], rgb('#ffffff',160), 2)
    a.box((CX-18,oy+19,CX+18,oy+26), foil, rad=2, tex=lambda x,y: foil[1] if x%3==0 else None)
    a.line([(CX+14,oy-34),(CX+19,oy-44)], foil[0], 2); a.ell((CX+16,oy-49,CX+23,oy-42), red)
    arms(a, P, foil, 1.0, (15,14,12), tex=cr, cuff=red, hands=False)
    for i in (0,1):
        x,y = P.ha[i]
        a.box((x-6,y-4,x+6,y+8), ramp('#4a2a04','#c87810','#f8a828','#ffd870'), rad=4)

def o_bomber(a, P, expr, oy):  # фирменный лук Влада: стёганый бомбер и водолазка
    d = P.dy
    bl = ramp('#050507','#17171d','#25252d','#40404c')
    def mono(x,y):
        u, v = (x + (y-d)) % 8, (x - (y-d)) % 8
        if u == 0 or v == 0: return rgb('#141419')
        if u == 4 and v in (3,4,5): return rgb('#4a4a58')
    jeans = ramp('#08080c','#1a1a22','#26262f','#3a3a46')
    legs(a, jeans, 102, (138,138), 13, 10, xs=(41,55), spread=2)
    a.line([(40,112),(38,134)], jeans[3]); a.line([(56,112),(58,134)], jeans[3])
    shoes(a, ramp('#101014','#c4c4cc','#ececf2','#ffffff'), rgb('#2a2a30'), xs=(37,59), y=140)
    neck(a, d)
    a.poly(torso_shape(d, 22, 17, 65, 106), bl, tex=mono)
    a.poly([(41,66+d),(55,66+d),(52,104),(44,104)], ramp('#000000','#0b0b0f','#131319','#23232c'))
    a.box((41,58+d,55,68+d), ramp('#000000','#0e0e12','#17171e','#2c2c36'), rad=2, tex=lambda x,y: rgb('#08080a') if x%3==0 else None)
    for sx in (-1,1):
        a.poly([(CX+sx*7,64+d),(CX+sx*13,65+d),(CX+sx*8,74+d),(CX+sx*5,88+d),(CX+sx*4,72+d)], ramp('#000000','#101014','#1c1c23','#383844'))
        for y in range(73,105,2): a.put(CX+sx*5+(sx>0)*0, y+d if y<100 else y, rgb('#c8ccd4'))
    a.box((30,103,66,109), ramp('#000000','#101015','#1a1a21','#30303a'), rad=2, tex=lambda x,y: rgb('#09090c') if x%3==0 else None)
    head(a, CX, oy, expr)
    arms(a, P, bl, 1.0, (15,14,11), tex=mono, cuff=ramp('#000000','#0c0c10','#16161c','#282832'))

def o_store(a, P, expr, oy):   # форма продавца: поло, синий жилет, фартук, кепка, бейдж
    d = P.dy
    polo = ramp('#4a4a58','#c4c8d4','#eef0f6','#ffffff')
    vest = ramp('#0a1438','#1c3474','#2a4ca4','#4c74d0')
    yel = ramp('#5a4004','#c89410','#f4c428','#ffe478')
    trou = ramp('#0c0c10','#22222a','#32323c','#484854')
    legs(a, trou, 102, (138,138), 14, 11, xs=(41,55), spread=2)
    shoes(a, ramp('#000000','#141418','#26262e','#585866'), rgb('#000000'), xs=(37,59), y=140)
    neck(a, d)
    a.poly(torso_shape(d, 19, 15, 65, 106), polo)
    for sx in (-1,1):
        a.poly([(CX+sx*7,64+d),(CX+sx*18,69+d),(CX+sx*15,82+d),(CX+sx*16,106),(CX+sx*2,106),(CX+sx*2,88+d)], vest)
        a.line([(CX+sx*7,66+d),(CX+sx*2,88+d),(CX+sx*2,104)], yel[2], 2)
    a.poly([(41,63+d),(48,72+d),(44,75+d),(38,67+d)], polo); a.poly([(55,63+d),(48,72+d),(52,75+d),(58,67+d)], polo)
    a.box((34,98,62,122), ramp('#0a1438','#162a60','#203c88','#3a5cb0'), rad=2)     # фартук
    a.line([(33,99),(63,99)], yel[2], 2); a.box((40,106,56,115), vest); a.line([(48,106),(48,115)], vest[0])
    a.line([(51,104),(53,112)], rgb('#e04040'), 2)                                   # ручка
    a.box((53,79+d,64,87+d), ramp('#303038','#c8ccd4','#ffffff','#ffffff'))          # бейдж
    a.line([(55,82+d),(62,82+d)], INK); a.line([(55,85+d),(59,85+d)], rgb('#8890a0'))
    head(a, CX, oy, expr)
    a.poly([(CX-20,oy-19),(CX-18,oy-32),(CX-6,oy-38),(CX+10,oy-37),(CX+20,oy-30),(CX+21,oy-19)], vest)
    a.box((CX-22,oy-21,CX+25,oy-16), yel, rad=2)
    a.ell((CX-4,oy-32,CX+5,oy-25), polo)
    arms(a, P, polo, .42, (13,11,9))

GSKIN = ramp('#143a14', '#3f8a34', '#62b446', '#8cd864')

def o_green(a, P, expr, oy):    # новогодний костюм: зелёная пижама и зелёное лицо
    global SKIN
    d = P.dy
    pj = ramp('#06300e','#2a8a3a','#40ac50','#68d070')
    trim = ramp('#1a4a24','#a8e0a8','#d4f8d4','#ffffff')
    tex = lambda x,y: rgb('#268236') if x % 6 == 0 else (rgb('#58c464') if x % 6 == 1 else None)   # полоска
    legs(a, pj, 102, (137,137), 18, 17, tex=tex, spread=2)
    for x in (37,59):
        a.line([(x-9,135),(x+8,135)], trim[2], 2)
        a.box((x-9,137,x+9,147), ramp('#04200a','#14602a','#1f8238','#3cac52'), rad=5)     # мягкие тапки
        a.line([(x-5,139),(x+5,139)], trim[1])
    skin, SKIN = SKIN, GSKIN
    neck(a, d)
    SKIN = skin
    a.poly(torso_shape(d, 20, 18, 65, 110), pj, tex=tex)
    a.line([(48,70+d),(48,108)], pj[1])
    for y in (77,87,97): a.ell((46,y+d,50,y+4+d), trim)
    a.poly([(41,64+d),(48,72+d),(45,77+d),(34,72+d),(35,66+d)], trim)
    a.poly([(55,64+d),(48,72+d),(51,77+d),(62,72+d),(61,66+d)], trim)
    a.box((53,82+d,63,92+d), pj); a.line([(53,84+d),(63,84+d)], trim[2])
    # лицо в зелёной краске: рисуем голову отдельно и докрашиваем розовые детали
    face = Art(W, H)
    skin, SKIN = SKIN, GSKIN
    head(face, CX, oy, expr)
    SKIN = skin
    swap = {rgb('#b98578'): rgb('#4e9a3c'), rgb('#e39a88'): rgb('#74c454'), rgb('#d0807a'): rgb('#5ca848'),
            rgb('#c4706c'): rgb('#4c9440')}
    for y in range(H):
        for x in range(W):
            p = face.px[x,y]
            if p in swap: face.px[x,y] = swap[p]
            elif p[3] == 255 and p[0] > 150 and p[0] > p[1] + 20 and p[1] > 90 and p[2] > 70:    # румянец
                face.px[x,y] = GSKIN[2]
    a.paste(face, 0, 0)
    arms(a, P, pj, 1.0, (14,13,12), tex=tex, cuff=trim)

OUTFITS = {'green':o_green,'store':o_store,'bomber':o_bomber,'rags':o_rags,'pajama':o_pajama,'dior':o_dior,'armani':o_armani,'dress':o_dress,
           'sport':o_sport,'vatnik':o_vatnik,'chicken':o_chicken,'knight':o_knight,'cosmo':o_cosmo}

TOP = 14   # запас сверху под шапки и гребни

def render(oid, frame):
    name, expr, pose, dy, hop, sx = frame
    a = Art(W, H)
    P = Pose(pose, dy)
    OUTFITS[oid](a, P, expr, 39+dy)
    out = Art(W, H+TOP+4)
    out.im.alpha_composite(a.im, (max(sx,0), TOP - hop + 4), (max(-sx,0), 0))
    out.px = out.im.load()
    return out

def build():
    os.makedirs(os.path.join(OUT,'clothes'), exist_ok=True)
    for oid in OUTFITS:
        sheet = Art(W*len(FRAMES), H+TOP+4)
        for i,f in enumerate(FRAMES):
            sheet.paste(render(oid,f), i*W, 0)
        sheet.save(os.path.join(OUT,'clothes',oid+'.png'))
    # отдельные портреты эмоций
    faces = ['idle','blink','joy','sad','angry','surprise','eat','chew','sleep','disgust']
    fs = Art(64*len(faces), 64)
    for i,e in enumerate(faces):
        t = Art(64,64); head(t, 32, 36, e); fs.paste(t, i*64, 0)
    fs.save(os.path.join(OUT,'characters','vlad_faces.png'))

if __name__ == '__main__':
    build()
    from PIL import Image
    sheet = Image.new('RGBA', (W*5, (H+18)*2), (110,100,90,255))
    for i,oid in enumerate(OUTFITS):
        sheet.alpha_composite(render(oid, FRAMES[0]).im, ((i%5)*W, (i//5)*(H+18)))
    sheet.resize((sheet.width*3, sheet.height*3), 0).save('/tmp/outfits.png')
