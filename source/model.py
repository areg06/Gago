"""Առաջադրանք №1, տող 4։ Բոլոր չափերն իրական մմ-ով են։"""
from math import pi, hypot, atan, degrees, cos, sin, tan, radians, ceil, sqrt, isclose

def n(x,k=2):
    return f'{x:.{k}f}'.replace('.',',')

def lerp(x,x0,x1,y0,y1):
    assert x0<=x<=x1
    return y0+(x-x0)*(y1-y0)/(x1-x0)

def yf(z):
    rows=[(17,4.26),(18,4.2),(19,4.11),(20,4.08),(21,4.01),(22,4.0),(24,3.92),(25,3.9),(26,3.88),(27,3.86),(28,3.84),(29,3.82),(30,3.80),(32,3.78),(37,3.71),(40,3.7),(45,3.68),(50,3.65),(60,3.62),(80,3.61),(100,3.6)]
    if z>=100:return 3.6
    for (a,b),(c,d) in zip(rows,rows[1:]):
        if a<=z<=c:return lerp(z,a,c,b,d)
    raise ValueError(z)

ni,no,po=12500,780,22.5
eb,ec,er=.97,.98,.99
eta=eb*ec*er**3
need=po/eta
motor=ceil(100*need)/100
u0=ni/no
a,b,c,d=20,76,23,97
u,v=b/a,d/c
N=[ni,ni/u,ni/u/v]
err=100*(N[2]/no-1)
W=[pi*x/30 for x in N]
P=[motor*er,motor*er**2*eb,motor*eta]
T=[p*1e6/w for p,w in zip(P,W)]
hours=5*270*8
cycles=60*N[2]*hours
HB=[260,234]
Hlim=[(2*h+70)/1.1 for h in HB]
Flim=[1.8*h/1.75 for h in HB]
limit=min(Hlim)
alpha=radians(20)

# Առաջին՝ կոնական զույգ։ Աղ. 3.3 և 3.7, գնդիկավոր, I, HB ≤ 350։
psi=.25
k0=1.2*1.15
demin=96.4*(T[1]*u*k0/(limit**2*(1-.5*psi)**2*psi))**(1/3)
de0=200
me=2.75
de1,de2=me*a,me*b
ang=atan(1/u)
ang2=pi/2-ang
re=hypot(de1,de2)/2
bw=psi*re
r=re-.5*bw
m=me*r/re
db1,db2=m*a,m*b
dae=[de1+2*me*cos(ang),de2+2*me*cos(ang2)]
dfe=[de1-2.4*me*cos(ang),de2-2.4*me*cos(ang2)]
theta=atan(1.2*me/re)
vb=pi*db1*N[0]/60000
q=psi*u/(2-psi)
khb=lerp(q,.4,.6,1.14,1.23)
kfb=lerp(q,.4,.6,1.29,1.47)
# Ըստ §3.2-ի՝ տանող անիվի ուժը և տարվողի մոմենտով կոնտակտային ստուգումը։
shb=275*1.7*.9*sqrt(2*T[1]*khb*hypot(u,1)/(.85*db1**2*bw*u**2))
shb_max=shb*sqrt(u*T[0]/T[1])
ft=2*T[0]/db1
fr=ft*tan(alpha)*cos(ang)
fa=ft*tan(alpha)*sin(ang)
zv=[a/cos(ang),b/cos(ang2)]
yfb=list(map(yf,zv))
sfb=[ft*kfb*y/(.85*bw*m) for y in yfb]

# Երկրորդ՝ գլանական զույգ։ Անհամաչափ դիրք՝ II։
kpre=1.15*1.1
amin=45.8*(v+1)*(T[1]*kpre/(limit**2*v*.25))**(1/3)
mc=3
dc1,dc2=mc*c,mc*d
aw=(dc1+dc2)/2
bc2=.25*aw
bc1=bc2+5
vc=pi*dc1*N[1]/60000
pc=bc2/dc1
khc=lerp(pc,.6,.8,1.06,1.08)
kfc=lerp(pc,.6,.8,1.12,1.17)*1.3
shc=275*1.76*.9*sqrt(T[1]*khc*(v+1)**3/(2*aw**2*bc2*v))
fc=2*T[1]/dc1
rc=fc*tan(alpha)
yfc=[yf(c),yf(d)]
sfc=[fc*kfc*y/(B*mc) for y,B in zip(yfc,[bc1,bc2])]
tau=[10,20,30]
dmin=[(16*t/(pi*s))**(1/3) for t,s in zip(T,tau)]
shafts=[5*ceil(x/5) for x in dmin]
bearings=[('36306',30,72,19,26.9,20.4),('36307',35,80,21,35,27.4),('309',45,100,25,52.7,30)]
wall=ceil(max(8,.025*aw+3,.05*re+1))
lid=ceil(max(7,.8*wall))

def verify():
    assert P[2]>=po and (motor-.01)*eta<po
    assert abs(N[-1]-no)<.03 and 2<=u<=4 and 3<=v<=6
    assert all(isclose(w*t/1e6,p) for w,t,p in zip(W,T,P))
    assert cycles>1e7 and 18<=a<=25 and c>=17
    assert demin<=de0<=de2 and bw<=10*me and .3<=bw/db1<=.8
    assert isclose(db1*N[0],db2*N[1]) and isclose(dc1*N[1],dc2*N[2])
    assert vb>12 and 10<vc<15 and amin<=aw and .01*aw<=mc<=.02*aw
    assert max(shb_max,shb,shc)<limit
    assert all(x<l for s in [sfb,sfc] for x,l in zip(s,Flim))
    assert all(x+5==row[1] for x,row in zip(shafts,bearings))
    assert shafts==[25,30,40] and wall==8 and lid==7
verify()
if __name__=="__main__":
    for key,value in list(globals().items()):
        if not key.startswith('_') and not callable(value):print(key,value)
