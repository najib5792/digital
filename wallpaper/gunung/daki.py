import sys, datetime as dt, math, random
import numpy as np, cv2, cairocffi as cairo
W,H=1179,2556
d=dt.date.fromisoformat(sys.argv[1]); out=sys.argv[2]
n=d.timetuple().tm_yday; N=dt.date(d.year,12,31).timetuple().tm_yday
random.seed(11)
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
# per month: zenith, mid, horizon, aurora
P=[("#050a1f","#182a5c","#e98a7a","#4ff0c0"),("#080a24","#2c2a66","#f095a0","#8a9cff"),("#0a0c28","#3a2a68","#ff9e80","#c07cff"),
   ("#04162c","#11486a","#9fd8b8","#5affc8"),("#041a2e","#0f5066","#cfe0a0","#7affb0"),("#08163a","#2a4a80","#ffc184","#60d8ff"),
   ("#0c1442","#453a80","#ff9a68","#ff8ab8"),("#140f3c","#5a3278","#ff7d70","#ff70c0"),("#120c34","#4c2a6c","#f2789a","#b080ff"),
   ("#0a0a2a","#32246a","#d8709c","#70b0ff"),("#050c26","#1c2e6a","#9a8ad8","#50e8e0"),("#040920","#152a60","#e8879a","#46f0c4")]
zen,mid,hor,aur=map(rgb,P[d.month-1])
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
def grad(x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for s,col in stops: g.add_color_stop_rgba(s,*(col if len(col)==4 else (*col,1)))
    return g
def path(pts):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
def fill(pts,src):
    path(pts)
    if isinstance(src,cairo.Pattern): c.set_source(src)
    else: c.set_source_rgba(*src)
    c.fill()
def circ(x,y,r,col):
    c.arc(x,y,r,0,7); c.set_source_rgba(*(col if len(col)==4 else (*col,1))); c.fill()
def radial(x,y,r,col,a):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*col,a); g.add_color_stop_rgba(.5,*col,a*.35); g.add_color_stop_rgba(1,*col,0)
    c.set_source(g); c.arc(x,y,r,0,7); c.fill()
c.set_source(grad(0,0,0,1750,[(0,zen),(.55,mid),(1,hor)])); c.paint()
# aurora: soft vertical curtains
def arr(): 
    surf.flush(); return np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4)
q=(W//4,H//4)
a=np.zeros((q[1],q[0]),np.float32)
for base,amp,ph,st in [(175,45,0.3,.75),(245,35,2.4,.5)]:
    for x in range(q[0]):
        y=base+amp*math.sin(x/55+ph)+14*math.sin(x/17+ph*3)
        k=st*(.55+.45*math.sin(x/6.5+ph*5)*math.sin(x/23))
        h=110
        for j in range(h):
            yy=int(y-j)
            if 0<=yy<q[1]: a[yy,x]+=k*(1-j/h)**1.8
a=cv2.resize(cv2.GaussianBlur(a,(0,0),4),(W,H))*.55
buf=arr()
buf[...,:3]=np.clip(buf[...,:3]+a[...,None]*np.array(aur[::-1],np.float32)*255,0,255).astype(np.uint8); surf.mark_dirty()
# stars
for _ in range(420):
    x,y=random.uniform(0,W),random.uniform(0,1300)**1.0; o=random.uniform(.2,.9)*(1-y/1600)
    circ(x,y,random.choice([.9,1.1,1.5,2.0]),(1,1,1,o))
for x,y in [(150,240),(1040,420),(930,900),(110,1010),(400,130)]:
    radial(x,y,26,(1,1,1),.5); c.set_line_width(1.6); c.set_source_rgba(1,1,1,.75)
    c.move_to(x-15,y); c.line_to(x+15,y); c.move_to(x,y-15); c.line_to(x,y+15); c.stroke(); circ(x,y,2.8,(1,1,1))
# moon
radial(195,940,210,(1,.93,.8),.35); circ(195,940,62,rgb("#fff3d8"))
for x,y,r in [(176,925,13),(214,955,9),(188,968,6),(216,918,5)]: circ(x,y,r,(.82,.76,.66,.45))
# sunset glow behind peak
radial(640,1600,780,hor,.65)
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def rough(pts,depth,amp):
    for _ in range(depth):
        new=[pts[0]]
        for p,q_ in zip(pts,pts[1:]):
            l=math.dist(p,q_); m=((p[0]+q_[0])/2+random.uniform(-.4,.4)*amp*l, (p[1]+q_[1])/2+random.uniform(-1,1)*amp*l)
            new+=[m,q_]
        pts=new
    return pts
def mist(y,h,al):
    c.set_source(grad(0,y-h,0,y+h,[(0,(*hor,0)),(.5,(*mix(hor,(1,1,1),.25),al)),(1,(*hor,0))])); c.rectangle(0,y-h,W,2*h); c.fill()
# far ranges
for pts,t,y in [([(-20,1560),(150,1350),(300,1520),(440,1400),(640,1560),(880,1330),(1040,1470),(1200,1340)],.30,1640),
                ([(-20,1720),(200,1520),(380,1700),(620,1620),(900,1590),(1020,1700),(1200,1540)],.55,1810)]:
    r=rough(pts,5,.11)
    col=mix(hor,zen,t+.15)
    fill(r+[(1200,H),(-20,H)],grad(0,1300,0,2000,[(0,mix(col,hor,0)),(1,mix(col,zen,.45))]))
    mist(y,130,.32)
# main mountain
peak=(640,1040)
left=rough([(-220,2420),(90,1960),(250,1800),(400,1480),(520,1310),peak],5,.075)
right=rough([peak,(735,1225),(850,1310),(950,1560),(1100,1780),(1360,2420)],5,.075)
body=left+right[1:]+[(1360,H),(-220,H)]
dark=mix(zen,(0,0,0),.15)
fill(body,grad(0,1040,0,2450,[(0,mix(mid,hor,.35)),(.45,mix(mid,zen,.55)),(1,dark)]))
c.save(); path(body); c.clip()
ridge=rough([peak,(672,1200),(625,1370),(720,1560),(690,1760),(810,2000),(760,2300),(840,2600)],5,.09)
fill(ridge+[(1400,2600),(1400,1000),(660,1000)],(*dark,.62))
# rock gullies
for _ in range(120):
    y=random.uniform(1150,2350); x=640+random.uniform(-1,1)*(y-1000)*.55
    side=-1 if x<660 else 1; l=random.uniform(50,170)
    fill([(x,y),(x+side*l*.35+random.uniform(8,28),y+l*.7),(x+side*l*.6,y+l)],(1,.8,.85,.05) if side<0 else (0,0,.05,.2))
# snow cap
edge=rough([(350,1420),(470,1400),(500,1500),(560,1350),(600,1450),(650,1330),(700,1480),(750,1370),(820,1500),(850,1390),(960,1470)],3,.14)
snow=[(300,980),(980,980),(980,1470)]+edge[::-1]
c.save(); path(snow); c.clip()
fill(body,grad(520,1100,760,1400,[(0,rgb("#fff6f2")),(1,mix(rgb("#ffd2d0"),hor,.35))]))
fill(ridge+[(1400,2600),(1400,1000),(660,1000)],(*mix(mid,(.6,.65,1),.35),.78))
for _ in range(45):
    y=random.uniform(1100,1430); x=640+random.uniform(-.45,.45)*(y-1030)
    fill([(x,y),(x+random.uniform(-25,25),y+random.uniform(40,100)),(x+9,y+12)],(*mix(mid,zen,.3),.35))
c.restore(); c.restore()
# rim light
c.set_line_width(3); c.move_to(*left[len(left)//2])
for p in left[len(left)//2:]: c.line_to(*p)
c.set_source_rgba(1,.85,.8,.8); c.stroke()
mist(2130,150,.16)
# trail (smooth switchbacks)
way=[(175,2225),(560,2190),(905,2110),(600,2030),(285,1940),(560,1870),(840,1770),(620,1700),(420,1615),(590,1550),(760,1490),(640,1450),(515,1395),(600,1340),(680,1285),(630,1250),(580,1205),(620,1140),(638,1062)]
way=[(x,1040+(y-1040)*.852) if y>1062 else (x,y) for x,y in way]
def cr(p,k=30):
    p=[p[0]]+p+[p[-1]]; o=[]
    for i in range(1,len(p)-2):
        for j in range(k):
            t=j/k
            o.append(tuple(.5*(2*p[i][a]+(-p[i-1][a]+p[i+1][a])*t+(2*p[i-1][a]-5*p[i][a]+4*p[i+1][a]-p[i+2][a])*t*t+(-p[i-1][a]+3*p[i][a]-3*p[i+1][a]+p[i+2][a])*t**3) for a in (0,1)))
    return o+[p[-2]]
T=cr(way); S=[0]
for a_,b in zip(T,T[1:]): S.append(S[-1]+math.dist(a_,b))
def at(day):
    s=S[-1]*(day-1)/(N-1); return (float(np.interp(s,S,[p[0] for p in T])),float(np.interp(s,S,[p[1] for p in T])))
def line(pts,w,col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(w); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*col); c.stroke()
done=[at(i) for i in range(1,n+1)]
for w,al in [(30,.07),(18,.12),(9,.25)]: line(done,w,(1,.62,.25,al))
line([at(i) for i in range(n,N+1)] if n<N else [at(N),at(N)],11,(.05,.04,.15,.35))
for i in range(1,N+1):
    x,y=at(i)
    if i<=n: circ(x,y,4.6,rgb("#ffe3ad"))
    else: circ(x,y,3.8,(1,1,1,.95))
c.select_font_face("Poppins",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
def text(x,y,t,s,col,anchor="m",sp=0):
    c.set_font_size(s); w=sum(c.text_extents(ch)[4]+sp for ch in t)-sp
    x-= w/2 if anchor=="m" else (w if anchor=="r" else 0)
    for ch in t:
        c.move_to(x,y); c.set_source_rgba(*(col if len(col)==4 else (*col,1))); c.show_text(ch); x+=c.text_extents(ch)[4]+sp
# month camps: flags
names="JAN FEB MAC APR MEI JUN JUL OGO SEP OKT NOV DIS".split()
for m in range(1,13):
    x,y=at(dt.date(d.year,m,1).timetuple().tm_yday); got=dt.date(d.year,m,1)<=d
    line([(x,y),(x,y-30)],3,(1,1,1,.9 if got else .5))
    fill([(x+1,y-30),(x+23,y-23),(x+1,y-16)],(*rgb("#ff7a3d"),1) if got else (1,1,1,.45))
    if m in (1,3,5,7,9,11):
        sd=-1 if x<590 or m==11 else 1
        text(x+sd*34,y+36,names[m-1],22,(1,1,1,.75),"r" if sd<0 else "l",2)
# summit
px,py=peak
radial(px,py-60,190,(1,.75,.4),.45)
line([(px,py+8),(px,py-100)],7,(1,1,1,1))
c.move_to(px+3,py-100); c.curve_to(px+40,py-116,px+62,py-78,px+108,py-88); c.line_to(px+92,py-62); c.line_to(px+108,py-40)
c.curve_to(px+62,py-30,px+40,py-68,px+3,py-52); c.close_path(); c.set_source_rgb(*rgb("#ff6a3d")); c.fill()
text(px+55,py-128,str(d.year+1),34,(1,1,1),"m",3)
# climber
x,y=at(n); radial(x,y-34,105,(1,.66,.25),.65)
for w,col in [(23,(.08,.05,.18,1)),(14,(*rgb("#ff6a3d"),1))]:
    line([(x-19,y-3),(x-3,y-29),(x+17,y-4)],w,col); line([(x-2,y-32),(x+8,y-58)],w+8,col); line([(x+6,y-52),(x+30,y-38)],w-4,col)
line([(x+31,y-42),(x+39,y+2)],4,(1,1,1,1))
circ(x-17,y-49,18,(.08,.05,.18,1)); circ(x-17,y-49,14,rgb("#ffd166"))
circ(x+13,y-79,18,(.08,.05,.18,1)); circ(x+13,y-79,14,rgb("#ffe6cc"))
c.arc(x+13,y-83,15,math.pi,2*math.pi); c.set_source_rgb(*rgb("#ff6a3d")); c.fill()
radial(x+27,y-86,28,(1,1,.85),.95)
# pine forest
def pine(x,y,h,col):
    pts=[(x,y-h)]
    for k in range(1,5): pts+=[(x+h*.07*k+4,y-h+h*.22*k),(x+h*.035*k,y-h+h*.2*k)]
    pts+=[(x+4,y),(x-4,y)]
    for k in range(4,0,-1): pts+=[(x-h*.035*k,y-h+h*.2*k),(x-h*.07*k-4,y-h+h*.22*k)]
    fill(pts,col)
for row,(base,hh,col) in enumerate([(2390,120,mix(zen,mid,.25)),(2500,190,dark)]):
    x=-30
    while x<W+40:
        edge_=abs(x-590)/590
        pine(x,base+random.uniform(-10,25)-edge_**2*90,hh*random.uniform(.5,1)*(.45+edge_*.8),(*col,1)); x+=random.uniform(28,52)
    c.rectangle(0,base,W,H-base); c.set_source_rgb(*col); c.fill()
c.set_source(grad(0,2230,0,2450,[(0,(*dark,0)),(1,(*dark,.92))])); c.rectangle(0,2230,W,H-2230); c.fill()
radial(W/2,2195,300,dark,.85)
text(W/2,2175,f"HARI {n}",64,(1,1,1),"m",5)
bw=400; bx=(W-bw)/2
line([(bx,2209),(bx+bw,2209)],9,(1,1,1,.18)); line([(bx,2209),(bx+bw*n/N,2209)],9,(*rgb("#ff8a4d"),1))
left_=N-n
text(W/2,2260,f"{left_} hari lagi ke puncak" if left_ else "Sampai puncak!",30,(*rgb("#ffc2a0"),1),"m",1)
# grain
img=arr()[...,:3].astype(np.int16)
img+=np.random.default_rng(1).integers(-2,3,(H,W,1),np.int16)
cv2.imwrite(out,np.clip(img,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,86])
