"""Առաջադրանք №1 նախատեսված հակիրճ A4 էսքիզ։"""
import math
import harmanadasum as L

NAME = 'eskiz_review'
PAGE = (297,210)
SHRINK = .56
TITLE = 'Ռեդուկտորի էսքիզ · դասախոսի հետ քննարկելու համար'


def position(p):
    return (6+SHRINK*p[0],46+SHRINK*(p[1]-29))


def sketch():
    base=L.build_drawing();L.verify_geometry(base)
    dr=L.Drawing()
    layers={'housing','shafts','gears','supports','axes','dimensions'}
    for layer,kind,args in base.items:
        if layer not in layers and layer!='labels':
            continue
        if layer=='labels' and kind=='text' and args[1]<45:continue
        dr.layer=layer
        if kind=='line':
            a,b,color,width,dash=args
            dr.line(position(a),position(b),color,max(.12,width*SHRINK),
                    tuple(v*SHRINK for v in dash))
        elif kind=='rect':
            x,y,w,h,color,width,fill,dash=args
            x,y=position((x,y))
            dr.rect(x,y,w*SHRINK,h*SHRINK,color,max(.12,width*SHRINK),fill,
                    tuple(v*SHRINK for v in dash))
        elif kind=='poly':
            points,color,width,fill,closed=args
            dr.poly([position(p) for p in points],color,max(.12,width*SHRINK),fill,closed)
        else:
            x,y,text,size,color,anchor,rotate,mask=args
            x,y=position((x,y))
            dr.text(x,y,text,max(2.13,size*SHRINK),color,anchor,rotate,mask)

    dr.layer='review'
    dr.text(148.5,201,'ՌԵԴՈՒԿՏՈՐԻ ԷՍՔԻԶ',size=5.)
    dr.text(148.5,194,'Գագիկ Ներսիսյան · առաջադրանք №1 · տարբերակ 4 · չափերը՝ իրական մմ-ով · էսքիզը՝ պայմանական մասշտաբով',size=2.65)
    dr.line((10,190),(287,190),'#AAB2B4',.2)
    dr.line((208,43),(208,186),'#AAB2B4',.2)
    notes=[
        (182,'Մուտք և ելք',3.5),
        (175,'12 500 → 779,98 պտ/ր',3.1),
        (168,'Պահանջվող ելքը՝ 22,5 կՎտ',2.9),
        (157,'I աստիճան · կոնական',3.2),
        (149,'z₁ / z₂ = 20 / 76    ·    m<sub>e</sub> = 2,75',3),
        (142,'d<sub>e1</sub> / d<sub>e2</sub> = 55 / 209',3),
        (135,'R<sub>e</sub> = 108,06    ·    b = 27,01',3),
        (124,'II աստիճան · գլանական',3.2),
        (116,'z₁ / z₂ = 23 / 97    ·    m = 3',3),
        (109,'d₁ / d₂ = 69 / 291    ·    a<sub>w</sub> = 180',3),
        (102,'b₁ / b₂ = 50 / 45',3),
        (91,'Լիսեռներ և հենարաններ',3.2),
        (83,'I     25 / 30 / 35     ·    36306',3),
        (76,'II    30 / 35 / 40     ·    36307',3),
        (69,'III   40 / 45 / 50     ·    309',3),
        (58,'Թվերի հերթականությունը՝ լիսեռի,',2.55),
        (52,'առանցքակալի և անիվի նստեցման',2.55),
        (46,'տրամագծեր, ապա՝ հենարանի համարը։',2.55),
    ]
    for y,text,size in notes:
        dr.text(214,y,text,size=size,anchor='start')
    dr.line((10,37),(287,37),'#AAB2B4',.2)
    dr.text(12,30,'Կարելի՞ է այս դասավորությամբ սկսել A3 միլիմետրական թղթի վրա գծելը՝ M 1:2։',
            size=3.3,anchor='start')
    dr.text(12,22,'Խնդրում եմ ճշտել նաև կոնական զույգի ատամի տեսակը, հենարանների դիրքերը և մուտքային առանցքակալի թույլատրելի արագությունը։',
            size=2.75,anchor='start')
    dr.text(12,11,'Դիտողություններ՝',size=2.8,anchor='start')
    dr.line((41,10),(287,10),'#AAB2B4',.15)
    return dr


def main():
    L.find_font();dr=sketch()
    assert L.X2>L.X3
    for _,kind,args in dr.items:
        if kind=='text':
            x,y,text,size,_,anchor,rotate,_=args
            w=L.text_width(text,size)
            start={'start':0,'middle':-w/2,'end':-w}[anchor]
            a=math.radians(rotate)
            box=[(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a))
                 for u in [start,start+w] for v in [-size*.62,size*.62]]
            assert all(6<=px<=291 and 6<=py<=205 for px,py in box),(text,box)
    svg=L.make_svg(dr,page_size=PAGE,grid_origin=(0,0),grid_height=210,
        title=TITLE,description='Քննարկման էսքիզ. մուտքն աջում է, ելքը՝ ձախ վերևում։ Չափերը նշված են իրական միլիմետրերով։')
    (L.OUT/f'{NAME}.svg').write_text('<?xml version="1.0" encoding="utf-8"?>\n'+svg)
    L.make_pdf(dr,name=NAME,page_size=PAGE,grid_origin=(0,0),grid_height=210,title=TITLE)
    for ext in ['pdf','png','svg']:
        p=L.OUT/f'{NAME}.{ext}';print(p.relative_to(L.OUT.parent),p.stat().st_size,'bytes')


if __name__=='__main__':
    main()
