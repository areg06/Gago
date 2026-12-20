"""Կոնագլանական ռեդուկտորի A3 գծագիր։ Կոորդինատները՝ թղթի մմ-ով, O-ն՝ ձախ ներքևում։"""
import model as M
from pathlib import Path
import html
import math
import os
import re

import pymupdf
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent.parent
NAME = 'harmanadasum_A3'
PW, PH, GW, GH = 420, 297, 380, 270
GX, GY = 22, 9.5                 # grid origin from the page's top-left
SCALE = .5
PAPER = '#FFFDF8'
INK = '#1D2326'

X3, X2, YI, YII=102.,192.,92.,159.
SUPPORTS={'A₁':(1,265,YI),'B₁':(1,305,YI),'A₂':(2,X2,61),'B₂':(2,X2,200),'A₃':(3,X3,61),'B₃':(3,X3,200)}
GEARS=[dict(label=i,part=j) for i in ['I','II'] for j in (1,2)]
def n(v, places=2):
    return f'{v:.{places}f}'.rstrip('0').rstrip('.').replace('.', ',')


def f(v):
    return f'{v:.6f}'.rstrip('0').rstrip('.') or '0'


class Drawing:
    def __init__(self):
        self.items = []
        self.layer = 'drawing'

    def line(self, a, b, color=INK, width=.25, dash=()):
        self.items.append((self.layer, 'line', (a, b, color, width, dash)))

    def rect(self, x, y, w, h, color=INK, width=.3, fill=None, dash=()):
        self.items.append((self.layer, 'rect', (x, y, w, h, color, width, fill, dash)))

    def poly(self, points, color=INK, width=.3, fill=None, closed=False):
        self.items.append((self.layer, 'poly', (points, color, width, fill, closed)))

    def text(self, x, y, text, size=2.7, color=INK, anchor='middle', rotate=0, mask=False):
        self.items.append((self.layer, 'text', (x, y, text, size, color, anchor, rotate, mask)))

    def arrow(self, p, direction):
        dx, dy = direction
        norm = math.hypot(dx, dy)
        dx, dy = dx/norm, dy/norm
        self.poly([p, (p[0]+1.65*dx+.42*dy, p[1]+1.65*dy-.42*dx),
                   (p[0]+1.65*dx-.42*dy, p[1]+1.65*dy+.42*dx)],
                  color=INK, width=.1, fill=INK, closed=True)

    def hdim(self, x0, x1, y, label, ref=None):
        if ref is not None:
            for x in (x0, x1):
                self.line((x, ref), (x, y+2), width=.14)
        self.line((x0, y), (x1, y), width=.17)
        self.arrow((x0, y), (1, 0)); self.arrow((x1, y), (-1, 0))
        self.text((x0+x1)/2, y+2.6, label, size=2.65, mask=True)

    def vdim(self, y0, y1, x, label, ref):
        for y in (y0, y1):
            self.line((ref, y), (x+(-2 if x < ref else 2), y), width=.14)
        self.line((x, y0), (x, y1), width=.17)
        self.arrow((x, y0), (0, 1)); self.arrow((x, y1), (0, -1))
        if label: self.text(x-2.5, (y0+y1)/2, label, size=2.55, rotate=90, mask=True)

    def leader(self, a, elbow, end, label, anchor='start'):
        self.poly([a, elbow, end], width=.18)
        self.text(end[0], end[1]+2.5, label, size=2.65, anchor=anchor, mask=True)


def stepped_shaft(dr, x, steps):
    left = [(x-steps[0][2]*SCALE/2, steps[0][0])]
    right = [(x+steps[0][2]*SCALE/2, steps[0][0])]
    for i, (a, b, diameter) in enumerate(steps):
        if i:
            left.append((x-diameter*SCALE/2, a))
            right.append((x+diameter*SCALE/2, a))
        left.append((x-diameter*SCALE/2, b))
        right.append((x+diameter*SCALE/2, b))
    dr.poly(left+list(reversed(right)), color='#56626A', width=.28,
            fill=PAPER, closed=True)


def build_drawing():
    dr = Drawing()
    dr.layer = 'grid'
    for x in range(GW+1):
        color, width = ('#D97A52', .28) if x % 50 == 0 else (
            ('#E6A283', .15) if x % 10 == 0 else (
                ('#F0C4AE', .10) if x % 5 == 0 else ('#F6DDD0', .065)))
        dr.line((x, 0), (x, GH), color, width)
    for y in range(GH+1):
        color, width = ('#D97A52', .28) if y % 50 == 0 else (
            ('#E6A283', .15) if y % 10 == 0 else (
                ('#F0C4AE', .10) if y % 5 == 0 else ('#F6DDD0', .065)))
        dr.line((0, y), (GW, y), color, width)
    for x in range(0, GW+1, 10):
        dr.text(x, -3.5, str(x), size=2.2, color='#A34E2C')
    for y in range(0, GH+1, 10):
        dr.text(-2.5, y, str(y), size=2.2, color='#A34E2C', anchor='end')
    dr.text(-8, -3.5, 'O', size=2.4, color='#A34E2C')

    blue='#1F54A3'
    slate='#52646C'
    dr.layer='housing'
    dr.rect(18,55,292,151,slate,.4)
    dr.rect(22,59,284,143,slate,.22)
    dr.layer='shafts'
    def horizontal(steps):
        top=[];bot=[]
        for a,b,d in steps:
            for x in (a,b):
                top.append((x,YI+d/4));bot.append((x,YI-d/4))
        dr.poly(top+bot[::-1],slate,.3,PAPER,True)
    horizontal([(235,254,35),(254,313,30),(313,344,25)])
    stepped_shaft(dr,X2,[(53,75,35),(75,185,40),(185,208,35)])
    stepped_shaft(dr,X3,[(53,80,45),(80,180,50),(180,214,45),(214,240,40)])
    dr.layer='gears'
    # Արտաքին և ներքին կոների բաժանարար ծայրերը, լիսեռների առանցքների հատումից։
    h,w=M.de1/4,M.de2/4
    k=1-M.psi
    x,y=X2,YI
    dr.poly([(x+k*w,y-k*h),(x+w,y-h),(x+w,y+h),(x+k*w,y+k*h)],INK,.44,'#E4EBF7',True)
    dr.poly([(x-w,y+h),(x-k*w,y+k*h),(x+k*w,y+k*h),(x+w,y+h),
             (x+w,y+h+7),(x-w,y+h+7)],INK,.44,'#E4EBF7',True)
    for sign in [-1,1]:
        dr.line((x,y),(x+sign*w,y+h),blue,.22,(3,.8,.45,.8))
        dr.line((x+k*w,y+sign*(k*h-2)),(x+w,y+sign*(h-2)),slate,.2)
        dr.line((x+sign*k*w,y+k*h),(x+sign*k*w,y+h+7),slate,.2)
    dr.line((x,y),(x+w,y-h),blue,.22,(3,.8,.45,.8))
    dr.line((x-10,y+h+7),(x-10,y+k*h),slate,.2)
    dr.line((x+10,y+h+7),(x+10,y+k*h),slate,.2)
    for xx,d,b0,seat in [(X2,M.dc1,M.bc1,40),(X3,M.dc2,M.bc2,50)]:
        top,bot=YII+b0/4,YII-b0/4
        out=(d+2*M.mc)/4
        dr.rect(xx-out,bot,2*out,b0/2,INK,.42,'#E6F2EE')
        for sign in [-1,1]:
            for radius,col,dash in [(d/4,blue,(2,.6)),((d-2.5*M.mc)/4,slate,()),(seat/4,slate,())]:
                xx1=xx+sign*radius
                dr.line((xx1,bot),(xx1,top),col,.22,dash)
    dr.layer='supports'
    for key,(i,x,y) in SUPPORTS.items():
        code,d,D,B,*_=M.bearings[i-1]
        for side in [-1,1]:
            x0,y0,w,h=x+(d if side==1 else -D)/4,y-B/4,(D-d)/4,B/2
            if i==1:x0,y0,w,h=x-B/4,y+(d if side==1 else -D)/4,B/2,(D-d)/4
            dr.rect(x0,y0,w,h,INK,.32,PAPER)
            dr.line((x0,y0),(x0+w,y0+h),width=.23)
            dr.line((x0,y0+h),(x0+w,y0),width=.23)
    dr.layer='axes'
    for a,b in [((X2,49),(X2,214)),((X3,49),(X3,245)),((X2-16,YI),(349,YI)),((24,YII),(218,YII))]:
        dr.line(a,b,slate,.22,(6,1,.8,1))
    dr.layer='dimensions'
    dr.hdim(X3,X2,222,'a<sub>w</sub> = 180',208)
    dr.hdim(X3-72.75,X3+72.75,136,'d₂ = 291',147)
    dr.hdim(X2-17.25,X2+17.25,181,'d₁ = 69',171.5)
    dr.vdim(147.75,170.25,12,'45',27.75)
    dr.vdim(146.5,171.5,222,'50',210.75)
    dr.hdim(X2-M.de2/4,X2+M.de2/4,121,'d<sub>e2</sub> = 209',112.75)
    dr.vdim(YI-M.de1/4,YI+M.de1/4,250,'',244.25)
    dr.text(246,116,'d<sub>e1</sub> = 55',2.7,mask=True)
    dr.hdim(265,305,66,'80',74)
    dr.vdim(61,200,8,'278',18)
    dr.layer='labels'
    for key,(i,x,y) in SUPPORTS.items():
        if i==1:dr.text(x,y+22,key+' · '+M.bearings[i-1][0],3,mask=True)
        else:dr.text(x+(33 if i==2 else -38),y,key+' · '+M.bearings[i-1][0],3,mask=True)
    dr.text(102,250,'III · Ելք',3.7,blue,mask=True)
    dr.text(192,231,'II · Միջանկյալ լիսեռ',3.2,blue,mask=True)
    dr.text(334,104,'I · Մուտք',3.7,blue,mask=True)
    dr.text(275,155,'II · Գլանական',4,mask=True)
    dr.text(275,146,'z = 23 / 97     m = 3',3,blue,mask=True)
    dr.text(57,104,'I · Կոնական',4,mask=True)
    dr.text(57,95,'z = 20 / 76     m<sub>e</sub> = 2,75',3,blue,mask=True)
    dr.text(57,87,'R<sub>e</sub> = 108,06     b = 27,01',3,blue,mask=True)
    dr.text(51,65,'δ₁ = 8',3,mask=True)
    dr.text(102,27,'ԿՈՆԱԳԼԱՆԱԿԱՆ ՌԵԴՈՒԿՏՈՐ',5.1,mask=True)
    dr.text(102,17,'Գագիկ Ներսիսյան    /    №1 · տող 4    /    նախնական հարմարադասում',2.9,mask=True)
    dr.layer='caption'
    dr.text(289,248,'A3    /    M 1:2    /    չափերը՝ մմ',4.1,mask=True)
    dr.text(289,234,'Լիսեռների d՝ 25 / 30 / 40',3.4,mask=True)
    dr.text(289,225,'Նստեցումներ՝ 30 / 35 / 45 և 35 / 40 / 50',3.1,mask=True)
    dr.text(275,34,'Ստուգիչ սանդղակ · 100 մմ թղթի վրա',3.1,mask=True)
    for i in range(10):
        dr.rect(225+10*i,23,10,2.5,INK,.22,INK if i%2==0 else PAPER)
    for i in range(0,101,20):dr.text(225+i,18,str(i),2.6,mask=True)
    dr.text(355,149,'n₁ = 12 500 պտ/ր',3.4,blue,mask=True)
    dr.text(355,139,'n₃ ≈ 779,98 պտ/ր',3.4,blue,mask=True)
    dr.text(355,129,'Pդ = 22,5 կՎտ',3.4,blue,mask=True)
    dr.text(355,64,'Հենարանների',3,mask=True)
    dr.text(355,57,'դիրքերը նախնական են։',3,mask=True)
    return dr

def verify_geometry(dr):
    assert (X2-X3)/SCALE==M.aw
    assert math.isclose(math.hypot(M.de1/4,M.de2/4),M.re*SCALE)
    assert X3-(M.dc2+2*M.mc)/4>22
    assert M.de2/4+X2<265-19/4
    assert YI+M.de1/4+7 < YII-M.bc1/4
    assert len(corner_points(dr))>=80
    assert all(0<=p['x']<=GW and 0<=p['y']<=GH for p in corner_points(dr))
    for _,kind,args in dr.items:
        if kind=='text' and args[6]==0:
            x,y,t,size,_,anchor,*_=args
            w=text_width(t,size)
            left=x-{'middle':.5,'start':0,'end':1}[anchor]*w
            assert -12<=left and left+w<=GW+4,(t,left,w)
def find_font():
    candidates = [os.environ.get('REDUCER_FONT', ''),
                  '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
                  '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            pdfmetrics.registerFont(TTFont('DrawingUnicode', candidate))
            armenian=Path('/System/Library/Fonts/NotoSansArmenian.ttc')
            if armenian.exists():
                # This macOS collection stores the regular 400-weight face at index 6.
                pdfmetrics.registerFont(TTFont('DrawingArmenian',str(armenian),subfontIndex=6))
            return
    raise RuntimeError('Set REDUCER_FONT to an Armenian-capable Unicode TrueType font.')


def text_runs(text, size):
    """Small sub/sup runs keep mathematical indices portable in SVG and PDF."""
    runs = []
    for match in re.finditer(r'<(sub|sup)>(.*?)</\1>|([^<]+)', text):
        if match[3]:
            runs.append((match[3],size,0))
        else:
            runs.append((match[2],size*.7,size*(-.3 if match[1]=='sub' else .5)))
    result=[]
    for run,run_size,offset in runs:
        for fragment in re.findall(r'[\u0530-\u058f]+|[^\u0530-\u058f]+',run):
            font=('DrawingArmenian' if 0x530<=ord(fragment[0])<=0x58f
                  and 'DrawingArmenian' in pdfmetrics.getRegisteredFontNames() else 'DrawingUnicode')
            result.append((fragment,run_size,offset,font))
    return result


def text_width(text, size):
    return sum(pdfmetrics.stringWidth(run, font, run_size)
               for run,run_size,_,font in text_runs(text,size))


def svg_style(color, width, fill=None, dash=()):
    return (f' stroke="{color}" stroke-width="{f(width)}" fill="{fill or "none"}"'
            + (f' stroke-dasharray="{" ".join(map(f, dash))}"' if dash else ''))


def corner_points(dr):
    """Pick actual outline vertices, excluding grid, dimensions and symbol strokes."""
    points = {}
    counts = dict(housing=0, shafts=0, gears=0, supports=0)
    sides = ['ձախ ստորին', 'աջ ստորին', 'աջ վերին', 'ձախ վերին']
    for layer, kind, args in dr.items:
        if layer not in counts or not (kind == 'rect' or kind == 'poly' and args[-1]):
            continue
        index = counts[layer]
        counts[layer] += 1
        if layer == 'housing':
            feature = 'Իրան՝ ' + ('արտաքին եզրագիծ' if index == 0 else 'ներքին եզրագիծ')
        elif layer == 'shafts':
            feature = ['I', 'II', 'III'][index] + ' լիսեռ'
        elif layer == 'gears':
            gear = GEARS[index]
            feature = gear['label'] + ' աստիճանի ' + ('անվակ' if gear['part'] == 1 else 'անիվ')
        elif index < 2*len(SUPPORTS):
            support = list(SUPPORTS)[index//2]
            feature = support + ' հենարան՝ ' + ('կես 1' if index % 2 == 0 else 'կես 2')
        else:
            feature = 'Ներքին հենարանների գոտի'
        if kind == 'rect':
            x, y, w, h = args[:4]
            vertices = [(x,y), (x+w,y), (x+w,y+h), (x,y+h)]
        else:
            vertices = args[0]
        for number, (x,y) in enumerate(vertices):
            key = (round(x,6), round(y,6))
            corner = sides[number] if kind == 'rect' else f'եզրակետ {number+1}'
            description = feature + ' · ' + corner
            if key not in points:
                points[key] = dict(id=f'P{len(points)+1:03d}', x=x, y=y,
                                   labels=[], layers=[])
            point = points[key]
            point['labels'].append(description)
            if layer not in point['layers']:
                point['layers'].append(layer)
    return list(points.values())


def corner_svg(dr):
    parts = ['<g class="corner-points" data-layer="corners">']
    for point in corner_points(dr):
        key, x, y = point['id'], f(point['x']), f(point['y'])
        label = ' / '.join(point['labels'])
        title = f'{key} · {label} · x = {n(point["x"],3)}, y = {n(point["y"],3)} մմ'
        parts.append(f'<g id="corner-{key}" class="corner-point" data-corner="{key}" '
                     f'data-x="{x}" data-y="{y}" data-label="{html.escape(label,quote=True)}" '
                     f'data-owners="{" ".join(point["layers"])}" '
                     f'transform="translate({x} {f(GH-point["y"])})" '
                     f'role="button" tabindex="0" aria-haspopup="dialog" '
                     f'aria-label="{html.escape(title,quote=True)}">'
                     f'<title>{html.escape(title)}</title>'
                     '<circle class="corner-hit" r="1.5"/>'
                     '<circle class="corner-halo" r="1.15"/>'
                     '<circle class="corner-dot" r="0.55"/></g>')
    parts.append('</g>')
    return ''.join(parts)


def make_svg(dr, with_corners=False, *, page_size=(PW,PH), grid_origin=(GX,GY),
             grid_height=GH, title='Ռեդուկտորի նախնական հարմարադասում՝ A3, M 1:2',
             description='Մուտքը աջից է, ելքը՝ ձախ վերևից։ Կոնական և գլանական զույգեր, 180 մմ միջառանցքային հեռավորություն։'):
    pw,ph=page_size;gx,gy=grid_origin;gh=grid_height
    layers = {}
    for layer, kind, args in dr.items:
        parts = layers.setdefault(layer, [])
        if kind == 'line':
            a, b, color, width, dash = args
            parts.append(f'<line x1="{f(a[0])}" y1="{f(gh-a[1])}" x2="{f(b[0])}" y2="{f(gh-b[1])}"{svg_style(color,width,dash=dash)}/>')
        elif kind == 'rect':
            x, y, w, h, color, width, fill, dash = args
            parts.append(f'<rect x="{f(x)}" y="{f(gh-y-h)}" width="{f(w)}" height="{f(h)}"{svg_style(color,width,fill,dash)}/>')
        elif kind == 'poly':
            points, color, width, fill, closed = args
            path = 'M'+' L'.join(f'{f(x)} {f(gh-y)}' for x,y in points)+(' Z' if closed else '')
            parts.append(f'<path d="{path}"{svg_style(color,width,fill)}/>')
        else:
            x, y, text, size, color, anchor, rotate, mask = args
            w = text_width(text, size)
            start = {'start': 0, 'middle': -w/2, 'end': -w}[anchor]
            parts.append(f'<g transform="translate({f(x)} {f(gh-y)}) rotate({f(-rotate)})">')
            if mask:
                parts.append(f'<rect x="{f(start-.65)}" y="{f(-size*.62)}" width="{f(w+1.3)}" height="{f(size*1.12)}" fill="{PAPER}"/>')
            cursor=start
            for run,run_size,offset,font in text_runs(text,size):
                parts.append(f'<text x="{f(cursor)}" y="{f(-offset)}" dominant-baseline="central" font-size="{f(run_size)}" fill="{color}">{html.escape(run)}</text>')
                cursor+=pdfmetrics.stringWidth(run,font,run_size)
            parts.append('</g>')
    body = ''.join(f'<g data-layer="{key}">{"".join(parts)}</g>' for key,parts in layers.items())
    if with_corners:
        assert grid_height==GH and grid_origin==(GX,GY) and page_size==(PW,PH)
        body += corner_svg(dr)
    role = 'group' if with_corners else 'img'
    return (f'<svg id="layout" xmlns="http://www.w3.org/2000/svg" width="{f(pw)}mm" height="{f(ph)}mm" viewBox="0 0 {f(pw)} {f(ph)}" role="{role}" aria-labelledby="drawing-title drawing-desc">'
            f'<title id="drawing-title">{html.escape(title)}</title>'
            f'<desc id="drawing-desc">{html.escape(description)}</desc>'
            '<style>text{font-family:"Noto Sans Armenian","Arial Unicode MS",Arial,sans-serif}g[hidden]{display:none}</style>'
            f'<rect width="{f(pw)}" height="{f(ph)}" fill="{PAPER}"/>'
            f'<g transform="translate({f(gx)} {f(gy)})">{body}</g></svg>')


def make_pdf(dr, *, name=NAME, page_size=(PW,PH), grid_origin=(GX,GY), grid_height=GH,
             title='Ռեդուկտորի նախնական հարմարադասում · A3 · M 1:2'):
    pw,ph=page_size;gx,gy=grid_origin
    path = OUT / f'{name}.pdf'
    c = canvas.Canvas(str(path), pagesize=(pw*mm, ph*mm), pageCompression=1,
                      initialFontName='DrawingUnicode')
    c.setTitle(title)
    c.setAuthor('Gago · Տարբերակ 4')
    c.setFillColor(HexColor(PAPER)); c.rect(0, 0, pw*mm, ph*mm, stroke=0, fill=1)
    c.translate(gx*mm, (ph-gy-grid_height)*mm); c.scale(mm, mm)
    for layer, kind, args in dr.items:
        c.saveState()
        if kind == 'text':
            x, y, text, size, color, anchor, rotate, mask = args
            w = text_width(text, size)
            start = {'start': 0, 'middle': -w/2, 'end': -w}[anchor]
            c.translate(x, y); c.rotate(rotate)
            if mask:
                c.setFillColor(HexColor(PAPER))
                c.rect(start-.65, -size*.5, w+1.3, size*1.12, stroke=0, fill=1)
            c.setFillColor(HexColor(color))
            cursor=start
            for run,run_size,offset,font in text_runs(text,size):
                c.setFont(font,run_size)
                c.drawString(cursor, -run_size*.34+offset, run)
                cursor+=pdfmetrics.stringWidth(run,font,run_size)
        else:
            if kind == 'line':
                a, b, color, width, dash = args
                c.setStrokeColor(HexColor(color)); c.setLineWidth(width); c.setDash(dash)
                c.line(*a, *b)
            elif kind == 'rect':
                x,y,w,h,color,width,fill,dash = args
                c.setStrokeColor(HexColor(color)); c.setLineWidth(width); c.setDash(dash)
                if fill:c.setFillColor(HexColor(fill))
                c.rect(x,y,w,h,stroke=1,fill=int(bool(fill)))
            else:
                points,color,width,fill,closed = args
                c.setStrokeColor(HexColor(color)); c.setLineWidth(width)
                if fill:c.setFillColor(HexColor(fill))
                p=c.beginPath();p.moveTo(*points[0])
                for point in points[1:]:p.lineTo(*point)
                if closed:p.close()
                c.drawPath(p,stroke=1,fill=int(bool(fill)))
        c.restoreState()
    c.showPage();c.save()
    doc=pymupdf.open(path)
    assert len(doc)==1
    assert abs(doc[0].rect.width/mm-pw)<.001 and abs(doc[0].rect.height/mm-ph)<.001
    doc[0].get_pixmap(dpi=300, alpha=False).save(OUT/f'{name}.png')


PAGE_CSS = r'''
:root{color-scheme:light;--ink:#1d2326;--muted:#59676e;--line:#d8dfe1;--blue:#1f54a3}
*{box-sizing:border-box}body{margin:0;background:#f4f5f3;color:var(--ink);font:16px/1.6 "Noto Sans Armenian",Arial,sans-serif}
main{max-width:1500px;margin:auto;padding:28px 24px}a{color:var(--blue)}h1{font-size:clamp(1.5rem,3vw,2.1rem);margin:12px 0 6px}h2{font-size:1.2rem;margin:0 0 12px}
p{margin:8px 0 18px}.intro{max-width:950px;color:var(--muted)}.bar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between;margin:20px 0 10px}
.downloads,.zoom{display:flex;gap:6px;flex-wrap:wrap}button,.downloads a{font:inherit;font-size:.9rem;border:1px solid var(--line);background:#fff;color:var(--ink);padding:7px 13px;border-radius:5px;text-decoration:none;cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:white;border-color:var(--ink)}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #9cc2fb;outline-offset:3px}
.layers{display:flex;gap:18px;flex-wrap:wrap;font-size:.9rem;margin:12px 0}.layers label{cursor:pointer}.layers input{accent-color:var(--blue)}
.sheet-scroll{overflow:auto;max-height:82vh;border:1px solid #cdd4d7;background:#e5e7e3}.sheet-inner{width:100%;min-width:0}.sheet-inner svg{display:block;width:100%;height:auto}
.readout{display:flex;gap:20px;flex-wrap:wrap;padding:9px 12px;background:white;border:1px solid var(--line);border-top:0;font-size:.85rem;font-variant-numeric:tabular-nums;min-height:42px}
.tip{font-size:.87rem;color:var(--muted)}.info{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:28px}.card{padding:22px;background:#fff;border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:.87rem}th,td{padding:7px 9px;text-align:left;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}th{font-weight:600}.table-wrap{overflow:auto}ol{padding-left:24px}li{margin:9px 0}
.measure-overlay{pointer-events:none}.measure-overlay line,.measure-overlay circle{stroke:#c12a3b;stroke-width:.35;fill:white}.measure-overlay line{stroke-dasharray:2 1}
.corner-point{cursor:pointer;outline:none}.corner-hit{fill:transparent;stroke:none}.corner-dot{fill:#fffdf8;stroke:#1f54a3;stroke-width:.28}.corner-halo{fill:none;stroke:#1f54a3;stroke-width:.25;opacity:0}
.corner-point:hover .corner-dot,.corner-point:focus .corner-dot,.corner-point.is-selected .corner-dot{fill:#1f54a3}.corner-point:hover .corner-halo,.corner-point:focus .corner-halo,.corner-point.is-selected .corner-halo{opacity:1}
.corner-popup{position:fixed;z-index:10;width:300px;max-width:calc(100vw - 24px);max-height:calc(100dvh - 24px);overflow-y:auto;padding:18px;border:1px solid #91afd4;border-radius:9px;background:#fff;box-shadow:0 8px 32px #18273430;font-size:.9rem}.corner-popup[hidden]{display:none}
.corner-popup strong{display:block;padding-right:28px;font-size:1.05rem;color:var(--blue)}.corner-popup p{margin:8px 0}.corner-popup .popup-close{position:absolute;right:9px;top:8px;padding:2px 10px;font-size:1.2rem}.corner-values{display:flex;flex-wrap:wrap;gap:4px 18px;font-variant-numeric:tabular-nums;font-weight:600}.corner-popup .tip{font-size:.78rem;margin-bottom:12px}
@media(max-width:850px){main{padding:18px 12px}.info{grid-template-columns:1fr}.card{padding:17px}.sheet-scroll{max-height:70vh}}
@page{size:A3 landscape;margin:0}@media print{html,body{margin:0;background:white;width:420mm;height:297mm}main{padding:0;max-width:none}main>*:not(.sheet-scroll){display:none!important}.sheet-scroll{border:0;max-height:none;overflow:visible}.sheet-inner{width:420mm!important;min-width:0!important}.sheet-inner svg{width:420mm;height:297mm}.measure-overlay,.corner-points,.corner-popup{display:none}}
'''

PAGE_JS = r'''
(() => {
 const svg=document.getElementById('layout'),inner=document.querySelector('.sheet-inner'),scroller=document.querySelector('.sheet-scroll');
 const fmt=v=>v.toFixed(2).replace('.',',');
 const exact=v=>Number(v).toFixed(3).replace('.',',');
 const corners=[...svg.querySelectorAll('[data-corner]')],popup=document.getElementById('corner-popup');
 const pointOf=corner=>({x:Number(corner.dataset.x),y:Number(corner.dataset.y)});
 let selected=null,first=null;
 const closeCorner=(restoreFocus=false)=>{
  const previous=selected;popup.hidden=true;selected?.classList.remove('is-selected');selected=null;
  if(restoreFocus&&previous&&!previous.hasAttribute('hidden'))previous.focus({preventScroll:true});
 };
 const placePopup=()=>{
  if(!selected||popup.hidden)return;
  const r=selected.getBoundingClientRect(),w=popup.offsetWidth,h=popup.offsetHeight;
  const left=Math.max(12,Math.min(r.right+12,window.innerWidth-w-12));
  const top=Math.max(12,Math.min(r.bottom+10,window.innerHeight-h-12));
  popup.style.left=left+'px';popup.style.top=top+'px';
 };
 const showCorner=corner=>{
  selected?.classList.remove('is-selected');selected=corner;corner.classList.add('is-selected');
  document.getElementById('corner-name').textContent=corner.dataset.corner;
  document.getElementById('corner-description').textContent=corner.dataset.label;
  document.getElementById('corner-x').textContent='x = '+exact(corner.dataset.x)+' մմ';
  document.getElementById('corner-y').textContent='y = '+exact(corner.dataset.y)+' մմ';
  popup.hidden=false;placePopup();
 };
 const updateCorners=()=>{
  corners.forEach(corner=>corner.toggleAttribute('hidden',!corner.dataset.owners.split(' ').some(owner=>
   !svg.querySelector('[data-layer="'+owner+'"]').hasAttribute('hidden'))));
  if(selected&&(selected.hasAttribute('hidden')||svg.querySelector('[data-layer="corners"]').hasAttribute('hidden')))closeCorner();
 };
 document.getElementById('close-corner').addEventListener('click',()=>closeCorner(true));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!popup.hidden){e.preventDefault();closeCorner(true);}});
 document.addEventListener('pointerdown',e=>{if(!popup.contains(e.target)&&!e.target.closest('[data-corner]'))closeCorner();});
 corners.forEach(corner=>corner.addEventListener('keydown',e=>{
  if(e.key==='Enter'||e.key===' '){e.preventDefault();showCorner(corner);document.getElementById('close-corner').focus({preventScroll:true});}
 }));
 scroller.addEventListener('scroll',placePopup,{passive:true});window.addEventListener('resize',placePopup);
 document.querySelectorAll('[data-toggle]').forEach(input=>input.addEventListener('change',()=>{
  svg.querySelectorAll('[data-layer="'+input.dataset.toggle+'"]').forEach(g=>g.toggleAttribute('hidden',!input.checked));
  updateCorners();
 }));
 document.querySelectorAll('[data-zoom]').forEach(button=>button.addEventListener('click',()=>{
  const x=(scroller.scrollLeft+scroller.clientWidth/2)/scroller.scrollWidth,y=(scroller.scrollTop+scroller.clientHeight/2)/scroller.scrollHeight;
  const z=Number(button.dataset.zoom);inner.style.width=100*z+'%';inner.style.minWidth=z===1?'0':540*z+'px';
  document.querySelectorAll('[data-zoom]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
  scroller.scrollLeft=x*scroller.scrollWidth-scroller.clientWidth/2;scroller.scrollTop=y*scroller.scrollHeight-scroller.clientHeight/2;
  placePopup();
 }));
 const position=e=>{const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const m=svg.getScreenCTM();if(!m)return null;const q=p.matrixTransform(m.inverse());return {x:q.x-22,y:270-(q.y-9.5)};};
 const valid=p=>p&&p.x>=0&&p.x<=380&&p.y>=0&&p.y<=270;
 svg.addEventListener('pointermove',e=>{const corner=e.target.closest('[data-corner]'),p=corner?pointOf(corner):position(e);document.getElementById('coordinates').textContent=valid(p)?'Թղթի վրա՝ x = '+(corner?exact(p.x):fmt(p.x))+', y = '+(corner?exact(p.y):fmt(p.y))+' մմ':'Կուրսորը ցանցից դուրս է';});
 const ns='http://www.w3.org/2000/svg',overlay=document.createElementNS(ns,'g');overlay.setAttribute('class','measure-overlay');svg.append(overlay);
 document.getElementById('clear-measure').addEventListener('click',()=>{first=null;overlay.replaceChildren();document.getElementById('distance').textContent='Չափելու համար ընտրեք երկու կետ։';});
 const addMeasurementPoint=p=>{
  if(!valid(p))return;
  const point=document.createElementNS(ns,'circle');point.setAttribute('cx',p.x+22);point.setAttribute('cy',270-p.y+9.5);point.setAttribute('r','.8');
  if(!first){overlay.replaceChildren();overlay.append(point);first=p;document.getElementById('distance').textContent='Ընտրեք երկրորդ կետը։';return;}
  const line=document.createElementNS(ns,'line');line.setAttribute('x1',first.x+22);line.setAttribute('y1',270-first.y+9.5);line.setAttribute('x2',p.x+22);line.setAttribute('y2',270-p.y+9.5);overlay.append(line,point);
  const d=Math.hypot(p.x-first.x,p.y-first.y);document.getElementById('distance').textContent='Հեռավորություն՝ '+fmt(d)+' մմ թուղթ = '+fmt(2*d)+' մմ իրական չափ';first=null;
 };
 document.getElementById('measure-corner').addEventListener('click',()=>{if(selected)addMeasurementPoint(pointOf(selected));});
 svg.addEventListener('click',e=>{
  const hit=e.target.closest('[data-corner]');
  if(hit){
   if(e.detail===0){showCorner(hit);return;}
   // Overlapping touch targets resolve to the nearest exact vertex.
   const p=position(e);
   if(!p){showCorner(hit);return;}
   const nearest=corners.filter(c=>!c.hasAttribute('hidden')).reduce((best,c)=>{
    const q=pointOf(c),d=Math.hypot(q.x-p.x,q.y-p.y);return d<best.distance?{corner:c,distance:d}:best;
   },{corner:hit,distance:Infinity}).corner;
   showCorner(nearest);return;
  }
  closeCorner();addMeasurementPoint(position(e));
 });
})();
'''


def make_page(svg):
    points = [('O (I)',X2,YI),('P (I)',X2+M.db2/4,YI+M.db1/4),('O₁ (II)',X2,YII),('O₂ (II)',X3,YII)]
    points += [(key,x,y) for key,(_,x,y) in SUPPORTS.items()]
    rows = ''.join(f'<tr><td>{key}</td><td>{n(x)}</td><td>{n(y)}</td></tr>' for key,x,y in points)
    return f'''<!doctype html><html lang="hy"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ռեդուկտորի հարմարադասում · A3</title><style>{PAGE_CSS}</style></head><body><main>
<a href="index.html">← Մեքենամասերի տեսություն</a><h1>Ռեդուկտորի հարմարադասում</h1>
<p class="intro">Աջից մտնող I լիսեռը ուղղահայաց է II-ին։ II և III լիսեռները զուգահեռ են։ Ելքը ձախից վեր է ուղղված։ A3 թերթ՝ 420 × 297 մմ, ցանց՝ 1 × 1 մմ, մասշտաբ՝ <b>1:2</b>։</p>
<p class="tip">Դասախոսին ցույց տալու համար՝ <a href="eskiz_review.pdf">պարզ էսքիզը (PDF)</a>, <a href="eskiz_review.png">նկարը (PNG)</a> կամ <a href="eskiz_review.svg">վեկտորային տարբերակը (SVG)</a>։</p>
<div class="bar"><div class="downloads"><a href="{NAME}.pdf" download>PDF · A3</a><a href="{NAME}.svg" download>SVG · վեկտորային</a><a href="{NAME}.png" download>PNG · 300 dpi</a></div>
<div class="zoom" role="group" aria-label="Մեծացում"><button data-zoom="1" aria-pressed="true">Ամբողջը</button><button data-zoom="2" aria-pressed="false">×2</button><button data-zoom="3" aria-pressed="false">×3</button><button id="clear-measure">Մաքրել չափումը</button></div></div>
<div class="layers">{''.join(f'<label><input type="checkbox" data-toggle="{key}" checked> {label}</label>' for key,label in [('grid','Ցանց'),('dimensions','Չափեր'),('gears','Անիվներ'),('shafts','Լիսեռներ'),('housing','Իրան'),('supports','Հենարաններ'),('corners','Անկյունների կետեր')])}</div>
<div class="sheet-scroll" tabindex="0" aria-label="Մեծացվող A3 գծագիր"><div class="sheet-inner">{svg}</div></div>
<div class="readout"><span id="coordinates">Կոորդինատները՝ ցանցի ձախ ստորին O կետից։</span><span id="distance" aria-live="polite">Չափելու համար ընտրեք երկու կետ։</span></div>
<p class="tip">Սեղմեք անկյան կապույտ կետին՝ նրա կոորդինատները բացելու համար։ Մոտ կետերն ընտրելու համար մեծացրեք գծագիրը։ Բացված պատուհանի «Օգտագործել չափման մեջ» կոճակով կարելի է չափել հենց ճշգրիտ կետերի միջև։ Կետերը հասանելի են նաև Tab և Enter ստեղներով։</p>
<p class="tip">Տպելու համար ներբեռնեք PDF-ը և ընտրեք A3, 100% / «Իրական չափ»։ 100 մմ սանդղակը տպված թղթի վրա պետք է չափվի ճիշտ 100 մմ։</p>
<div class="info"><section class="card"><h2>Ինչպես գծել նույն թերթը</h2><ol>
<li>O սկզբնակետից աջ չափեք 102 և 192 մմ։ Տարեք III և II լիսեռների ուղղաձիգ առանցքները։ Իրական 180 մմ միջառանցքային հեռավորությունը թղթի վրա 90 մմ է։</li>
<li>Հորիզոնական մուտքի առանցքն անցկացրեք y = 92 մմ բարձրությամբ։ Կոները կառուցեք (192, 92) հատման կետից։ Արտաքին բաժանարար կետն ստանալու համար գնացեք 52,25 մմ աջ և 13,75 մմ վեր։ Ներքին կետի համար այս երկու քայլերը բազմապատկեք 0,75-ով։</li>
<li>Գլանական զույգի կենտրոններն ընկած են y = 159 մմ գծի վրա։ Աջում գծեք 37,5 × 25 մմ, ձախում՝ 148,5 × 22,5 մմ ուղղանկյուն։ Եզրերի փոքր վերածածկումը ատամների կառչման գոտին է։ Կապույտ գծերը բաժանարարներն են։</li>
<li>Հենարանները տեղադրեք ըստ աղյուսակի։ Բոլոր իրական տրամագծերն ու լայնությունները կիսեք։ Իրանի հիմնական պատի համար թողեք 4 մմ։ Գծագրի չափագրումները ցույց են տալիս իրական չափերը։</li></ol>
<p class="tip">Անիվների, լիսեռների և առանցքակալների տվյալները՝ <a href="kinematik_hashvark.html">տետրում</a>։ Հարմարադասման սկզբունքը՝ <a href="EUDV31.pdf#page=87">ձեռնարկի §7.2-ում</a>։</p></section>
<section class="card"><h2>Կենտրոնների կոորդինատները թղթի վրա</h2><div class="table-wrap"><table><thead><tr><th>Կետ</th><th>x, մմ</th><th>y, մմ</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="tip">O (I)՝ կոների գագաթ։ P (I)՝ միջին հատույթի կառչման կետ։ O₁ և O₂՝ գլանական անվակի և անիվի կենտրոններ։ A և B՝ լիսեռների հենարանների կենտրոնները։</p></section>
<section class="card"><h2>Ինչն է հաշվարկված, ինչը՝ ընտրված</h2><p>Անիվների տրամագծերն ու լայնությունները, 180 մմ միջառանցքային հեռավորությունը, լիսեռների տրամագծերը և առանցքակալների գաբարիտները վերցված են մեր հաշվարկից։</p>
<p>Ատամնազույգերի և հենարանների առանցքային դիրքերը նախնական ընտրված են այս թերթի համար։ Ներքին հենարանների ամրացումը, առանցքակալների կարգավորումը և հավաքման եղանակը պետք է ճշտել կառուցվածքը մշակելիս։</p>
<p>Կափարիչներն ու կնքումներն այս սկզբնական թերթում դեռ մանրամասնված չեն։ 36306 և 36307 առանցքակալների 12° կոնտակտի անկյունն ու հենարանների վերջնական տեղադրությունը մնում են ստուգման ենթակա։</p></section>
<section class="card"><h2>Ընտրված դասավորության երկարությունները</h2><div class="table-wrap"><table><tr><th>Մեծություն</th><th>Իրական չափը, մմ</th></tr>
<tr><td>I լիսեռի A₁–B₁</td><td>80</td></tr>
<tr><td>II լիսեռի A₂–B₂</td><td>278</td></tr>
<tr><td>III լիսեռի A₃–B₃</td><td>278</td></tr>
<tr><td>A₁-ից մինչև P-ի պրոյեկցիան I առանցքի վրա</td><td>{n(2*(265-X2)-M.db2/2)}</td></tr>
<tr><td>A₂-ից մինչև P-ի պրոյեկցիան II առանցքի վրա</td><td>{n(2*(YI-61)+M.db1/2)}</td></tr></table></div>
<p class="tip">Այս երկարությունները նկարագրված նախնական դասավորության արդյունքն են։ Կառուցվածքը վերջնականացնելուց հետո դրանցով կարելի է սկսել հենարանային հակազդումների և ամրության ստուգումները։</p></section></div>
</main><div id="corner-popup" class="corner-popup" role="dialog" aria-labelledby="corner-name" aria-describedby="corner-description" hidden>
<button id="close-corner" class="popup-close" aria-label="Փակել կոորդինատները">×</button>
<strong id="corner-name"></strong><p id="corner-description"></p>
<p class="corner-values"><span id="corner-x"></span><span id="corner-y"></span></p>
<p class="tip">Կոորդինատները՝ թղթի վրա, ցանցի ձախ ստորին O կետից։</p>
<button id="measure-corner">Օգտագործել չափման մեջ</button></div>
<script>{PAGE_JS}</script></body></html>'''


def main():
    find_font()
    dr=build_drawing();verify_geometry(dr)
    svg=make_svg(dr)
    (OUT/f'{NAME}.svg').write_text('<?xml version="1.0" encoding="utf-8"?>\n'+svg)
    (OUT/f'{NAME}.html').write_text(make_page(make_svg(dr,with_corners=True)))
    make_pdf(dr)
    print('Built A3 420 × 297 mm at 1:2; grid spacing = 1 paper mm.')
    print('Validated gear centre distances, layout spans, page size and font coverage.')
    for ext in ['html','svg','pdf','png']:
        p=OUT/f'{NAME}.{ext}';print(p.relative_to(OUT.parent),p.stat().st_size,'bytes')


if __name__ == '__main__':
    main()
