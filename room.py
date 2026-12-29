"""Квартира (640x480), одеяло, тараканы, еда, предметы и значки интерфейса."""
import os, math
from pix import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
RW, RH, FLOOR = 640, 480, 315
WOOD  = ramp('#1e0f08','#4a2a18','#6b4026','#8c5a36')
DWOOD = ramp('#160a06','#341c10','#4e2c18','#6a4024')
IRON  = ramp('#0e0e10','#2a2a30','#44444c','#74747e')
CLOTH = ramp('#2a1a1a','#8a8478','#aaa496','#c4beae')

def speck(base_list, s=0, p=88):
    def t(x,y):
        v = rnd(x,y,s)
        if v > p: return rgb(base_list[0])
        if v < 100-p: return rgb(base_list[1])
    return t

def wall(a):
    # обои: выцветшие полосы с букетиками
    for y in range(FLOOR):
        for x in range(RW):
            k = x % 28
            c = '#8d8058' if k < 14 else '#837750'
            if k in (13,27): c = '#6f6444'
            if rnd(x,y,1) > 93: c = '#7d714c'
            a.put(x,y,rgb(c))
    for j,y in enumerate(range(150,FLOOR-10,26)):
        for x in range(6 + (j%2)*14, RW, 28):
            a.rect(x-1,y-1,x+1,y+1,rgb('#a26a52'))
            for dx,dy in ((0,-3),(3,0),(-3,0),(0,3)): a.put(x+dx,y+dy,rgb('#b0806a'))
            for dx,dy in ((-2,5),(-1,4),(2,5),(1,4),(0,6),(0,7)): a.put(x+dx,y+dy,rgb('#5c6a42'))
    # потолок и плинтус-бордюр
    for y in range(0,142):
        for x in range(RW):
            c = '#77705f' if rnd(x//3,y//3,2) < 90 else '#6c6554'
            a.put(x,y,rgb(c))
    a.rect(0,142,RW,146,rgb('#4a3a28')); a.rect(0,147,RW,148,rgb('#a08a5c'))
    # жёлтые разводы от соседей
    for cx,cy,rx,ry in ((190,120,54,26),(470,150,30,40),(95,190,30,22),(560,230,40,30)):
        for y in range(cy-ry,cy+ry):
            for x in range(cx-rx,cx+rx):
                d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2 + (rnd(x//4,y//4,7)-50)/260
                if 0.78 < d < 1: a.put(x,y,rgb('#5a3f18',120))
                elif d <= 0.78: a.put(x,y,rgb('#8a6420',55))
    # ободранные куски: штукатурка и старые газеты
    def peel(pts, news=False):
        def t(x,y):
            if news:
                if y % 4 == 0 and rnd(x//3,y,3) > 25: return rgb('#6e6858')
                if (x//22 + y//13) % 3 == 0 and y % 13 < 4: return rgb('#4a463c')
            elif rnd(x,y,5) > 86: return rgb('#8a847a')
        a.poly(pts, ramp('#3c3222','#8c877a','#b4ae9c','#d0c9b4') if news else ramp('#3c3222','#8a8274','#a59d8c','#bcb4a2'), tex=t)
        x,y = pts[0]; x2,y2 = pts[1]
        a.poly([(x,y),(x2,y2),((x+x2)//2+8,(y+y2)//2+15)], ramp('#3c3222','#a8976a','#c4b384','#dccb9a'))
    peel([(118,148),(150,148),(146,172),(152,186),(134,180),(126,196),(120,170)])
    peel([(300,150),(346,148),(340,166),(350,178),(322,174),(312,188),(304,170)], True)
    peel([(424,262),(442,250),(440,290),(448,314),(420,314),(428,292)], True)
    peel([(520,160),(552,170),(540,200),(556,220),(524,214),(512,188)])
    peel([(60,260),(86,252),(80,280),(92,300),(64,296)])
    for crack in ([(356,150),(362,166),(358,176),(368,190),(366,204)], [(140,196),(132,214),(136,224),(128,238)], [(500,240),(514,252),(510,266),(522,280)]):
        a.line(crack, rgb('#3a3020'))
    # паутина в углу
    for ang in range(0,91,15):
        r = math.radians(ang); a.line([(100,148),(100+44*math.cos(r),148+44*math.sin(r))], rgb('#e8e4d8',90))
    for rr in (12,22,32,42):
        a.line([(100+rr*math.cos(math.radians(g)),148+rr*math.sin(math.radians(g))) for g in range(0,91,15)], rgb('#e8e4d8',90))
    a.ell((118,168,124,173), ramp('#000000','#101010','#202020','#444444'))
    for k in (-1,1):
        for j in (0,2,4): a.line([(121,170),(121+k*6,167+j)], rgb('#101010'))

def floor(a):
    for y in range(FLOOR, RH):
        row = int(((y-FLOOR)**0.78)//4.2)
        for x in range(RW):
            px = int((x-320) * 240/(y-FLOOR+180))
            board = (px + row*37) // 46
            c = ['#6a4526','#5e3c22','#74502e','#553620'][rnd(board,row,3)%4]
            if (px + row*37) % 46 == 0: c = '#2e1a0e'
            elif int(((y-1-FLOOR)**0.78 if y > FLOOR else 0)//4.2) != row: c = '#2e1a0e'
            elif rnd(px//7, y, 4) > 82: c = '#4a2e1a'
            elif rnd(x,y,6) > 95: c = '#8a6440'
            a.put(x,y,rgb(c))
    for cx,cy,rx,ry,col in ((250,400,34,9,'#1e140a'),(420,372,26,8,'#2a2408'),(180,440,40,10,'#1a1008'),(470,430,30,9,'#3a1810'),(345,452,22,6,'#242810')):
        for y in range(cy-ry,cy+ry):
            for x in range(cx-rx,cx+rx):
                d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2 + (rnd(x//3,y//2,9)-50)/150
                if d < 1: a.put(x,y,rgb(col,120))
    a.rect(0,FLOOR-7,RW,FLOOR-1,rgb('#4a2c1a')); a.rect(0,FLOOR-7,RW,FLOOR-7,rgb('#80603e')); a.rect(0,FLOOR,RW,FLOOR+2,rgb('#1e1008'))
    # крысиная нора
    a.ell((300,300,318,322), ramp('#2a180c','#080404','#100808','#100808')); a.rect(297,315,321,317,rgb('#1e1008'))
    a.put(306,310,rgb('#ff4040')); a.put(311,310,rgb('#ff4040'))

def carpet(a):
    x0,y0,x1,y1 = 150,190,272,262
    def t(x,y):
        cx, cy = (x0+x1)//2, (y0+y1)//2
        dx, dy = abs(x-cx), abs(y-cy)
        if x < x0+8 or x > x1-8 or y < y0+8 or y > y1-8:
            return rgb('#d8b060') if ((x//3)+(y//3))%2==0 else rgb('#4a1a16')
        d = dx//2 + dy
        if d % 11 < 2: return rgb('#e0bc6c')
        if d % 11 < 4: return rgb('#23405a')
        if (dx%14<3 and dy%10<3): return rgb('#d8b060')
    a.box((x0,y0,x1,y1), ramp('#2a0c0a','#6a1c18','#8a2a22','#a84434'), tex=t)
    for x in range(x0+2,x1,4): a.line([(x,y1+1),(x,y1+5)], rgb('#b89850'))
    for x in (x0+2,x1-2): a.ell((x-2,y0-2,x+2,y0+2), IRON)

def bed(a):
    for x in (126,292):                                    # спинки
        top = 248 if x < 200 else 272
        for dx in (-3,13 if x < 200 else 10):
            px = x + (dx if x < 200 else dx-6)
            a.box((px-2,top,px+2,340), IRON); a.ell((px-4,top-7,px+4,top+1), ramp('#20180a','#7a6030','#a88848','#e0c884'))
        a.box((x-5,top+6,x+9 if x<200 else x+5,top+10), IRON); a.box((x-5,top+26,x+9 if x<200 else x+5,top+29), IRON)
    a.box((132,306,290,316), IRON)
    stripes = lambda x,y: rgb('#6a7490') if x % 10 < 3 else (rgb('#7a6428',255) if ((x-214)/17)**2+((y-297)/6)**2 < 1 else None)
    a.box((130,289,292,308), CLOTH, rad=5, tex=stripes)
    a.ell((134,269,182,293), ramp('#3a342a','#a8a294','#cac4b4','#e2ddd0'), tex=lambda x,y: rgb('#a89458') if ((x-166)/8)**2+((y-282)/4)**2<1 else None)
    a.line([(146,277),(156,283),(170,279)], rgb('#8a8476'))
    a.line([(196,308),(200,316),(194,322),(200,328)], rgb('#b8b8c0'))    # пружина
    a.poly([(262,290),(292,292),(294,322),(284,318),(278,326),(268,314),(258,312)], ramp('#1a1a14','#4a4a34','#66664a','#828262'), tex=speck(['#5a5a40','#747456'],2))

def _sky(sky, house, orb, moon=False, stars=False, sun=None, lit='#e8b848', pane='#141824', share=55):
    return dict(sky=sky, house=house, orb=orb, moon=moon, stars=stars, sun=sun, lit=lit, pane=pane, share=share)

SKIES = {
    'night':   _sky(('#0c1020','#10162c','#1a2442','#2a3858'), '#0a0c14', (402,192), moon=True, stars=True),
    'dawn':    _sky(('#4a3058','#8a5478','#d88a80','#f4b890'), '#2a2034', (360,226), sun=('#c86048','#f09060','#ffc888','#fff0c0'), share=80),
    'morning': _sky(('#4a80b0','#80b4d8','#a8d4ec','#d0ecf8'), '#5a6478', (362,202), sun=('#c89838','#f4d058','#fff088','#fffcd0'), lit='#a8c4d8', pane='#3a4458', share=60),
    'day':     _sky(('#2868b0','#4898e0','#6cb8f4','#a0d8ff'), '#6c7488', (388,188), sun=('#d8a828','#ffe048','#fff890','#ffffe0'), lit='#b8d8ec', pane='#465068', share=60),
    'sunset':  _sky(('#5a1c38','#b04838','#f08838','#ffc050'), '#301820', (400,224), sun=('#a82820','#e85028','#ff8840','#ffc870'), share=70),
    'evening': _sky(('#1a1838','#2c2858','#48407c','#6c5c98'), '#141024', (404,200), moon=True, share=40),
}

def moved(a, fn, dx, dy):
    """Рисует предмет на отдельном слое и кладёт со сдвигом."""
    from PIL import Image
    tmp = Art(RW,RH); fn(tmp)
    layer = Image.new('RGBA', (RW,RH), (0,0,0,0))
    layer.paste(tmp.im, (dx,dy))
    a.im.alpha_composite(layer)

def window(a, p=None):
    p = p or SKIES['night']
    a.box((352,180,428,268), ramp('#2a1a0c','#8a8070','#aaa290','#c8c0ac'))
    def sky(x,y):
        if p['stars'] and rnd(x,y,8) > 98 and y < 215: return rgb('#e8e8ff')
    a.box((358,186,422,262), ramp(*p['sky']), tex=sky)
    ox, oy = p['orb']
    if p['moon']:
        a.ell((ox,oy,ox+12,oy+12), ramp('#a89860','#d8c880','#f4e8a8','#fffcd8')); a.ell((ox+4,oy-2,ox+16,oy+10), ramp(*[p['sky'][2]]*4))
    else:
        a.ell((ox,oy,ox+14,oy+14), ramp(*p['sun']))
    for bx,bw,bh in ((358,22,34),(381,18,48),(400,22,28)):
        a.rect(bx,262-bh,bx+bw,262,rgb(p['house']))
        for y in range(266-bh,258,7):
            for x in range(bx+3,bx+bw-2,6):
                a.rect(x,y,x+2,y+3,rgb(p['lit'] if rnd(x,y,12) > p['share'] else p['pane']))
    a.rect(389,186,391,262,rgb('#aaa290')); a.rect(358,214,422,216,rgb('#aaa290'))
    a.line([(360,188),(376,206),(372,214)], rgb('#c8d8f0',160))
    a.poly([(394,228),(418,224),(420,252),(396,256)], ramp('#3a2408','#7a5a28','#9a7838','#b89850'))   # картонка в разбитом стекле
    a.line([(392,224),(422,256)], rgb('#c8c090'), 2)
    cur = ramp('#1e0c10','#4a2030','#6a3040','#86485a')
    fold = lambda x,y: rgb('#4a2030') if x%7 < 2 else (rgb('#c8a060') if (x%11,y%13)==(5,6) else None)
    a.poly([(344,176),(366,176),(362,220),(368,252),(360,268),(356,258),(350,272),(344,262)], cur, tex=fold)
    a.poly([(418,176),(436,176),(438,240),(430,234),(428,250),(420,230),(422,206)], cur, tex=fold)
    a.box((340,172,440,177), IRON)
    a.box((346,266,434,272), ramp('#2a1a0c','#90887a','#b8b09c','#d8d0bc'))
    # банка с окурками и мёртвый фикус
    a.box((366,254,378,266), ramp('#203830','#4a7a68','#70a490','#b0d8c8'))
    for k in (-3,0,3): a.line([(372+k,256),(372+k*2,250)], rgb('#d8d0c0'))
    a.box((404,256,418,267), ramp('#3a1808','#7a3818','#a05028','#c07040'))
    a.line([(411,256),(410,242),(404,234)], rgb('#5a4020'), 2); a.line([(410,246),(419,238)], rgb('#5a4020'))
    a.ell((414,236,421,241), ramp('#2a1c08','#6a4a18','#8a6428','#a88038'))

def radiator(a):
    for x in range(356,424,8):
        a.box((x,278,x+6,308), ramp('#22201c','#76726a','#98948a','#b8b4a8'), rad=3, tex=speck(['#8a5a30','#98948a'],11,90))
    a.box((354,284,426,287), IRON); a.box((420,306,424,316), IRON)

def fridge(a):
    """Холодильник «Саратов»: ржавый, с магнитом. На нём стоит радио."""
    white = ramp('#3a3830','#a8a696','#d0cebc','#e8e6d6')
    rust = speck(['#8a5a30','#e8e6d6'],51,95)
    a.box((358,252,412,342), white, rad=4, tex=rust)
    a.line([(360,277),(410,277)], rgb('#3a3830'), 2)
    for y0,y1 in ((260,271),(284,306)): a.box((364,y0,368,y1), IRON)
    a.box((380,261,398,267), ramp('#1a1a20','#6a6c78','#9a9ca8','#c8cad4'))
    a.rect(388,288,396,296,rgb('#c02830')); a.rect(390,290,394,292,rgb('#f0d880'))
    a.poly([(376,312),(398,310),(399,326),(377,328)], ramp('#4a463c','#c8c2ac','#ece6d0','#fffcec'))
    for y in (316,320,324): a.line([(379,y),(395,y-1)], rgb('#4a4438'))
    for x in (361,402): a.box((x,342,x+7,348), IRON)

def radio(a):
    """Радиоприёмник на холодильнике."""
    a.line([(399,229),(411,204)], IRON[3]); a.ell((409,201,413,205), IRON)
    a.box((360,227,410,251), ramp('#140a04','#5a3418','#7c4c26','#9e6a3a'), rad=4)
    a.box((364,231,386,247), ramp('#1a140c','#4a4434','#66604c','#847e68'))
    for y in range(234,246,3): a.line([(366,y),(384,y)], rgb('#1a140c'))
    a.box((390,231,406,238), ramp('#3a2808','#c8b070','#e8d490','#fff0b8')); a.line([(397,232),(397,237)], rgb('#c02020'))
    for x in (390,400): a.ell((x,241,x+6,247), ramp('#000000','#1c1c20','#38383e','#9a9aa4'))

def wardrobe(a):
    a.box((442,178,518,338), DWOOD)
    grain = lambda x,y: rgb('#5a341e') if (x*3 + rnd(x//2,y//23,3)) % 13 == 0 else None
    a.box((446,188,479,306), WOOD, tex=grain); a.box((481,188,514,306), WOOD, tex=grain)
    a.box((438,172,522,182), WOOD); a.box((446,310,514,332), WOOD); 
    for x in (449,507): a.box((x,338,x+7,346), DWOOD)
    a.box((452,196,474,268), ramp('#1a100a','#5a7478','#7a9a9c','#b0ccc8'))
    a.line([(455,226),(470,200)], rgb('#e0f4f0',150), 2); a.line([(462,212),(468,232),(458,246),(466,262)], rgb('#2a3a3c')); a.line([(468,232),(473,240)], rgb('#2a3a3c'))
    for x in (475,485): a.box((x-2,244,x+2,256), ramp('#3a2808','#a08028','#d0ac48','#f0d880'))
    a.box((487,200,509,240), ramp('#20140a','#b8a878','#d8c898','#ece0b8'))       # плакат
    a.ell((492,206,504,218), SK if False else ramp('#5a2a1a','#b86848','#d89070','#f0b898')); a.rect(491,222,505,226,rgb('#a02820')); a.rect(493,230,503,232,rgb('#3a3028'))
    a.line([(481,306),(514,296)], rgb('#160a06'))
    a.poly([(478,308),(486,308),(490,326),(484,322),(480,330)], ramp('#1a2038','#3a4870','#52649a','#7486b8'))    # торчащая штанина
    a.box((452,150,500,172), ramp('#2a1c0c','#6a4c28','#8c6a3a','#aa8850'), rad=2); a.line([(452,160),(500,160)], rgb('#3a2810')); a.rect(472,151,480,171,rgb('#b8a070'))
    a.box((480,138,506,150), ramp('#101820','#2a4054','#3c5a74','#5a7c98'), rad=3)

def cuckoo(a):
    a.box((288,170,308,194), WOOD); a.poly([(284,172),(298,158),(312,172)], DWOOD)
    a.ell((292,174,304,186), ramp('#2a1a0c','#c8c0a8','#e8e0c8','#fffae8')); a.line([(298,180),(298,176)], rgb('#181008')); a.line([(298,180),(302,182)], rgb('#181008'))
    for x,l in ((294,20),(303,30)): a.line([(x,194),(x,194+l)], IRON[2]); a.ell((x-3,194+l,x+3,204+l), IRON)
    a.ell((294,160,302,167), ramp('#2a1808','#8a6a30','#b08c48','#d8b870'))

def calendar(a):
    a.box((330,196,348,226), ramp('#3a2a18','#c8c0a0','#e4dcc0','#f4eed8')); a.rect(332,198,346,206,rgb('#a03020'))
    for y in range(209,224,3):
        for x in range(333,346,3): a.put(x,y,rgb('#3a3028'))
    a.line([(338,214),(343,219)], rgb('#c02020')); a.line([(343,214),(338,219)], rgb('#c02020'))

def decor(a):
    moved(a, cuckoo, -166, 4); moved(a, calendar, -90, -46)
    a.box((196,146,232,186), ramp('#3a2408','#8a6820','#b89030','#e0bc58'))
    a.box((201,151,227,181), ramp('#1a140c','#4a4434','#66604c','#847e68'))
    a.ell((208,155,220,169), ramp('#2a2018','#8a7a60','#aa987a','#c4b294')); a.ell((204,169,224,190), ramp('#101010','#202028','#30303a','#484854'))
    a.rect(201,182,227,186,rgb('#b89030'))
    for x in (210,216): a.put(x,161,rgb('#100808'))
    a.line([(209,165),(212,163),(214,165),(216,163),(219,165)], rgb('#2a1a10'), 2)
    # розетка с проводом, выключатель
    a.box((536,262,548,274), CLOTH); a.put(540,267,rgb('#101010')); a.put(544,267,rgb('#101010'))
    a.line([(542,272),(536,290),(544,300),(532,314),(520,330),(498,348),(470,346),(432,336)], rgb('#141414'))
    a.line([(538,262),(546,248),(552,254)], rgb('#c05030'))

def bottle(a,x,y,col):
    g = ramp('#0a1a0a',*col)
    a.box((x-4,y-14,x+4,y), g, rad=2); a.box((x-2,y-20,x+2,y-13), g); a.rect(x-3,y-9,x+3,y-5,rgb('#d8d0b0')); a.put(x-2,y-12,rgb('#ffffff',160))
def lying(a,x,y,col):
    g = ramp('#0a1a0a',*col); a.box((x,y-4,x+14,y+4), g, rad=3); a.box((x+13,y-2,x+20,y+2), g); a.line([(x+2,y-2),(x+10,y-2)], rgb('#ffffff',130))
def can(a,x,y):
    a.box((x-5,y-9,x+5,y), ramp('#20242a','#70767e','#a0a8b0','#e0e6ee')); a.rect(x-4,y-6,x+4,y-3,rgb('#b83828'))
    a.poly([(x-3,y-9),(x+6,y-14),(x+8,y-12),(x+1,y-9)], IRON)
def paper(a,x,y,r=6):
    a.poly([(x-r,y),(x-r+2,y-r),(x+1,y-r+2),(x+r-1,y-r),(x+r,y-1),(x+2,y+1)], ramp('#4a463c','#b4ae9a','#dcd6c2','#f4eede'))
    a.line([(x-2,y-r+2),(x,y-1),(x+3,y-3)], rgb('#8a8472'))
def bag(a,x,y,r=18):
    g = ramp('#050806','#141c18','#222e28','#3e5248')
    a.poly([(x-r,y),(x-r-2,y-r*.6),(x-r*.6,y-r*1.2),(x-4,y-r*1.35),(x-7,y-r*1.75),(x,y-r*1.55),(x+7,y-r*1.8),(x+4,y-r*1.3),(x+r*.7,y-r*1.1),(x+r+2,y-r*.5),(x+r,y),(x,y+3)], g)
    a.line([(x-r*.5,y-r*.9),(x-r*.2,y-r*.3)], g[3], 2); a.line([(x+3,y-r*1.1),(x+r*.6,y-r*.4)], g[3])
def sock(a,x,y):
    a.poly([(x,y-12),(x+6,y-12),(x+7,y-3),(x+14,y-2),(x+14,y+3),(x+2,y+3)], ramp('#2a241c','#8a8268','#aca488','#c8c0a4'), tex=speck(['#7a6a40','#98906c'],4,80))
    a.rect(x+1,y-11,x+5,y-9,rgb('#a03828'))
def fishbone(a,x,y):
    c = rgb('#e8e0c8'); a.line([(x,y),(x+22,y)], c)
    for k in range(4,18,4): a.line([(x+k,y-4),(x+k+2,y),(x+k,y+4)], c)
    a.poly([(x+20,y-4),(x+28,y),(x+20,y+4)], ramp('#4a4638','#c8c0a8','#e8e0c8','#ffffff')); a.put(x+22,y-1,rgb('#201810'))
    a.line([(x,y),(x-5,y-4)], c); a.line([(x,y),(x-5,y+4)], c)

def trash(a):
    bag(a,540,372,22); bag(a,568,388,17); bag(a,96,362,19)
    bottle(a,118,372,('#1e4a24','#2e6a34','#58a060')); bottle(a,129,376,('#4a2808','#6a3c10','#a06828')); bottle(a,442,358,('#1e4a24','#2e6a34','#58a060'))
    lying(a,205,362,('#1e4a24','#2e6a34','#58a060')); lying(a,398,420,('#4a2808','#6a3c10','#a06828')); lying(a,150,416,('#203848','#30586c','#6098b0'))
    can(a,234,348); can(a,512,398); can(a,265,436)
    for x,y,r in ((188,386,7),(391,366,5),(470,386,8),(226,424,5),(365,436,6),(98,402,6),(528,420,5)): paper(a,x,y,r)
    sock(a,246,372); sock(a,440,410)
    fishbone(a,366,398); fishbone(a,120,448)
    # кастрюля с чем-то живым и стопка газет
    a.box((486,352,514,370), ramp('#1a1c22','#5a626e','#848e9c','#c0cad6'), rad=3); a.ell((486,348,514,357), ramp('#1a1c22','#3a4a20','#566a2c','#7a903c'))
    a.ell((494,349,499,353), ramp('#20280c','#90a040','#b0c050','#e0f080')); a.put(502,352,rgb('#e0f080'))
    for i in range(6): a.box((540-(i%2)*3,338-i*4,574-(i%3)*2,342-i*4), ramp('#2a261c','#a89c74','#c8bc90','#e0d4a8'))
    a.poly([(160,336),(178,334),(184,342),(164,346)], ramp('#20160c','#8a6a38','#aa8850','#c8a868'))
    a.line([(166,338),(176,340)], rgb('#5a3c18'))
    a.ell((330,392,344,398), ramp('#2a1808','#8a5a20','#b07c30','#d8a850'))  # объедки
    a.line([(337,394),(346,388)], rgb('#e8e0c8'), 2)

def lamp(a):
    a.line([(268,0),(268,150),(266,176),(268,186)], rgb('#14100c'), 2)
    a.box((264,185,272,193), IRON)
    a.ell((260,191,276,210), ramp('#8a6a10','#e8c048','#ffe478','#fffbd0'))
    a.line([(265,200),(267,196),(269,200),(271,196)], rgb('#b87810'))
    for k in (262,273): a.put(k,203,rgb('#201008'))
    a.line([(330,146),(332,162),(326,170)], rgb('#14100c'))   # торчащий провод

def door(a):
    a.box((54,176,112,318), DWOOD)
    grain = lambda x,y: rgb('#4a2c1a') if (x*5 + rnd(x//2,y//19,41)) % 11 == 0 else None
    a.box((59,181,107,315), ramp('#160a06','#4a2c1a','#66422a','#86603e'), tex=grain)
    for y0,y1 in ((188,236),(246,306)):
        a.box((65,y0,101,y1), ramp('#1e0f08','#3c2414','#543420','#7a5434'), rad=2, tex=grain)
    a.ell((96,240,104,248), ramp('#3a2808','#a08028','#e0bc50','#fff0a0'))
    a.rect(98,252,100,256,rgb('#100804'))
    a.ell((80,196,86,202), IRON)
    a.poly([(69,212),(95,210),(96,230),(70,232)], ramp('#4a463c','#c8c2ac','#ece6d0','#fffcec'))
    for y in (216,221,226): a.line([(73,y),(91,y-1)], rgb('#4a4438'))
    a.put(82,212,rgb('#c02020')); a.put(83,212,rgb('#c02020'))
    a.box((62,318,104,324), ramp('#1a140a','#4a3c20','#6a5830','#8a7444'), tex=speck(['#8a7444','#3a3018'],42,80))

def store():
    """Торговый зал: полки, ценники, лампы, кафель. Без чужих логотипов и вывесок."""
    a = Art(RW,RH)
    for y in range(315):
        for x in range(RW): a.put(x,y,rgb('#c9d3d6' if (x//40+y//40)%2==0 else '#c2ccd0'))
    a.rect(0,0,RW,150,rgb('#7e8c94')); a.rect(0,150,RW,156,rgb('#2a4ca4')); a.rect(0,157,RW,159,rgb('#f4c428'))
    for x in (90,260,430):
        a.box((x,120,x+110,134), ramp('#4a5058','#d8e0e4','#ffffff','#ffffff'))
    goods = ['#c83830','#e8a020','#3c8c48','#2c64b0','#8c3c90','#d8d0b0','#b86028']
    for sx in (20,180,340,500):
        a.box((sx,176,sx+132,314), ramp('#1c2026','#59626c','#737d88','#9aa4ae'))
        for row,y in enumerate((208,244,280,312)):
            x = sx+6
            k = 0
            while x < sx+120:
                c = goods[rnd(sx+k, row, 50)%len(goods)]; w = 8+rnd(x,row,51)%8; h = 16+rnd(x,row,52)%12
                kind = rnd(x,row,53)%3
                base = ramp('#1a1210', c, c, '#ffffff')
                if kind == 0: a.box((x,y-h,x+w,y-3), base)
                elif kind == 1: a.box((x,y-h+6,x+w,y-3), base, rad=4); a.box((x+w//2-2,y-h,x+w//2+2,y-h+7), base)
                else: a.ell((x,y-h+4,x+w,y-3), base)
                a.rect(x+2,y-h//2-2,x+w-2,y-h//2,rgb('#f4ecd8'))
                x += w+2; k += 1
            a.box((sx+2,y-3,sx+130,y+3), ramp('#1c2026','#9aa4ae','#c4ccd4','#eef2f6'))
            for tx in range(sx+14,sx+124,34): a.rect(tx,y-2,tx+12,y+2,rgb('#ffe14a')); a.rect(tx+3,y,tx+8,y,rgb('#201808'))
    for y in range(315,RH):
        for x in range(RW):
            px = int((x-320)*240/(y-135))
            c = '#b8b2a4' if ((px//44) + int((y-315)**0.8//7))%2 else '#a8a294'
            if px % 44 == 0: c = '#7c776c'
            if rnd(x,y,54) > 97: c = '#8c8678'
            a.put(x,y,rgb(c))
    a.rect(0,315,RW,317,rgb('#4a463e'))
    a.save(os.path.join(OUT,'room','store.png'))
    # прилавок с кассой рисуется поверх ног Влада
    c = Art(RW,RH)
    c.box((160,344,440,356), ramp('#20242c','#8a949e','#b4bec8','#e8eef4'))
    c.box((166,356,434,420), ramp('#0a1438','#1c3474','#2a4ca4','#4c74d0'))
    c.rect(168,366,432,370,rgb('#f4c428'))
    for x in (230,300,370): c.line([(x,374),(x,416)], rgb('#16285c'))
    c.box((352,336,428,345), ramp('#08080c','#22222a','#32323c','#585866'), tex=lambda x,y: rgb('#141418') if x%9==0 else None)
    c.box((188,318,232,344), ramp('#14161c','#3a404a','#545c68','#808a98'), rad=2)
    c.box((192,304,226,320), ramp('#08080c','#14301c','#1e4a2c','#3c8c58'))
    for y in (308,312,316): c.line([(196,y),(214,y)], rgb('#80ffa0'))
    for i in range(3):
        for j in range(4): c.rect(194+j*9, 325+i*6, 199+j*9, 328+i*6, rgb('#e8e8ec'))
    c.box((244,330,262,344), ramp('#08080c','#22222a','#32323c','#585866'), rad=3); c.rect(248,333,258,335,rgb('#e03030'))
    c.save(os.path.join(OUT,'room','counter.png'))

# ---------------- покупатели 64x120 ----------------
def customer(n):
    a = Art(64,120)
    skin = ramp('#5a2f2a','#d89878','#f0bc9c','#ffd8c0')
    coats = [('#2a1030','#5c2c68','#7c3c88','#a060ac'), ('#14201a','#2c4434','#3c5c46','#5c8064'),
             ('#3a0c08','#90281c','#c03828','#e86850'), ('#2a1a0c','#6c4c2c','#92683c','#bc9058')]
    coat = ramp(*coats[n])
    pants = ramp('#0c0c14','#24283c','#343a54','#4c5474')
    for x in (24,40):
        a.limb([(x,82),(x,110)], [11,9], pants)
        a.box((x-8,108,x+7,116), ramp('#0c0806','#2a1c14','#3c2a20','#5c4434'), rad=3)
    a.poly([(20,46),(44,46),(54,56),(50,92),(14,92),(10,56)], coat)
    for s,x in ((-1,13),(1,51)):
        a.limb([(x,56),(x+s*3,76),(x+s*1,90)], [10,9,8], coat); a.ell((x+s*1-4,88,x+s*1+4,97), skin)
    a.line([(32,52),(32,90)], coat[0])
    a.ell((18,12,46,48), skin)
    for x in (27,37): a.rect(x-1,29,x+1,31,rgb('#2a1a14')); a.line([(x-3,26),(x+3,26)], rgb('#6a4a38'))
    a.line([(32,31),(31,36),(33,36)], skin[1]); a.line([(28,41),(36,41)], rgb('#a04448'))
    if n == 0:      # бабушка в платке с авоськой
        sc = ramp('#4a0808','#a02020','#d03838','#f07060')
        a.poly([(14,28),(20,10),(32,6),(44,10),(50,28),(46,46),(44,22),(32,17),(20,22),(18,46)], sc, tex=lambda x,y: rgb('#ffffff') if (x%7,y%7)==(2,2) else None)
        a.ell((27,43,37,51), sc)
        for x in (27,37): a.box((x-5,26,x+5,34), ((rgb('#404048')),(0,0,0,0),(0,0,0,0),(0,0,0,0)))
        a.ell((2,92,22,112), ramp('#3a3418','#8a7c40','#aa9a54','#ccbc74'), tex=lambda x,y: rgb('#4a4420') if (x+y)%5==0 or (x-y)%5==0 else None)
    elif n == 1:    # дядя в кепке с усами
        a.poly([(17,22),(20,11),(34,8),(46,13),(48,22)], ramp('#101414','#343c3c','#485252','#687474')); a.box((28,20,52,24), ramp('#101414','#283030','#343c3c','#485252'))
        a.poly([(24,37),(32,35),(40,37),(38,40),(32,38),(26,40)], ramp('#1a100a','#4a3020','#6a4830','#8a6444'))
    elif n == 2:    # студент в капюшоне и наушниках
        a.poly([(15,30),(18,14),(32,8),(46,14),(49,30),(45,44),(43,20),(32,15),(21,20),(19,44)], coat)
        a.line([(20,20),(32,12),(44,20)], rgb('#e8e8ee'), 3)
        for x in (19,45): a.box((x-4,24,x+4,36), ramp('#101014','#c8c8d0','#eeeef4','#ffffff'), rad=3)
        a.box((22,66,42,80), coat)
    else:           # дама с высокой причёской
        hair = ramp('#2a1404','#8a4c14','#b86c20','#e09840')
        a.ell((16,0,48,24), hair); a.poly([(16,30),(16,16),(32,10),(48,16),(48,30),(44,24),(32,19),(20,24)], hair)
        fur = ramp('#2a2018','#8a785c','#ac9878','#d0bc9c')
        a.poly([(17,44),(32,52),(47,44),(52,54),(32,62),(12,54)], fur, tex=lambda x,y: fur[3] if rnd(x,y,60)>70 else None)
        for x in (19,45): a.ell((x-2,34,x+2,39), ramp('#5a3a08','#b8861c','#f0c040','#fff0a0'))
    a.save(os.path.join(OUT,'room','customer%d.png'%n))

def f_milk(a):
    a.poly([(9,9),(16,4),(23,9),(23,29),(9,29)], ramp('#1c3448','#c8d8e8','#f0f6ff','#ffffff'))
    a.rect(10,16,22,24,rgb('#2c70c8')); a.ell((13,17,19,23), ramp('#1c3448','#e8f0ff','#ffffff','#ffffff')); a.line([(9,9),(23,9)], rgb('#1c3448'))
def f_sausage(a):
    plate(a); a.box((3,13,28,23), ramp('#3a0c10','#a03c44','#c85860','#ee8a8c'), rad=5)
    a.ell((21,13,29,23), ramp('#3a0c10','#d87880','#f09c9c','#ffc4c0'))
    for x,y in ((24,16),(26,19),(23,20)): a.put(x,y,rgb('#fff0e0'))
    for x in (8,13): a.line([(x,14),(x,22)], rgb('#e8d8a0'))
def f_mayo(a):
    a.poly([(9,10),(23,10),(25,28),(7,28)], ramp('#4a4420','#e0d8a8','#fff8d0','#ffffff'))
    a.box((12,3,20,10), ramp('#3a0408','#8a1420','#c02830','#f06060'))
    a.rect(9,16,23,23,rgb('#3c8c48')); a.ell((12,16,20,23), ramp('#4a4420','#f0e8b8','#fff8d0','#ffffff'))

def rat_art():
    """Магазинная крыса (2 кадра по 40x22) и значок сырой крысы."""
    a = Art(80,22)
    fur = ramp('#1c1818','#5c5450','#7c726c','#a29890'); pink = ramp('#5a2a2a','#c87878','#e8a0a0','#ffc8c8')
    for f in (0,1):
        o = f*40
        a.line([(o+9,13),(o+4,14+f),(o+1,10-f*3),(o+3,6-f*2)], pink[1], 2)
        for x,d in ((13,-1),(18,1),(25,-1),(29,1)):
            a.line([(o+x,15),(o+x+(3 if (f==0)==(d>0) else -2),20)], pink[1], 2)
        a.ell((o+7,5,o+30,18), fur, tex=lambda x,y: fur[1] if rnd(x,y,70)>80 else None)
        a.poly([(o+25,6),(o+33,8),(o+39,13),(o+33,16),(o+26,16)], fur)
        a.ell((o+25,1,o+32,9), pink)
        a.rect(o+33,10,o+34,11,rgb('#100404')); a.put(o+33,10,rgb('#ffffff')); a.rect(o+38,12,o+39,13,pink[2])
        a.line([(o+36,14),(o+39,18)], rgb('#e8e0d8'))
    a.save(os.path.join(OUT,'room','rat.png'))
    i = Art(32,32)
    i.paste(Art(32,32),0,0)
    sub = a.im.crop((0,0,40,22)).crop((0,0,40,22))
    from PIL import Image
    i.im.alpha_composite(sub.crop((4,0,40,22)).resize((32,20), Image.NEAREST), (0,7))
    i.save(os.path.join(OUT,'items','item_rawrat.png'))

def teen(n):
    """Подросток с телефоном, 64x120."""
    a = Art(64,120)
    skin = ramp('#5a2f2a','#d89878','#f0bc9c','#ffd8c0')
    hood = ramp(*[('#0c2418','#1e6a44','#2c9460','#58c488'),('#24103c','#54309c','#7448c8','#a478f0')][n])
    pants = ramp('#101014','#34343e','#4a4a58','#6a6a7c')
    for x in (25,39):
        a.limb([(x,80),(x,110)], [12,10], pants)
        a.box((x-8,108,x+8,117), ramp('#303038','#c8c8d0','#f0f0f6','#ffffff'), rad=4)
    a.poly([(21,46),(43,46),(52,56),(49,86),(15,86),(12,56)], hood)
    a.box((22,68,42,79), hood)
    a.ell((19,14,45,48), skin)
    for x in (27,37): a.rect(x-1,29,x+1,31,rgb('#1c1010')); a.line([(x-3,25),(x+3,24 if x<32 else 26)], rgb('#5a3a28'))
    a.line([(27,39),(30,42),(36,41),(38,38)], rgb('#8a3040'), 2)        # ухмылка
    if n == 0:
        cap = ramp('#3a0808','#a01c1c','#d02c2c','#f06458')
        a.poly([(17,24),(20,12),(32,8),(44,12),(47,24),(32,19)], cap); a.box((8,19,22,24), cap, rad=2)
    else:
        hair = ramp('#2a1c04','#a87c1c','#d8a828','#f8d860')
        a.poly([(16,30),(17,13),(30,7),(45,11),(49,30),(43,20),(36,25),(30,17),(22,24)], hair)
    # руки с телефоном перед собой
    for s,x in ((-1,15),(1,49)): a.limb([(x,56),(x+s*3,68),(32+s*11,62)], [10,9,8], hood)
    a.box((22,48,42,62), ramp('#000000','#101018','#22222e','#484860'), rad=2)
    a.ell((24,50,29,55), ramp('#000000','#1c3048','#2c5070','#88c0f0')); a.put(38,51,rgb('#ff3030')); a.put(39,51,rgb('#ff3030'))
    for x in (22,42): a.ell((x-4,57,x+4,65), skin)
    a.save(os.path.join(OUT,'room','teen%d.png'%n))

def guest(n):
    """Гости из приложения: взрослые парни, рисуются 64x120 и увеличиваются до 80x150."""
    a = Art(64,120)
    skin = ramp('#5a2f2a','#d89878','#f0bc9c','#ffd8c0')
    top = ramp(*[('#08080c','#1c1c24','#2c2c38','#484858'),('#4a2408','#b86820','#e08c30','#ffb860'),('#08282c','#186470','#24909c','#58c4cc')][n])
    pants = ramp('#0c0c14','#24283c','#343a54','#4c5474')
    wide = 6 if n == 1 else 0
    for x in (24,40):
        a.limb([(x,80),(x,110)], [12,10], pants)
        a.box((x-8,108,x+8,117), ramp('#202028','#b8b8c0','#e8e8f0','#ffffff'), rad=4)
        if n == 0:
            a.line([(x-4,84),(x-4,108)], rgb('#f4f4fa')); a.line([(x+3,84),(x+3,108)], rgb('#f4f4fa'))
    a.poly([(20-wide//2,46),(44+wide//2,46),(54+wide,56),(50+wide,88),(14-wide,88),(10-wide,56)], top)
    for s,x in ((-1,13-wide),(1,51+wide)):
        a.limb([(x,56),(x+s*3,74),(x+s*1,88)], [10,9,8], top); a.ell((x+s*1-4,86,x+s*1+4,95), skin)
    a.ell((18-wide//3,12,46+wide//3,49), skin)
    for x in (27,37): a.rect(x-1,29,x+1,31,rgb('#1c1010')); a.line([(x-3,25),(x+3,25)], rgb('#4a2c1c'))
    a.line([(32,31),(31,36),(33,36)], skin[1])
    a.line([(26,40),(29,43),(35,43),(38,40)], rgb('#8a3040'), 2)
    if n == 0:        # Ваня Ёпта: кепка-восьмиклинка, полоски, щетина, семечка
        cap = ramp('#101010','#34343a','#4a4a54','#6c6c78')
        a.poly([(16,22),(19,11),(34,7),(47,13),(48,22)], cap); a.box((26,19,52,24), cap, rad=2)
        a.line([(32,50),(32,86)], rgb('#c8c8d0'), 1)
        for x in range(24,42,2): a.put(x,45,rgb('#a87860')); a.put(x+1,47,rgb('#a87860'))
        a.ell((36,41,39,45), ramp('#000000','#101010','#282828','#585858'))
    elif n == 1:      # Жора Пельмень: румяный, лысина, фартук с пельменем
        hair = ramp('#2a1404','#6a3c14','#8c5420','#b87834')
        for x in (14,44): a.ell((x,22,x+6,34), hair)
        a.line([(26,15),(32,13),(38,15)], skin[3], 2)
        for x in (23,41): a.ell((x-3,35,x+3,39), ((rgb('#e88478')),(rgb('#e88478')),(rgb('#e88478')),(rgb('#f4a498'))), outline=False)
        a.box((20,60,44,90), ramp('#4a4a50','#d8d8e0','#f8f8fc','#ffffff'), rad=3)
        a.poly([(27,76),(29,70),(32,68),(36,70),(38,76),(32,79)], ramp('#6a5a30','#d0c088','#ece0ac','#fffad8'))
    else:             # Стасик Вай-Фай: очки, кудри, свитер со значком сети
        hair = ramp('#1c0c04','#4a2410','#6c3818','#985828')
        for x,y in ((17,16),(23,9),(31,7),(39,9),(44,16),(17,25),(45,25)): a.ell((x-6,y-4,x+6,y+8), hair)
        for x in (27,37): a.box((x-5,25,x+5,35), ((rgb('#181820')),(0,0,0,0),(0,0,0,0),(0,0,0,0)))
        a.line([(31,29),(33,29)], rgb('#181820'))
        for r in (10,6,2): a.line([(32-r,70-r//2),(32,70-r),(32+r,70-r//2)], rgb('#f4f4ff'))
        a.rect(31,72,33,74,rgb('#f4f4ff'))
    from PIL import Image
    a.im.resize((80,150), Image.NEAREST).save(os.path.join(OUT,'room','guest%d.png'%n))

def phone_icons():
    a = Art(32,32)
    a.box((1,1,30,30), ramp('#3a1c04','#c86810','#f08c20','#ffb860'), rad=6)
    a.box((8,9,23,23), ramp('#2a1a08','#b89868','#dcc08c','#f4e0b0')); a.line([(8,14),(23,14)], rgb('#8a6a40'))
    a.line([(12,9),(13,5),(18,5),(19,9)], rgb('#ffffff'), 2); a.line([(11,19),(20,19)], rgb('#c02830'), 2)
    a.save(os.path.join(OUT,'items','app_delivery.png'))
    a = Art(32,32)
    a.box((1,1,30,30), ramp('#2a0c3a','#7a2c9a','#9c44c0','#c880e8'), rad=6)
    for x in (10,21):
        a.ell((x-4,7,x+4,15), ramp('#4a2a10','#e0a878','#f4c8a0','#ffe4c8'))
        a.poly([(x-7,25),(x-5,17),(x+5,17),(x+7,25)], ramp('#101828','#2c5890','#3c78c0','#70a8e8'))
    a.save(os.path.join(OUT,'items','app_dating.png'))
    a = Art(32,32)
    a.box((1,1,30,30), ramp('#0c466e','#1c84c4','#2aa0e0','#6cc4f0'), rad=7)
    a.poly([(6,15),(25,7),(21,25),(15,20),(12,23),(12,18)], ramp('#0c466e','#d8ecf8','#ffffff','#ffffff'))
    a.save(os.path.join(OUT,'items','app_telegram.png'))

def work_art():
    rat_art()
    phone_icons()
    for n in (0,1,2): guest(n)
    for n in (0,1): teen(n)
    store()
    for n in range(4): customer(n)
    for n in ('milk','sausage','mayo'):
        a = Art(32,32); globals()['f_'+n](a); a.save(os.path.join(OUT,'items','goods_'+n+'.png'))

def tinsel(a, pts, col, seed=0):
    """Мишура: пушистая полоска вдоль ломаной."""
    light, dark = rgb(col[0]), rgb(col[1])
    for (x0,y0),(x1,y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1-x0), abs(y1-y0))) or 1
        for i in range(n+1):
            x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*i/n
            a.put(x, y, dark)
            if i % 2 == 0:
                dy = rnd(int(x), int(y), seed)%5 - 2
                a.line([(x, y), (x + rnd(int(x), int(y), seed+1)%5 - 2, y + dy*2)], light if rnd(int(x),int(y),seed+2)>40 else dark)

GOLD_T, RED_T, SILVER_T, GREEN_T = ('#ffd860','#a87810'), ('#ff6060','#901818'), ('#e8f0ff','#7880a0'), ('#60d070','#1c6c2c')

def poor_tree(a):
    """Бедная ёлка: пара облезлых веток в ведре, четыре шарика и кривая звезда."""
    pail = ramp('#20242c','#6a7080','#8e96a6','#c0c8d6')
    a.poly([(131,372),(163,372),(159,398),(135,398)], pail); a.line([(132,377),(162,377)], rgb('#4a5060'))
    a.rect(137,385,140,392,rgb('#8a5a30'))
    a.limb([(147,373),(146,340),(149,308)], [5,4,2], DWOOD)
    needle = (rgb('#1e5a2c'), rgb('#2e7a3a'), rgb('#4a9848'))
    for y,l,r in ((318,11,8),(330,7,17),(342,22,12),(353,14,25),(364,27,9)):     # ветки разной длины
        for side,n in ((-1,l),(1,r)):
            for i in range(n):
                x, by = 147+side*i, y + i*i//60 + i//4
                a.put(x, by, rgb('#4a2c1a'))
                if i > 2:
                    for k in range(3):
                        if rnd(x, by, k) > 35: a.put(x + rnd(x,by,k+3)%3 - 1, by + 1 + k + rnd(x,by,k+6)%2, needle[rnd(x,by,k+9)%3])
                        if rnd(x, by, k+12) > 65: a.put(x, by - 1 - k, needle[2])
    for x,y,c in ((133,354,('#3a0408','#a01820','#e03038','#ff8888')),(166,361,('#08204a','#2058b0','#3880e0','#90c0ff')),
                  (158,336,('#4a3408','#b8861c','#f0c040','#fff0a0'))):
        a.line([(x+3,y-3),(x+3,y)], rgb('#c8c8d0')); a.ell((x,y,x+7,y+7), ramp(*c)); a.put(x+2,y+2,rgb('#ffffff'))
    a.poly([(137,370),(141,366),(143,372),(139,374)], ramp('#3a0408','#a01820','#e03038','#ff8888'))      # разбитый шарик
    a.poly([(150,296),(153,305),(162,305),(154,309),(158,318),(149,311),(141,315),(146,307),(140,301),(147,303)], ramp('#4a4a58','#a8b0c0','#e0e6f0','#ffffff'))
    tinsel(a, [(141,330),(156,338),(139,349),(160,358),(131,366)], SILVER_T, 5)

def new_year(a):
    """Мишура по всей комнате."""
    tinsel(a, [(158,262),(185,274),(212,263),(240,276),(272,263)], GOLD_T, 1)          # под ковром
    tinsel(a, [(114,178),(96,186),(83,178),(66,188),(52,178)], RED_T, 2)               # над дверью
    tinsel(a, [(128,296),(160,308),(200,297),(245,310),(292,298)], GREEN_T, 3)         # кровать
    tinsel(a, [(416,192),(435,205),(456,194),(478,207),(498,192)], SILVER_T, 4)        # шкаф
    tinsel(a, [(358,262),(372,272),(386,263),(400,274),(412,262)], RED_T, 6)           # холодильник
    tinsel(a, [(308,232),(330,240),(356,233),(380,241),(402,232)], GOLD_T, 7)          # подоконник

def _room(sky):
    a = Art(RW,RH)
    wall(a); floor(a); carpet(a); decor(a)
    moved(a, lambda t: window(t, SKIES[sky]), -34, -34)
    bed(a); fridge(a); radio(a)
    moved(a, wardrobe, -24, 0)                  # шкаф сдвинут влево, чтобы всегда был виден
    door(a); trash(a); lamp(a)
    new_year(a); poor_tree(a)
    return a

def room():
    base = _room('night')
    base.save(os.path.join(OUT,'room','apartment.png'))
    from PIL import Image, ImageChops
    night = base.im.convert('RGBA')
    for name in SKIES:
        if name == 'night': continue
        other = _room(name).im.convert('RGBA')
        r,g,b,_ = ImageChops.difference(night, other).split()
        mask = ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda v: 255 if v else 0)
        layer = Image.new('RGBA', (RW,RH), (0,0,0,0))
        layer.paste(other, (0,0), mask)
        layer.save(os.path.join(OUT,'room','sky_%s.png' % name))

def blanket():
    a = Art(RW,RH)
    def patch(x,y):
        cols = ['#7a3830','#4a5a70','#6a6a3a','#8a6a30','#5a4060']
        px, py = (x + y//4)//17, y//14
        if (x + y//4)%17 == 0 or y%14 == 0: return rgb('#2a1a14')
        return rgb(cols[rnd(px,py,21)%5]) if rnd(x,y,3) < 94 else rgb('#3a2a20')
    a.poly([(203,250),(214,240),(240,243),(262,246),(284,258),(296,272),(298,312),(286,318),(272,312),(250,320),(226,313),(208,316),(203,292)], ramp('#1a0c08','#4a2420','#7a3830','#a05448'), tex=patch)
    a.line([(205,251),(216,243),(240,246),(262,249),(283,260)], rgb('#d8d0bc'), 2)
    a.save(os.path.join(OUT,'room','blanket.png'))

def roach():
    s = Art(36,12)
    body = ramp('#140804','#3c1c0a','#62300e','#96561e')
    for f in (0,1):
        o = f*18
        for k,x in enumerate((5,8,11)):
            d = 1 if (k+f)%2==0 else -1
            s.line([(o+x,4),(o+x+d*2,1)], body[0]); s.line([(o+x,8),(o+x-d*2,11)], body[0])
        s.ell((o+2,3,o+13,9), body); s.ell((o+11,4,o+15,8), body)
        s.line([(o+4,6),(o+10,6)], body[0]); s.put(o+6,4,body[3]); s.put(o+7,4,body[3])
        s.line([(o+15,5),(o+17,2-f)], body[0]); s.line([(o+15,7),(o+17,10+f)], body[0])
    s.save(os.path.join(OUT,'room','roach.png'))

# ---------------- еда и предметы 32x32 ----------------
PLATE = ramp('#3a3a48','#b8bcc8','#e4e6ee','#ffffff')
def plate(a): a.ell((1,19,30,30), PLATE); a.ell((5,21,26,27), ramp('#b8bcc8','#c8ccd8','#d8dce6','#e4e6ee'))
def steam(a,xs=(10,17,23),y=10):
    for x in xs: a.line([(x,y),(x-2,y-3),(x,y-6),(x-1,y-8)], rgb('#f4f4ff',180))

def f_rat(a):
    plate(a)
    batter = ramp('#4a2004','#a85c14','#d88c28','#f8c058')
    a.line([(24,21),(29,18),(30,13),(27,10),(29,7)], rgb('#e8908a'), 2)
    a.ell((5,11,26,25), batter, tex=speck(['#f0b048','#b86c18'],3,78))
    a.ell((2,13,13,23), batter, tex=speck(['#f0b048','#b86c18'],5,78))
    for x in (5,10): a.ell((x,9,x+4,14), ramp('#4a1a10','#c06858','#e89488','#ffb8a8'))
    a.put(5,17,INKC); a.put(6,17,INKC); a.put(9,17,INKC); a.put(10,17,INKC); a.put(2,19,rgb('#e8706a')); 
    a.line([(1,20),(4,21)], rgb('#3a2010'))
    a.ell((19,22,25,26), ramp('#143808','#3a8020','#58a830','#90d860'))
def f_bread(a):
    plate(a)
    a.poly([(6,12),(10,7),(22,7),(26,12),(24,25),(8,25)], ramp('#3a1c06','#8a5420','#b87830','#d8a050'))
    a.poly([(9,13),(12,10),(20,10),(23,13),(22,23),(10,23)], ramp('#8a6428','#d8b878','#f0d8a0','#fff0c8'), tex=speck(['#d8b878','#f8e8b8'],4,80))
    a.poly([(11,13),(16,11),(22,14),(19,17),(21,20),(15,19),(12,21),(12,17)], ramp('#a89c68','#e8e0b0','#fff8d0','#ffffff'))
    a.line([(14,15),(18,14),(17,17),(14,17)], rgb('#e8d890'))
def f_soup(a):
    a.ell((3,23,28,31), PLATE)
    a.poly([(3,15),(29,15),(26,25),(20,29),(12,29),(6,25)], ramp('#1a2048','#384890','#5468b8','#88a0e0'), tex=lambda x,y: rgb('#f4f4ff') if y==20 or (y==22 and x%4==0) else None)
    a.ell((3,11,29,19), ramp('#1a2048','#4a5a18','#6c8024','#98b038'))
    a.ell((8,11,15,17), ramp('#303030','#d8d8d0','#ffffff','#ffffff')); a.rect(11,13,13,15,rgb('#a02020')); a.put(12,14,INKC)
    a.line([(18,15),(24,11)], rgb('#e8e0c8'), 2); a.ell((17,14,20,17), ramp('#4a1a10','#b85040','#e07860','#ffa088'))
    steam(a)
def f_pelmeni(a):
    plate(a)
    for x,y in ((5,17),(15,18),(10,13),(19,13),(14,9)):
        a.poly([(x,y+6),(x+1,y+1),(x+5,y-1),(x+9,y+1),(x+10,y+6),(x+5,y+8)], ramp('#6a5a30','#d0c088','#ece0ac','#fffad8'))
        a.line([(x+2,y+2),(x+5,y+1),(x+8,y+2)], rgb('#a89860'))
    for x,y in ((11,16),(21,19),(17,12)): a.put(x,y,rgb('#4a9840')); a.put(x+1,y,rgb('#4a9840'))
    a.put(8,21,rgb('#507850')); a.put(9,21,rgb('#507850')); a.put(23,17,rgb('#507850'))
def f_kissel(a):
    g = ramp('#203040','#90b0c0','#c0e0ec','#f4ffff')
    a.poly([(8,8),(24,8),(22,29),(10,29)], g)
    a.poly([(10,12),(22,12),(21,27),(11,27)], ramp('#4a0828','#8a1c50','#b42c68','#e05890'), tex=speck(['#c84880','#8a1c50'],6,85))
    a.line([(12,14),(13,24)], rgb('#ffffff',140), 2); a.line([(18,12),(27,2)], rgb('#c0c8d4'), 2); a.ell((7,7,25,11), ramp('#203040','#c0e0ec',  '#b42c68','#e05890'))
def f_sprats(a):
    a.ell((2,10,29,29), ramp('#20242a','#8a909a','#c0c8d0','#f0f4f8')); a.ell((5,13,26,26), ramp('#5a4008','#a87810','#c89820','#e8c048'))
    for y in (15,19,23):
        a.ell((7,y-2,22,y+1), ramp('#201408','#6a4a18','#98702c','#c8a058')); a.poly([(21,y),(25,y-2),(25,y+2)], ramp('#201408','#6a4a18','#98702c','#c8a058')); a.put(9,y-1,INKC)
    a.poly([(3,13),(1,3),(14,6),(22,11)], ramp('#20242a','#a0a8b0','#d0d8e0','#ffffff')); a.line([(5,7),(13,9)], rgb('#b02820'), 2)
def f_holodec(a):
    plate(a)
    a.poly([(5,14),(12,9),(27,11),(27,21),(19,26),(5,23)], ramp('#40403a','#a0a488','#c4c8a8','#e8ecd0'))
    a.poly([(5,14),(12,9),(27,11),(19,16)], ramp('#40403a','#c4c8a8','#dce0c4','#f8fce4'))
    for x,y,c in ((9,19,'#a86048'),(15,21,'#e08830'),(23,17,'#a86048'),(21,21,'#4a8838')): a.rect(x,y,x+2,y+1,rgb(c))
    a.ell((14,11,18,14), ramp('#000000','#101010','#282828','#505050')); a.ell((11,9,15,12), ramp('#607080','#c0d8e8','#e0f4ff','#ffffff')); a.ell((17,9,21,12), ramp('#607080','#c0d8e8','#e0f4ff','#ffffff'))
def f_noodles(a):
    a.poly([(5,13),(27,13),(23,29),(9,29)], ramp('#4a0c08','#a82418','#d83c28','#f87858'), tex=lambda x,y: rgb('#f8d840') if 18<=y<=22 else None)
    a.ell((5,9,27,17), ramp('#4a0c08','#c89028','#e8b838','#f8d868'))
    for y in (11,13,15): a.line([(8,y),(11,y-1),(14,y+1),(17,y-1),(20,y+1),(24,y)], rgb('#fff0a0'))
    a.line([(19,13),(28,1)], WOOD[2], 2); a.line([(15,13),(22,1)], WOOD[3], 2); steam(a,(7,11),9)
def f_cake(a):
    plate(a)
    a.poly([(5,14),(20,9),(28,14),(28,23),(14,28),(5,23)], ramp('#4a2808','#b88038','#e0a850','#f8d080'), tex=lambda x,y: rgb('#fff4d8') if y%3==0 else None)
    a.poly([(5,14),(20,9),(28,14),(14,19)], ramp('#6a4818','#e8d0a0','#fff0c8','#fffce8'), tex=speck(['#d89850','#ffffff'],7,80))
    a.rect(15,4,16,13,rgb('#f06090')); a.ell((13,0,17,5), ramp('#a83800','#f88000','#ffc030','#fff0a0'))

def f_vodka(a):
    glass = ramp('#1c3448','#8fb8d0','#c4e0ee','#f4feff')
    a.box((13,1,18,5), ramp('#0a1838','#1c3c8c','#2c58c0','#6890f0'))
    a.box((13,5,18,10), glass)
    a.box((9,9,22,30), glass, rad=4)
    a.box((9,15,22,25), ramp('#0a1838','#d4e4f4','#f4f8ff','#ffffff'))
    for x,y in ((11,17),(15,17),(19,17),(13,20),(17,20)): a.rect(x,y,x+1,y+1,rgb('#2c70c8'))
    a.line([(11,23),(20,23)], rgb('#1c3c8c'))
    a.line([(11,11),(11,28)], rgb('#ffffff',170))
    a.poly([(24,22),(30,22),(29,30),(25,30)], glass); a.rect(25,25,28,28,rgb('#e8f8ff'))
def i_fungus(a):
    a.poly([(8,22),(24,22),(22,30),(10,30)], ramp('#3a1808','#7a3818','#a05028','#c87848'))
    a.box((6,20,26,23), ramp('#3a1808','#8a4420','#b86030','#d88858'))
    for x,y,r in ((16,11,8),(8,16,4),(24,17,4)):
        a.rect(x-1,y,x+1,20,rgb('#e4dcc0'))
        a.ell((x-r,y-r//2-2,x+r,y+r//2), ramp('#3a0c20','#7a2c58','#a84078','#e078b0'))
        a.put(x-2,y-2,rgb('#f8f0d8')); a.put(x+2,y-1,rgb('#f8f0d8'))

def fungus_pot():
    """Горшок с грибком в комнате (появляется после покупки)."""
    a = Art(RW,RH)
    a.ell((222,366,268,374), ((0,0,0,70),(0,0,0,70),(0,0,0,70),(0,0,0,70)), outline=False)
    a.poly([(228,347),(262,347),(257,371),(233,371)], ramp('#2a1006','#6a3014','#984a24','#c06c3c'), tex=speck(['#7a3a1c','#a85830'],31,86))
    a.box((225,342,265,349), ramp('#2a1006','#7a3818','#aa5a2c','#d0804c'), rad=2)
    a.line([(240,352),(244,358),(242,365)], rgb('#2a1006'))
    a.ell((229,341,261,346), ramp('#14100a','#2a2010','#3a2c14','#4a3c1c'))
    stem = ramp('#6a604c','#c8c0a0','#e8e0c4','#fffae4')
    cap = ramp('#3a0c20','#7a2c58','#a84078','#e078b0')
    spots = lambda x,y: rgb('#f4ecd0') if rnd(x//2,y//2,5) > 84 else None
    for x,y,w,h in ((245,318,17,11),(232,331,8,6),(259,329,9,6),(255,339,5,4)):
        a.box((x-max(2,w//5),y,x+max(2,w//5),344), stem, rad=2)
        a.ell((x-w,y-h,x+w,y+h//2), cap, tex=spots)
    for x in (241,249):                      # грибок смотрит
        a.rect(x-1,328,x+1,331,rgb('#ffffff')); a.put(x,330,rgb('#181008')); a.put(x,331,rgb('#181008'))
    a.line([(242,335),(245,336),(248,335)], rgb('#6a2040'))
    a.save(os.path.join(OUT,'room','fungus.png'))

def i_soap(a):
    a.poly([(4,16),(20,9),(29,15),(29,21),(13,29),(4,22)], ramp('#3a3008','#8a7020','#b89830','#e0c458'), tex=speck(['#c8a840','#987c24'],8,85))
    a.poly([(4,16),(20,9),(29,15),(13,22)], ramp('#3a3008','#b89830','#d4b444','#f0d870'))
    a.line([(12,16),(20,14)], rgb('#7a5c14')); a.line([(10,6),(8,2)], rgb('#d0e8f8')); a.ell((22,2,27,7), ramp('#5080a0','#a0d0f0','#d0f0ff','#ffffff'))
def i_paper(a):
    a.poly([(4,6),(25,3),(29,26),(8,29)], ramp('#3a3420','#c0b488','#ddd2a8','#f0e8c4'))
    a.line([(8,10),(23,8)], rgb('#201810'), 3)
    for y in range(15,27,3): a.line([(9,y),(16,y-1)], rgb('#6a6450')); a.line([(19,y-2),(26,y-3)], rgb('#6a6450'))
    a.rect(10,15,15,20,rgb('#8a8268'))
def i_accordion(a):
    red = ramp('#3a0408','#8a1420','#c02830','#f06060')
    a.box((1,5,9,27), red, rad=2); a.box((23,5,31,27), red, rad=2)
    a.box((9,7,23,25), ramp('#101010','#38383c','#606068','#909098'), tex=lambda x,y: rgb('#18181c') if x%3==0 else None)
    for y in range(8,26,4): a.ell((3,y,6,y+3), PLATE); a.ell((26,y,29,y+3), PLATE)
def i_kvass(a):
    g = ramp('#2a1404','#6a3408','#98500c','#d88828')
    a.box((8,10,23,30), g, rad=4); a.box((12,3,19,11), g); a.box((12,1,19,4), ramp('#3a0408','#8a1420','#c02830','#f06060'))
    a.box((8,16,23,24), ramp('#4a3c18','#d8c890','#f0e4b4','#fff8d8')); a.line([(11,19),(20,19)], rgb('#8a2818'), 2); a.line([(10,12),(10,28)], rgb('#ffffff',120))
def i_cassette(a):
    a.box((2,7,30,26), ramp('#08080c','#22222c','#343442','#585868'), rad=2)
    a.box((5,9,27,19), ramp('#4a2008','#d07020','#f09030','#ffc068')); a.line([(8,11),(24,11)], rgb('#fff4e0'))
    for x in (11,21): a.ell((x-3,13,x+3,19), PLATE); a.put(x,16,INKC)
    a.poly([(8,26),(11,21),(21,21),(24,26)], IRON)
def i_sock(a):
    a.poly([(9,3),(21,3),(22,19),(29,22),(28,29),(14,29),(9,22)], ramp('#081838','#2448a0','#3868d0','#6898f8'))
    a.rect(10,5,20,7,rgb('#f8d840')); a.rect(10,10,21,11,rgb('#f04848')); a.ell((23,23,28,28), ramp('#081838','#e8d0b0','#f8e8d0','#ffffff'))
    for x,y in ((5,8),(26,7),(4,20)): a.line([(x-2,y),(x+2,y)], rgb('#ffe860')); a.line([(x,y-2),(x,y+2)], rgb('#ffe860'))

INKC = rgb('#1a0e0c')
FOODS = ['rat','bread','soup','pelmeni','kissel','sprats','holodec','noodles','cake','vodka']
ITEMS = ['soap','paper','accordion','kvass','cassette','sock','fungus']

def icons():
    g = globals()
    for n in FOODS: a = Art(32,32); g['f_'+n](a); a.save(os.path.join(OUT,'items','food_'+n+'.png'))
    for n in ITEMS: a = Art(32,32); g['i_'+n](a); a.save(os.path.join(OUT,'items','item_'+n+'.png'))
    ui = {}
    def mk(n):
        ui[n] = Art(16,16); return ui[n]
    a = mk('food'); a.ell((1,1,10,11), ramp('#3a1c06','#a85c20','#d08030','#f0b060')); a.line([(9,9),(13,13)], rgb('#f0e8d8'), 3); a.ell((11,12,15,15), PLATE)
    a = mk('games'); a.box((0,4,15,12), ramp('#0a0a20','#3a3a80','#5858b0','#8888e0'), rad=4); a.rect(3,7,7,8,rgb('#ffffff')); a.rect(4,6,5,9,rgb('#ffffff')); a.rect(10,7,11,8,rgb('#ff5050')); a.rect(12,8,13,9,rgb('#50e070'))
    a = mk('sleep'); a.ell((1,1,13,14), ramp('#5a4808','#d8b830','#ffe060','#fff8b0')); m,d = a.mask(); d.ellipse((5,-1,17,11), fill=1)
    for y in range(16):
        for x in range(16):
            if m.getpixel((x,y)): a.put(x,y,(0,0,0,255)) if False else a.im.putpixel((x,y),(0,0,0,0))
    a.line([(10,2),(14,2),(10,6),(14,6)], rgb('#c8e0ff'))
    a = mk('wardrobe'); a.line([(8,6),(8,4),(10,3),(9,1),(7,2)], rgb('#e8e8f0')); a.poly([(8,6),(15,12),(1,12)], ramp('#2a1a08','#8a5a28','#b07c38','#d8a860')); a.rect(5,10,11,11,(0,0,0,0))
    a = mk('inventory'); a.box((2,5,13,15), ramp('#1a1004','#6a4a1c','#8c6830','#b89050'), rad=3); a.box((5,1,10,6), ramp('#1a1004','#6a4a1c','#8c6830','#b89050')); a.rect(4,8,11,9,rgb('#3a2808')); a.rect(7,8,8,11,rgb('#f0c840'))
    a = mk('settings')
    for k in range(8):
        r = math.radians(k*45); x,y = 7.5+6*math.cos(r), 7.5+6*math.sin(r); a.rect(round(x)-1,round(y)-1,round(x),round(y),rgb('#c0c8d4'))
    a.ell((3,3,12,12), ramp('#20242c','#7a8494','#a8b2c2','#e0e8f4')); a.ell((6,6,9,9), IRON)
    a = mk('hunger'); a.ell((2,3,13,14), ramp('#3a0808','#a02020','#d83838','#ff8070')); a.line([(8,4),(9,1)], rgb('#6a4020'), 2); a.ell((10,0,14,3), ramp('#103808','#308020','#48a830','#80d860'))
    a = mk('mood'); a.ell((1,1,14,14), ramp('#5a3c04','#d89810','#ffc828','#fff080')); a.rect(5,5,5,6,INKC); a.rect(10,5,10,6,INKC); a.line([(4,9),(6,11),(9,11),(11,9)], INKC)
    a = mk('energy'); a.poly([(9,0),(3,9),(7,9),(5,15),(13,6),(9,6),(12,0)], ramp('#0a3050','#2090d0','#38c0f8','#b0f0ff'))
    a = mk('coin'); a.ell((1,1,14,14), ramp('#4a2c04','#b87c10','#f0b828','#fff098')); a.ell((4,4,11,11), ramp('#b87c10','#d89c18','#f0b828','#fff098')); a.rect(7,5,8,10,rgb('#8a5808'))
    for n,a in ui.items(): a.save(os.path.join(OUT,'items','ui_'+n+'.png'))

def build():
    for d in ('room','items'): os.makedirs(os.path.join(OUT,d), exist_ok=True)
    room(); blanket(); roach(); icons(); fungus_pot(); work_art()
if __name__ == '__main__': build()
