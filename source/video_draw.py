"""Render the figures for the Armenian variant 4 reducer lesson (Pillow, PyMuPDF)."""
from functools import lru_cache
import math
from pathlib import Path
import model as M

from video_lesson import CHAPTERS

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1600, 900
NAVY = '#142e3c'
INK = '#173744'
MUTED = '#4d6871'
TEAL = '#137c72'
TEAL_PALE = '#d6efe5'
BLUE = '#225e93'
BLUE_PALE = '#e0ebfa'
GOLD = '#ac5b17'
GOLD_PALE = '#faecd8'
PAPER = '#fffef9'
RULE = '#cedbd5'
BG = '#f0f3ec'
@lru_cache(None)
def font(size, bold=False):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        pass
    try:
        import matplotlib
        path = Path(matplotlib.get_data_path()) / 'fonts/ttf' / name
        return ImageFont.truetype(str(path), size)
    except (ImportError, OSError):
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', size)


def label(d, xy, value, size=26, color=INK, bold=False, anchor='lm', width=None):
    value = str(value)
    while width and size > 14 and font(size, bold).getlength(value) > width:
        size -= 1
    d.text(xy, value, font=font(size, bold), fill=color, anchor=anchor)


def lines(value, width, size, bold=False):
    result = []
    for paragraph in str(value).splitlines():
        row = ''
        for word in paragraph.split():
            test = row + ' ' + word if row else word
            if row and font(size, bold).getlength(test) > width:
                result.append(row)
                row = word
            else:
                row = test
        if row:
            result.append(row)
    return result


def text_box(d, value, rect, size, color, bold=False):
    x, y, right, bottom = rect
    while size >= 16:
        wrapped = lines(value, right-x, size, bold)
        step = round(size * 1.42)
        if len(wrapped)*step <= bottom-y and all(font(size, bold).getlength(s) <= right-x for s in wrapped):
            break
        size -= 1
    for row in wrapped:
        label(d, (x, y), row, size, color, bold, anchor='lt')
        y += step


def arrow(d, start, end, color=TEAL, width=5, head=14):
    d.line((start, end), fill=color, width=width)
    theta = math.atan2(end[1]-start[1], end[0]-start[0])
    d.polygon([end] + [(end[0]-head*math.cos(theta+a), end[1]-head*math.sin(theta+a))
                        for a in (-.48,.48)], fill=color)


def dimension(d, x1, x2, y, text, color=INK):
    for x in (x1, x2):
        d.line((x, y-9, x, y+9), fill=color, width=2)
    arrow(d, (x1+14,y), (x1,y), color, 2, 10)
    arrow(d, (x1,y), (x2,y), color, 2, 10)
    label(d, ((x1+x2)/2,y-23), text, 23, color, True, 'mm', width=max(240, x2-x1-12))


def progress(t, start=0, finish=1):
    return min(1, max(0, (t-start)/(finish-start)))


def strip(d, text, color=TEAL):
    d.line((35,506,873,506), fill=RULE, width=2)
    label(d, (36,535), text, 23, color, True, width=838)


def heading(d, title):
    label(d, (35,42), title, 30, INK, True, width=840)


def gear(d, cx, cy, r, teeth, angle, color, fill):
    # Four flanks per tooth; the dashed-looking inner line is the pitch circle.
    # The circles meet at the pitch point, independently of the schematic flank shape.
    addendum = 2*r/teeth
    points = []
    for i in range(teeth):
        for offset, radius in ((-.5, r-1.18*addendum),(-.24,r+addendum),
                               (.17,r+addendum),(.44,r-1.18*addendum)):
            theta = angle+(i+offset)*math.tau/teeth
            points.append((cx+radius*math.cos(theta),cy+radius*math.sin(theta)))
    d.polygon(points, fill=fill)
    d.line(points+[points[0]], fill=color, width=2, joint='curve')
    inner = .72*r
    d.ellipse((cx-inner,cy-inner,cx+inner,cy+inner),outline=color,width=2)
    for i in range(3):
        theta = angle+math.tau*i/3
        d.line((cx,cy,cx+.61*r*math.cos(theta),cy+.61*r*math.sin(theta)), fill=color, width=3)
    for a in range(0,360,12):
        d.arc((cx-r,cy-r,cx+r,cy+r),a,a+6,fill=color,width=2)
    hole = max(6,r*.12)
    d.ellipse((cx-hole,cy-hole,cx+hole,cy+hole),fill=PAPER,outline=color,width=3)


def bars(d, title, rows, maximum, unit, t, colors=None):
    heading(d,title)
    max_text=f'{maximum:g}'.replace('.',',')
    label(d,(862,87),f'{max_text} {unit}',20,MUTED,anchor='rm')
    for i,(name,value,shown) in enumerate(rows):
        y=121+i*116
        color = (colors or [BLUE,TEAL,GOLD])[i]
        label(d,(39,y),name,24,INK,True)
        label(d,(862,y),f'{shown} {unit}',25,color,True,'rm')
        d.rounded_rectangle((40,y+25,862,y+49),radius=8,fill=BG)
        width=822*value/maximum*progress(t, .15*i, min(1,.7+.15*i))
        if width>2:d.rounded_rectangle((40,y+25,40+width,y+49),radius=8,fill=color)


@lru_cache(maxsize=2)
def backdrop(chapter, title, note, formula, view):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 128), fill=NAVY)
    label(d, (44, 36), f'ՏԱՐԲԵՐԱԿ 4   /   {CHAPTERS[chapter]}', 22, '#a3d6c9', True, width=1425)
    label(d, (44, 87), title, 40, '#ffffff', True, width=1500)
    d.rounded_rectangle((968, 157, 1567, 724), radius=5, fill=PAPER, outline=RULE, width=2)
    d.rectangle((969, 158, 976, 723), fill=TEAL)
    label(d, (1003, 207), 'ԻՆՉՊԵ՞Ս Է ԱՇԽԱՏՈՒՄ' if view == 'scheme' else 'ԻՆՉՈ՞Ւ ԱՅՍ ՔԱՅԼԸ', 22, TEAL, True)
    text_box(d, note, (1003, 253, 1540, 468), 34, INK, True)
    d.rounded_rectangle((997, 489, 1542, 687), radius=10, fill=TEAL_PALE)
    text_box(d, formula.replace('    ', '\n'), (1018, 511, 1524, 673), 31, INK)

    d.rectangle((0, 770, W, H), fill=NAVY)
    return im


def frame(scene, phase, scene_index):
    """Render a single RGB frame. phase is the local animation fraction in [0, 1]."""
    t = progress(phase)
    view = scene['view']
    im = backdrop(scene['chapter'], scene['title'], scene['note'], scene['formula'], view).copy()
    d = ImageDraw.Draw(im)
    bx,by=33,157
    box=Image.new('RGB',(907,567),PAPER)
    fig=ImageDraw.Draw(box)
    if view=='scheme':scheme(fig,t)
    elif view=='cone':cone(fig,t)
    elif view=='spur':
        heading(fig,'Գլանական զույգ · տեսք առանցքների ուղղությամբ')
        phase=t*math.tau*2
        gear(fig,294,277,190,97,-phase*23/97,TEAL,TEAL_PALE)
        gear(fig,484+190*23/97,277,190*23/97,23,phase,BLUE,BLUE_PALE)
        label(fig,(78,219),'97',33,TEAL,True,'mm')
        label(fig,(600,226),'23',35,BLUE,True)
        dimension(fig,294,484+190*23/97,483,'')
        label(fig,(580,476),'180 մմ',23,INK,True)
        strip(fig,'III · ելքային անիվ                          II · տանող անվակ')
    elif view=='layout':
        box.paste(layout(),(0,0))
        x0,y0,x1,y1=[(159,50,500,429),(397,255,646,372),(86,136,521,239),(55,91,734,421)][scene_index-25]
        if t>.12:fig.rectangle((x0,y0,x1,y1),outline=TEAL,width=4)
        strip(fig,'Հարմարադասում · A3 · չափերը նշված են իրական միլիմետրերով')
    else:charts(fig,view,t)
    im.paste(box,(bx,by))
    d.rectangle((bx,by,bx+907,by+567),outline=RULE,width=2)
    label(d,(40,747),f'{scene_index+1:02}   /   30',18,MUTED,True)
    d.line((161,748,1560,748),fill=RULE,width=5)
    d.line((161,748,161+1399*(scene_index+1)/30,748),fill=TEAL,width=5)
    return im

@lru_cache(None)
def layout():
    return Image.open(ROOT/'harmanadasum_A3.png').convert('RGB').resize((904,639),Image.Resampling.LANCZOS).crop((0,53,904,558))

def cone(d,t):
    heading(d,'Կոնական զույգ · առանցքային հատույթ')
    x,y=394,370
    w,h=320,320/3.8
    d.rectangle((x-25,94,x+25,461),fill=BG,outline=MUTED,width=2)
    d.rectangle((x+260,y-20,864,y+20),fill=BG,outline=MUTED,width=2)
    d.polygon([(x-w,y-h-39),(x+w,y-h-39),(x+w,y-h),(x+.75*w,y-.75*h),(x-.75*w,y-.75*h),(x-w,y-h)],TEAL_PALE,TEAL,4)
    d.polygon([(x+w,y-h),(x+.75*w,y-.75*h),(x+.75*w,y+.75*h),(x+w,y+h)],BLUE_PALE,BLUE,4)
    for p in [(x-w,y-h),(x+w,y-h),(x+w,y+h),(x,78),(870,y)]:
        d.line((x,y,*p),fill=MUTED,width=2)
    d.ellipse((x-6,y-6,x+6,y+6),fill=GOLD)
    label(d,(x-24,y+27),'O',24,INK,True)
    dimension(d,x-w,x+w,189,'')
    label(d,(x-198,163),'dₑ₂ = 209 մմ',23,INK,True,'mm')
    label(d,(x-235,y-101),'76 ատամ',26,TEAL,True)
    label(d,(x+280,y+38),'20',26,BLUE,True,'mm')
    if t>.18:
        d.line((x+.75*w,y-.75*h,x+w,y-h),fill=GOLD,width=7)
        arrow(d,(819,190),(x+.875*w,y-.875*h-5),GOLD,3)
        label(d,(825,162),'b',28,GOLD,True)
    strip(d,'Միջին հատույթում՝ d₁ = 48,125 մմ,  d₂ = 182,875 մմ')

def scheme(d,t):
    d.rectangle((48,122,673,474),fill='#f6faf7',outline=RULE,width=4)
    for start,end,color in [((840,405),(550,405),BLUE),((453,121),(453,474),TEAL),((195,474),(195,52),GOLD)]:
        d.line((*start,*end),fill=color,width=16)
    for x in [195,453]:
        for y in [125,467]:
            for side in [-1,1]:
                a=x+side*22
                d.rectangle((a-12,y-12,a+12,y+12),fill=PAPER,outline=INK,width=2)
                for s in (-1,1):d.line((a-11,y-11*s,a+11,y+11*s),INK,2)
    for x in [613,662]:
        for y in [383,427]:
            d.rectangle((x-12,y-12,x+12,y+12),fill=PAPER,outline=INK,width=2)
            for s in (-1,1):d.line((x-11,y-11*s,x+11,y+11*s),INK,2)
    d.rectangle((72,192,403,253),GOLD_PALE,GOLD,4)
    d.rectangle((403,187,501,258),TEAL_PALE,TEAL,4)
    d.polygon([(323,329),(583,329),(583,370),(548,382),(358,382),(323,370)],TEAL_PALE,TEAL,4)
    d.polygon([(548,382),(583,370),(583,440),(548,428)],BLUE_PALE,BLUE,4)
    d.rounded_rectangle((732,365,876,445),radius=12,fill=BLUE_PALE,outline=BLUE,width=3)
    label(d,(804,405),'Շարժիչ',23,BLUE,True,'mm')
    for i,(x,y,text,color) in enumerate([(286,223,'97',GOLD),(453,223,'23',TEAL),(455,354,'76',TEAL),(565,405,'20',BLUE)]):
        label(d,(x,y),text,20,color,True,'mm')
    for x,y,p,r0,clr in [(195,223,-4*t/M.u/M.v,24,GOLD),(453,297,4*t/M.u,19,TEAL),(705,405,4*t,18,BLUE)]:
        d.ellipse((x-r0,y-r0,x+r0,y+r0),fill=PAPER,outline=clr,width=3)
        d.line((x,y,x+(r0-3)*math.cos(math.tau*p),y+(r0-3)*math.sin(math.tau*p)),clr,5)
    span=97*math.cos(4*math.tau*t/M.u/M.v)
    for k in [1,-1]:
        d.polygon([(195,48),(195+k*span,34),(195+k*span,64)],fill=GOLD)
    label(d,(340,51),'Ելք · թիակ',25,GOLD,True)
    label(d,(718,210),'II · գլանական',23,TEAL,True,width=171)
    label(d,(718,322),'I · կոնական',23,BLUE,True,width=171)
    arrow(d,(804,461),(720,461),BLUE,4)
    arrow(d,(404,316),(404,270),TEAL,4)
    arrow(d,(145,184),(145,148),GOLD,4)
    strip(d,'Պտույտի ցուցիչները դանդաղեցված են։ Չափերը պայմանական են։')

def charts(d,view,t):
    names=['I · մուտքային','II · միջանկյալ','III · ելքային']
    table={
     'speed':('Լիսեռների պտուտաթվերը',M.N,12500,'պտ/ր','n₃ = 12 500 / (3,8 × 97/23)'),
     'power':('Հզորությունը լիսեռների վրա',M.P,25,'կՎտ','Յուրաքանչյուր անցումից հետո հզորությունը փոքրանում է։'),
     'omega':('Անկյունային արագությունը',M.W,1350,'ռադ/վ','Հաշվարկի հիմքում ճշգրիտ պտուտաթվերն են։'),
     'torque':('Ոլորող մոմենտը',M.T,280000,'Ն·մմ','T₃ / T₁ ≈ 14,93'),
     'material':('Կարծրությունը',[260,234],300,'HB','Պողպատ 45 · մխում յուղում · աղյուսակ 2.1',['Անվակ','Անիվ']),
     'force1':('I աստիճան · անվակի բեռնվածքը',[M.ft,M.fr,M.fa],800,'Ն','α = 20° · δ₁ ≈ 14,74°',['Շրջանային','Շառավղային','Առանցքային']),
     'force2':('II աստիճան · անվակի բեռնվածքը',[M.fc,M.rc,0],2000,'Ն','Ուղղատամ զույգ · α = 20°',['Շրջանային','Շառավղային','Առանցքային']),
     'contact':('Կոնտակտային լարումները',[M.shb,M.shc,M.limit],500,'Ն/մմ²','Երկու զույգերի համար վերցվում է փոքր սահմանը։',['Կոնական','Գլանական','Թույլատրելի']),
     'bend':('Առավելագույն ծռման լարումները',[max(M.sfb),max(M.sfc),min(M.Flim)],250,'Ն/մմ²','Ցույց է տրված երկու թույլատրելի արժեքներից փոքրը։',['Կոնական','Գլանական','Փոքր սահման']),
     'diam':('Նվազագույն տրամագծերը',M.dmin,40,'մմ','[τ] = 10 / 20 / 30 Ն/մմ²'),
     'seats':('Անիվների նստեցման տրամագծերը',[35,40,50],50,'մմ','Առանցքակալների համար՝ 30 / 35 / 45 մմ'),
     'bearing':('Առանցքակալների արտաքին տրամագծերը',[72,80,100],100,'մմ','Նախնական ընտրություն · հավելված 2',['36306','36307','309'])}
    title,values,bound,unit,foot,*special=table[view]
    data=[(name,val,M.n(val,4 if view=='power' else 2).removesuffix(',00')) for name,val in zip(special[0] if special else names,values)]
    bars(d,title,data,bound,unit,t)
    strip(d,foot)
