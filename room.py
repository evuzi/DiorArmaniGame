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

def window(a):
    a.box((352,180,428,268), ramp('#2a1a0c','#8a8070','#aaa290','#c8c0ac'))
    def night(x,y):
        if rnd(x,y,8) > 98 and y < 215: return rgb('#e8e8ff')
    a.box((358,186,422,262), ramp('#0c1020','#10162c','#1a2442','#2a3858'), tex=night)
    a.ell((402,192,414,204), ramp('#a89860','#d8c880','#f4e8a8','#fffcd8')); a.ell((406,190,418,202), ramp('#1a2442','#1a2442','#1a2442','#1a2442'))
    for bx,bw,bh in ((358,22,34),(381,18,48),(400,22,28)):
        a.rect(bx,262-bh,bx+bw,262,rgb('#0a0c14'))
        for y in range(266-bh,258,7):
            for x in range(bx+3,bx+bw-2,6):
                if rnd(x,y,12) > 55: a.rect(x,y,x+2,y+3,rgb('#e8b848'))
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

def tv(a):
    a.box((372,310,432,344), DWOOD); a.box((378,316,400,338), WOOD); a.box((404,316,426,338), WOOD)
    for x in (396,408): a.ell((x-2,325,x+2,329), ramp('#3a2808','#a08028','#d0ac48','#f0d880'))
    for x in (374,426): a.box((x,344,x+4,350), DWOOD)
    a.box((374,268,430,310), ramp('#140a04','#5a3418','#7c4c26','#9e6a3a'), rad=5, tex=lambda x,y: rgb('#6a401e') if (y+rnd(x//9,0))%6==0 else None)
    a.box((379,273,415,304), IRON, rad=4)
    a.box((382,276,412,301), ramp('#0a1210','#1c302c','#2c4842','#46665c'), rad=6)
    a.line([(386,280),(393,280),(386,287)], rgb('#a0c8b8',150))
    for y in (278,288): a.ell((419,y,426,y+7), ramp('#000000','#1c1c20','#38383e','#9a9aa4')); 
    for y in range(298,306,2): a.line([(419,y),(426,y)], rgb('#1a0c04'))
    a.line([(398,268),(382,246)], IRON[3]); a.line([(404,268),(424,248)], IRON[3]); a.ell((380,243,385,248), IRON); a.ell((422,245,427,250), IRON)
    a.line([(392,301),(398,294),(396,288),(404,280)], rgb('#c8e0d8',160))   # трещина
    a.poly([(376,268),(392,268),(390,276),(386,273),(381,279)], ramp('#6a5a4a','#d8ccb8','#f0e6d4','#fffaf0'))  # салфетка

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

def decor(a):
    # коврик у кровати не чинить, часы с кукушкой, портрет, календарь
    a.box((288,170,308,194), WOOD); a.poly([(284,172),(298,158),(312,172)], DWOOD)
    a.ell((292,174,304,186), ramp('#2a1a0c','#c8c0a8','#e8e0c8','#fffae8')); a.line([(298,180),(298,176)], rgb('#181008')); a.line([(298,180),(302,182)], rgb('#181008'))
    for x,l in ((294,20),(303,30)): a.line([(x,194),(x,194+l)], IRON[2]); a.ell((x-3,194+l,x+3,204+l), IRON)
    a.ell((294,160,302,167), ramp('#2a1808','#8a6a30','#b08c48','#d8b870'))
    a.box((330,196,348,226), ramp('#3a2a18','#c8c0a0','#e4dcc0','#f4eed8')); a.rect(332,198,346,206,rgb('#a03020'))
    for y in range(209,224,3):
        for x in range(333,346,3): a.put(x,y,rgb('#3a3028'))
    a.line([(338,214),(343,219)], rgb('#c02020')); a.line([(343,214),(338,219)], rgb('#c02020'))
    a.box((84,196,120,236), ramp('#3a2408','#8a6820','#b89030','#e0bc58'))
    a.box((89,201,115,231), ramp('#1a140c','#4a4434','#66604c','#847e68'))
    a.ell((96,205,108,219), ramp('#2a2018','#8a7a60','#aa987a','#c4b294')); a.ell((92,219,112,240), ramp('#101010','#202028','#30303a','#484854'))
    a.rect(89,232,115,236,rgb('#b89030'))
    for x in (98,104): a.put(x,211,rgb('#100808'))
    a.line([(97,215),(100,213),(102,215),(104,213),(107,215)], rgb('#2a1a10'), 2)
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

def room():
    a = Art(RW,RH)
    wall(a); floor(a); carpet(a); decor(a); window(a); radiator(a); bed(a); tv(a); wardrobe(a); trash(a); lamp(a)
    a.save(os.path.join(OUT,'room','apartment.png'))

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
    room(); blanket(); roach(); icons(); fungus_pot()
if __name__ == '__main__': build()
