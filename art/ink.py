"""Shared ink brushes and the first stretch of the panoramic handscroll."""
import math
from math import cos, sin, pi
from pathlib import Path
from random import choice, gauss, randint, random, uniform

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

from paint import brush, clamp, image, noise, pixels, start

OUT = Path(__file__).resolve().parents[1] / "public" / "ink"
S = 2
W, H = 1600, 1000
DIM = W*S, H*S
INK = (24, 29, 28)
RED = (176, 38, 23)
RICE = (244, 240, 227)


def save_plate(name, plate):
    """A square register on the scroll. Feather the two joins, not the sky."""
    crop = plate.crop((600*S, 0, W*S, H*S)).convert("RGBA")
    edge = np.minimum(np.arange(1000*S), np.arange(1000*S)[::-1])
    fade = clamp(edge/(60*S))
    crop.putalpha(pixels(np.asarray(crop.getchannel("A")) * (fade*fade*(3-2*fade))))
    crop.resize((1440,1440), Image.Resampling.LANCZOS).save(
        OUT / f"{name}.webp", quality=89, method=5, alpha_quality=87)


def col(c, value, opacity=1):
    if isinstance(value, (int, float, np.floating)):
        c.set_source_rgba(value / 255, (value + 2) / 255, (value + 1) / 255, opacity)
    else:
        c.set_source_rgba(*(v / 255 for v in value), opacity)


def line(c, pts, value=INK, w=1, opacity=1):
    col(c, value, opacity)
    c.set_line_width(w)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.stroke()


def poly(c, pts, value=INK, opacity=1):
    col(c, value, opacity)
    for p in pts:
        c.line_to(*p)
    c.close_path()
    c.fill()


def dab(c, x, y, rx, ry, value, opacity=1, tilt=0):
    c.save()
    c.translate(x,y)
    c.rotate(tilt)
    c.scale(rx,ry)
    c.arc(0,0,1,0,2*pi)
    col(c,value,opacity)
    c.fill()
    c.restore()


def seedling(c, x, y, h, v, a=1):
    # Tiny cedars keep their individual silhouettes in the fog.
    r = uniform(.066, .21)*h
    dx = uniform(-.10,.10)*h
    y -= h
    p = [(x+dx,y)]
    for d in (1,-1):
        for j in range(1,14):
            t = (j if d==1 else 14-j)/13
            p.append((x+dx*(1-t)+r*d*t**.84*uniform(.34,1.15),y+h*(.88*t+uniform(-.042,.053))))
    poly(c,p,v,a)
    if h>7:
        line(c,[(x+dx,y),(x,y+h)],v,.021*h,a)


def bristle(c, coords, value, opacity=1, dry=.16):
    """Draw a pressure-tapered mark with a ragged perimeter."""
    pts=np.array(coords)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1))]
    n=max(8, int(s[-1]*.85))
    x,y,r=CubicSpline(s,pts)(np.linspace(0,s[-1],n)).T
    r=np.maximum(r,0)
    ang=np.arctan2(np.gradient(y),np.gradient(x))
    norm=np.stack([-np.sin(ang),np.cos(ang)])
    center=np.stack([x,y])
    per=[]
    for sign in [1,-1]:
        path=center+norm*r*sign*(1.+noise((n,1),14,4)[0]*dry)
        per.extend(path.T[::sign])
    poly(c,per,value,opacity)


def give_grain(img, strength, grain=1.):
    # Paper capillaries soften outlines; work premultiplied to avoid white edges.
    a=np.array(img.convert("RGBa"),dtype='f')
    dim=img.size
    yy,xx=np.mgrid[:dim[1],:dim[0]].astype('f')
    yy+=strength*S*(.32*noise(dim,7*S,6,.75)+.26*noise(dim,1))
    xx+=strength*S*(.36*noise(dim,11*S,6,.75)+.25*noise(dim,1))
    pigment=noise(dim,23*S,7,.70)*.053+noise(dim,1)*.078
    for i in range(4):
        p=map_coordinates(a[...,i],[yy,xx],order=1,mode='nearest')
        soft=gaussian_filter(p,1.51)
        a[...,i]=.91*p+.09*soft
    for i in range(3):
        a[...,i]+=grain*pigment*(a[...,i]*.52+a[...,3]*.19)
    return Image.frombytes("RGBa",dim,np.clip(a,0,255).astype('uint8').tobytes()).convert("RGBA")


def paper():
    start(481)
    x=np.arange(DIM[0],dtype='f')[None,:]/S
    y=np.arange(DIM[1],dtype='f')[:,None]/S
    cloud=noise(DIM,404*S,9,.637,2.8)
    g=noise(DIM,1.29,1)
    fibre=noise(DIM,8,3,.71,3.)
    tone=4.75-5.3*((x-673)/900)**2-5.2*((y-458)/600)**2
    tone+=1.72*cloud+1.16*fibre+3.1*g+1.45*noise(DIM,39*S,6,.6)
    mat=tone[...,None]+np.array([244.,240.,228.],dtype='f')
    c=brush((W,H),S)
    for _ in range(20400):
        px,py=uniform(0,W),uniform(0,H)
        d=uniform(-1.9,1.9)
        l=uniform(.25,7.)
        line(c,[(px,py),(px+cos(d)*.65*l,py+sin(d)*.65*l),(px+(cos(d)+.1)*l,py+sin(d)*l)],
             choice([(126,97,67), (255,255,255)]),uniform(.13,.5),uniform(.035,.185))
    for _ in range(3550):
        dab(c,uniform(0,W),uniform(0,H),uniform(.13,1.2),uniform(.12,.76),(98,69,51),uniform(.04,.23),uniform(-2,2))
    result=Image.alpha_composite(pixels(mat).convert("RGBA"),image(c))
    result.convert('RGB').resize((1600,1000),Image.Resampling.LANCZOS).save(
        OUT/'washi.webp', quality=91,method=5)


def mount(coords, power, depth, rough, trees=0, lean=-.31, width=W):
    top=max(0,int(min(v for _,v in coords)-rough*4-45))
    bot=min(799,int(max(v for _,v in coords)+depth*1.2))
    win=(width*S,(bot-top)*S)
    x=np.arange(win[0],dtype='f')/S
    y=np.arange(win[1],dtype='f')[:,None]/S+top
    course=PchipInterpolator(*zip(*coords))(x).astype('f')
    course+=noise((win[0],1),S*44,7,.66).ravel()*rough*.64
    dy=y-course
    wind=noise(win,143*S,8,.62,4.6)
    bulk=noise(win,61*S,6,.56,.58)
    rake=noise(win,21*S,6,.69,.28)
    detail=noise(win,11*S,5,.66,.42)
    xx=x*S+S*(lean*dy+13*bulk+1.6*rake)
    yy=np.broadcast_to((y-top)*S,xx.shape)
    veins=map_coordinates(rake,[yy,xx],order=1,mode='reflect')
    dry=map_coordinates(detail,[yy,xx],order=1,mode='reflect')
    shadow=np.tanh(gaussian_filter(np.gradient(course)*S,rough*S*.95))
    tint=clamp(.71+.235*shadow+.14*bulk+.115*veins+.069*dry+.039*rake)
    tint=clamp(tint+.18*(dy<3.4)+.125*clamp(1-dy/19))
    edge=clamp(dy*S+.6)
    if trees:
        c=brush((width,bot-top),S)
        density=noise((win[0],1),32*S,5,.65).ravel()
        for i in range(int(11800*width/W/trees)):
            j=randint(0,win[0]-1)
            ht=uniform(.3,1.35)*trees*(.63+.38*density[j])
            if ht>1.3:
                seedling(c,j/S,course[j]-top+uniform(0,ht*.46),ht,11,uniform(.48,1))
        edge=np.maximum(edge,np.asarray(image(c))[...,3]/255.)
    falloff=clamp(1.02-dy/depth+wind*.217+dry*.054)
    out=np.zeros((H*S,width*S),dtype='f')
    out[top*S:bot*S]=edge*tint*power*falloff
    return out


def distant():
    start(884)
    # Extend each ridge beyond the first view so it can pan continuously.
    width=2680
    dim=width*S,H*S
    x=np.arange(dim[0],dtype='f')[None,:]/S
    y=np.arange(dim[1],dtype='f')[:,None]/S
    fog=noise(dim,144*S,6,.62,6)
    mountains=np.zeros_like(fog)
    layers=[
        ([(0,272),(53,324),(141,396),(360,540),(503,354),(587,383),(632,304),(657,315),
          (696,256),(733,307),(805,244),(833,201),(860,249),(905,307),(999,390),
          (1151,323),(1218,256),(1326,217),(1395,128),(1453,226),(1527,80),(1600,106)],.165,279,13,0),
        ([(0,390),(50,461),(136,469),(199,522),(381,540),(511,479),(602,391),
          (642,370),(669,337),(722,377),(765,289),(812,349),(860,367),(932,413),(1091,509),
          (1176,371),(1227,382),(1250,317),(1291,274),(1315,288),(1405,159),(1458,252),
          (1501,214),(1600,311)],.34,215,15,5),
        ([(0,436),(118,579),(481,624),(553,549),(631,469),(693,427),(737,452),(806,359),
          (873,414),(931,394),(1062,505),(1191,447),(1275,387),(1361,362),(1424,272),(1501,326),(1600,223)],.5,163,13,8),
        ([(0,521),(89,616),(425,650),(510,621),(597,541),(625,566),(683,517),
          (762,514),(815,471),(923,514),(1037,575),(1168,530),(1317,410),(1370,447),(1455,395),(1600,291)],.56,132,7.5,15),
        ([(0,585),(65,618),(169,653),(470,685),(555,631),(646,572),(715,604),(824,536),
          (953,574),(1179,571),(1324,489),(1417,475),(1508,439),(1600,355)],.76,98,6.5,18),
        ([(0,644),(100,667),(352,686),(502,676),(575,644),(755,573),(878,604),(980,614),(1178,615),
          (1260,551),(1375,552),(1470,484),(1552,527),(1600,499)],.74,104,4,20)
    ]
    coast=[
        [(1670,200),(1800,130),(1890,315),(2010,374),(2112,213),(2190,331),(2320,355),(2409,197),(2570,340),(2680,182)],
        [(1680,232),(1720,378),(1877,273),(1988,402),(2098,351),(2198,425),(2330,378),(2451,319),(2549,215),(2680,332)],
        [(1703,335),(1780,264),(1938,463),(2110,417),(2200,485),(2331,515),(2460,398),(2590,349),(2680,250)],
        [(1705,468),(1826,391),(2031,529),(2140,483),(2258,561),(2332,533),(2441,489),(2527,427),(2680,401)],
        [(1700,506),(1819,556),(1914,487),(2040,596),(2149,563),(2286,614),(2430,532),(2526,463),(2648,539),(2680,509)],
        [(1710,585),(1810,518),(1993,626),(2136,635),(2242,657),(2311,602),(2497,571),(2610,527),(2680,584)]
    ]
    for i,(coords,*args) in enumerate(layers):
        mass=mount(coords+coast[i],*args,lean=[.18,-.39,-.31,.25,.16,-.28][i],width=width)
        mountains=mass+mountains*(1.-clamp(mass*1.91))
    fade=clamp((x-425)/283+fog*.063)**1.28
    fade=np.maximum(fade,clamp((124-x)/195))
    fade=np.maximum(fade,.6*clamp((y-532)/164))
    mountains*=.077+.92*fade
    mountains*=clamp((685-y)/57+.18*fog)
    ridge=np.clip(mountains*1.13,0,.96)
    c=brush((width,H),S)
    for k in range(6900):
        px=uniform(0,width)
        py=644+random()**1.7*247
        r=uniform(1,24)*(1+.002*(py-648))
        a=uniform(.01,.31)*max(0,1-(py-630)/320)*(.14+.86*min(1,abs(px-410)/400))
        dab(c,px,py,r,uniform(.095,.58),40,a,gauss(0,.009))
    wash=np.asarray(image(c))[...,3]/255.
    water=noise(dim,84*S,6,.57,17)
    lake=clamp((y-624)/78)*clamp((936-y)/256)*clamp(.098+.051*water+.092*fog)
    result=np.zeros((*dim[::-1],4),dtype='uint8')
    result[...,:3]=(43,58,59)
    result[...,3]=255*clamp(ridge+wash+lake)
    landscape=Image.fromarray(result).copy()

    cx,cy,rad=984,304,141
    r=np.hypot(x-cx,y-cy)
    pigment=noise(dim,36*S,7,.64)
    mask=clamp((rad-r+.62*pigment)*S+.43)
    mask*=1.-clamp((y-297)/144+fog*.116-.045)
    mask*=1.-.74*clamp((ridge-.06)*2.9)
    mask*=1.-clamp((fog-1.12)*.41)*clamp((y-230)/84)
    red=9.7*pigment+6.3*noise(dim,1)+.091*(y-cy)-.024*(x-cx)
    result[...,:3]=np.clip(np.array([182,47,26])+red[...,None],0,255)
    result[...,3]=255*clamp(mask*(.955+pigment*.044))
    sun=Image.fromarray(result).crop((820*S,140*S,1148*S,468*S))
    sun.resize((480,480),Image.Resampling.LANCZOS).save(OUT/'sun.webp',quality=90,method=5)
    c=brush((width,H),S)
    for xx,yy,size,angle in [(652,262,7,-.46),(701,215,10,-.18),(712,244,4,.43),
                (755,221,7,-.37),(772,190,4,.73),(788,207,5,.19),(821,185,3,-.58),
                (912,316,3,.49),(881,288,4,.22),(1239,247,4,-.41),(1271,204,7,.21),
                (1681,272,9,.2),(1717,290,5,-.34),(1766,307,5,.5),(1856,320,4,.19),
                (2127,289,10,-.29),(2197,261,7,.14),(2160,305,6,.58),(2245,224,4,.37)]:
        c.save()
        c.translate(xx,yy)
        c.rotate(angle)
        c.scale(size,size)
        poly(c,[(-1,-.46),(-.54,-.465),(-.19,-.28),(.08,.046),(.36,-.23),(.91,-.265),(.51,-.106),(.23,.126),(.02,.43),(-.22,-.076),(-.48,-.28)],16,.94)
        c.restore()
    final=Image.alpha_composite(landscape,image(c))
    final.resize((3752,1400),Image.Resampling.LANCZOS).save(
        OUT/"hills.webp",quality=87,method=5,alpha_quality=84)


def mixpoint(a,b,t):
    return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)


def drop(a,dy):
    return a[0],a[1]+dy


def sweep(a,b,bow,n=20):
    return [drop(mixpoint(a,b,i/n),4*(i/n)*(1-i/n)*bow) for i in range(n+1)]


def fortwall(c, a, b, floor, v, unit):
    l,r=(a[0]-1.15*unit,floor),(b[0]+1.95*unit,floor-.9*unit)
    poly(c,[a,b,r,l],v)
    line(c,[a,b],12,unit*.37)
    for _ in range(int((r[0]-l[0])*(floor-a[1])*2.9/unit**2)):
        s,t=random(),random()
        left=mixpoint(a,l,t**1.4)
        right=mixpoint(b,r,t**1.4)
        x,y=mixpoint(left,right,s)
        y+=.8*unit*sin(pi*t)
        sx,sy=unit*uniform(.34,1.14),unit*uniform(.12,.52)
        tint=choice([18,26,59,99,121,153,237])
        poly(c,[(x,y),(x+sx*.7,y-sy*.2),(x+sx,y+.66*sy),
                (x+sx*.4,y+sy),(x-sx*.11,y+.87*sy)],tint,uniform(.16,.68))
    for edge in [sweep(a,l,2.),sweep(b,r,3.)]:
        line(c,edge,12,.3*unit)
        for p in edge[::2]:
            line(c,[p,drop(p,unit*.62)],181,.18*unit,.52)


def gable(c,x,y,w,h,slope,lit):
    a=(x-w*.52,y-w*.5*slope-h*.03)
    b=(x+w*.52,y+w*.5*slope-h*.05)
    peak=(x-.016*w,y-h)
    poly(c,[a,peak,b],225 if lit else 145)
    for i in [-2,-1,0,1,2]:
        q=x+w*i*.061
        line(c,[(q,y-.11*h),(q,y-(.59-.1*abs(i))*h)],18,w*.046)
    cap=sweep(a,peak,h*.13)+sweep(peak,b,h*.13)
    line(c,[a,b],16,w*.028)
    line(c,[drop(p,h*.095) for p in cap],27,w*.045)
    line(c,[drop(p,h*.039) for p in cap],224,w*.05)
    line(c,[drop(p,-.035*h) for p in cap],15,w*.067)
    line(c,[drop(p,-.075*h) for p in cap],174,w*.012)
    dab(c,*peak,w*.048,w*.048,14)


def face(c,a,b,h,front,tier,last):
    w=abs(a[0]-b[0])
    v=uniform(212,237) if front else uniform(121,166)
    poly(c,[drop(a,-h),drop(b,-h),b,a],v)
    for i in range(int(w/1.65)):
        p=mixpoint(a,b,random())
        line(c,[p,drop(p,-h)],choice([29,236]),uniform(.16,.98),uniform(.07,.3))
    # Plaster and dark timber joints.
    for dh,k,val in [(0,.11,24),(-.07,.018,195),(-.12,.05,25),(-.85,.24,15),(-.67,.05,99)]:
        line(c,[drop(a,h*dh),drop(b,h*dh)],val,max(.36,h*k))
    n=max(2,round(w/(.57*h)))
    for i in range(n+1):
        point=mixpoint(a,b,i/n)
        line(c,[drop(point,-h*.94),point],29,h*(.07 if i in (0,n) else .027))
        if i==n:
            break
        mid=mixpoint(a,b,(i+.5)/n)
        span=uniform(.048,.097) if tier==0 else uniform(.09,.158)
        sill=.238 if not last else .157
        if last or i%3==1:
            window=w/n*.68
            poly(c,[(mid[0]-window*.5,mid[1]-h*.66),(mid[0]+window*.5,mid[1]-h*.66),
                    (mid[0]+window*.5,mid[1]-h*sill),(mid[0]-window*.5,mid[1]-h*sill)],17)
            for u in range(1,4):
                xp=mid[0]+window*(u/4-.5)
                line(c,[(xp,mid[1]-h*.66),(xp,mid[1]-h*sill)],176,h*.018)
        else:
            line(c,[drop(mid,-h*.557),drop(mid,-h*.39)],19,h*span)
    if last:
        for j in range(int(w/h*9)+1):
            point=mixpoint(a,b,j/(int(w/h*9)+1))
            line(c,[drop(point,-h*.24),drop(point,h*.025)],21,h*.03)
        for z in (.1,.21):
            line(c,[drop(a,-h*z),drop(b,-h*z)],17,h*.046)


def roof(c,l,k,r,a,b,h,front=True):
    sides=[(l,k,a,b,h*.24),(k,r,b,b,h*.215)]
    for j,(p,q,s,t,u) in enumerate(sides):
        brim=sweep(p,q,u,36)
        ridge=sweep(s,t,.08*h,36)
        poly(c,brim+ridge[::-1],uniform(26,43) if j==0 else 18)
        n=max(6,round((q[0]-p[0])/max(h*.095,1.)))
        for i in range(n):
            f=i/n
            base=drop(mixpoint(p,q,f),4*f*(1-f)*u)
            head=drop(mixpoint(s,t,f),4*f*(1-f)*h*.08)
            line(c,sweep(head,base,uniform(.021,.113)*h,8),choice([9,20,100,205,217]),
                 uniform(.017,.06)*h,uniform(.15,.63))
            line(c,[drop(base,-h*.008),drop(base,h*.066)],14,.043*h)
        for dh,val,lw in [(.034,9,.118),(-.042,184,.035),(-.086,25,.054)]:
            line(c,[drop(o,dh*h) for o in brim],val,lw*h)
    for p,q in [(l,a),(k,b),(r,b),(a,b)]:
        path=sweep(p,q,.11*h if p!=a else .061*h)
        line(c,path,11,h*.15)
        line(c,[drop(p,-.073*h) for p in path],198,max(.34,h*.024))
        line(c,[drop(p,-.094*h) for p in path],21,max(.36,h*.023))
    for p in (l,k,r):
        x,y=p
        sign=-1 if p==l else 1
        poly(c,[(x,y+.09*h),(x+sign*.18*h,y-.21*h),(x-sign*.36*h,y)],10)
        dab(c,x,y,.079*h,.064*h,16)


def keep(c,x,y,width,tiers,flip=False):
    c.save()
    c.translate(x,y)
    c.scale(-width/180 if flip else width/180,width/180)
    c.rotate(uniform(-.012,.013))
    base=0.
    for tier in range(tiers):
        last=tier+1==tiers
        w=180*(1.-tier*.169)
        h=31.-tier*1.9
        face_depth=(.091-.016*tier)*w
        left=(-.5*w,base-face_depth*.74)
        knuckle=(.124*w,base)
        right=(.50*w,base-face_depth*1.27)
        face(c,knuckle,right,h,False,tier,last)
        face(c,left,knuckle,h,True,tier,last)
        p=(left[0]-22+2*tier,left[1]-h-7)
        q=(knuckle[0]+3,knuckle[1]-h-2)
        r=(right[0]+20-tier,right[1]-h-6)
        ridge=base-h-25+2*tier-(11 if last else 0)
        a=(-w*.295,ridge-8)
        b=(w*.267,ridge-3)
        roof(c,p,q,r,a,b,28 if not last else 33)
        if not last:
            base-=47-1.38*tier
        else:
            for sign,o in [(-1,a),(1,b)]:
                fx,fy=o
                bristle(c,[(fx-sign*2,fy,2),(fx+sign*2,fy-6,2.1),(fx-sign*.7,fy-13.4,.09)],13)
                line(c,[(fx,fy),(fx-sign*5,fy-7),(fx,fy-5)],17,1.75)
        if tier==0 and tiers>=3:
            for xx in (-.35,-.06):
                gable(c,w*xx,knuckle[1]-h+xx*15,w*.25,19,.06,True)
            gable(c,w*.33,right[1]-h+12,w*.27,22,-.14,False)
        elif tier==1 or tiers==1:
            gable(c,-w*.18,knuckle[1]-h-2,w*.56,28,.07,True)
        elif last:
            gable(c,w*.31,knuckle[1]-h-4,w*.36,26,-.09,False)
    c.restore()


def banner(c,x,y,h):
    dx=uniform(-1,1)
    line(c,[(x,y),(x+dx,y-h)],21,max(.64,h*.017))
    q=y-h*.966
    width=h*uniform(.32,.545)
    path=[(x+dx-i*width/17,q+2.*sin(i*.41)*h/58-i*h*.0024) for i in range(18)]
    poly(c,path+[drop(p,h*.174*uniform(.89,1.12)) for p in path[::-1]],RED)
    if h>30:
        col(c,RICE,.938)
        c.arc(path[6][0],path[6][1]+h*.075,h*.042,0,6.2832)
        c.set_line_width(h*.019)
        c.stroke()


def village(c,x,y,w,front=True):
    ht=w*uniform(.21,.46)
    a=(x-.49*w,y-w*.043)
    b=(x+uniform(-.31,.31)*w,y)
    d=(x+.49*w,y-w*.076)
    for i,(p,t) in enumerate([(a,b),(b,d)]):
        poly(c,[p,t,drop(t,-ht),drop(p,-ht)],uniform(181,235) if i==0 else uniform(56,149))
        line(c,[p,t],28,.033*w)
        for j in range(4):
            mid=mixpoint(p,t,j/4)
            line(c,[mid,drop(mid,-ht)],22,w*uniform(.014,.05))
    l=(x-.604*w,y-ht-w*.107)
    r=(x+.604*w,y-ht-w*.125)
    m=(b[0],y-ht)
    u=(x-w*.265,y-ht-w*.266)
    v=(x+w*.246,y-ht-w*.21)
    poly(c,[l,m,r,v,u],uniform(18,81))
    for p,t in [(l,m),(m,r),(v,u)]:
        line(c,[p,t],15,max(.41,w*.055))
        line(c,[drop(p,-w*.044),drop(t,-w*.044)],187,w*.025)
    line(c,[v,m],185,.02*w)


def cedar(c,x,y,h,v,lean=0):
    lean+=gauss(0,.04)
    point=(x+h*lean,y-h)
    poly(c,[(x-.016*h,y),point,(x+.014*h,y)],v)
    for side in (-1,1):
        wide=uniform(.087,.205)
        for j in range(1,randint(14,22)):
            u=j/24
            root=mixpoint(point,(x,y),u)
            dx=side*wide*(u+.11)**.8*uniform(.44,1.09)*h
            dy=(.01+uniform(-.14,.42)*abs(dx/h))*h
            poly(c,[(root[0],root[1]-.074*h),
                    (root[0]+.73*dx,root[1]+dy-.032*h),
                    (root[0]+dx,root[1]+dy+.02*h),
                    (root[0]+.32*dx,root[1]+dy+.017*h),
                    (root[0]-.012*h*side,root[1]+.03*h)],v,uniform(.64,.92))
            if h>23:
                for i in range(3):
                    xx,yy=mixpoint(root,(root[0]+dx,root[1]+dy),random())
                    dab(c,xx,yy,h*.046,h*uniform(.004,.018),v,.78,side*uniform(-.69,1.45))


def bush(c,x,y,r,v,amount=26):
    for j in range(amount):
        a=uniform(0,6.28)
        d=uniform(.04,1)*r
        xx=x+d*cos(a)
        yy=y+.74*d*sin(a)
        scale=uniform(.09,.42)
        tint=clamp((v+gauss(0,16))/255.)*240+8
        dab(c,xx,yy,r*scale,r*scale*uniform(.27,1.08),tint,
            uniform(.39,1.),uniform(-1.25,1.25))


def spur(c,coords,floor,value,size,pop=1.0):
    x1,x2=coords[0][0],coords[-1][0]
    xs=np.arange(x1,x2)
    h=PchipInterpolator(*zip(*coords))(xs)
    h+=noise((len(xs),1),size*1.84,6,.6).ravel()*size*.33
    poly(c,list(zip(xs,h))+[(x2,floor),(x1,floor)],value,.94)
    for k in range(int((x2-x1)*21/size)):
        j=randint(0,len(xs)-1)
        u=xs[j]
        t=uniform(-.03,1)
        v=h[j]+t*(floor-h[j])
        a=uniform(.3,1.98)*size
        tone=choice([14,value*.45,value*.8,value*1.2,value*2.1,191,228])
        tilt=sin(u*.034+v*.014)*.48
        poly(c,[(u,v),(u-a*.5,v+.34*a),(u+tilt*a-.45*a,v+a*.91),
                (u+tilt*a,v+a*1.25),(u+.17*a,v+.48*a)],tone,uniform(.13,.77))
        line(c,[(u,v),(u+.18*a,v+.45*a),(u+tilt*a,v+a)],26,uniform(.24,.8),.47)
    if pop:
        for i in range(int(len(xs)*pop*.72/size)):
            j=randint(0,len(xs)-1)
            r=uniform(.26,1.15)*size
            if random()<.17:
                cedar(c,xs[j],h[j]+size,uniform(1.3,3.36)*size,uniform(15,value*1.23))
            else:
                bush(c,xs[j],h[j]+size*.38,r,uniform(18,value))


def township(c,cx,cy,r,w,count,seed=0,low=0,high=1):
    # Broken rings of tiled roofs, with gaps for the radial streets.
    for i in range(count):
        p=i/count
        if p<low or p>high or abs((p+.03+seed)% .213-.105)<.011:
            continue
        u=2*p-1
        x=cx+u*r
        y=cy-r*(1.-math.sqrt(1.-.963*u*u))*.143
        width=w*uniform(.49,1.41)
        if random()<.78:
            village(c,x+gauss(0,3),y+gauss(0,4),width)
        else:
            cedar(c,x,y,width*uniform(.87,2.2),uniform(13,84))
        if random()<.54:
            bush(c,x+uniform(-w*.48,w*.48),y+3,uniform(.24,.81)*w,uniform(17,99))


def curtain(c,cx,cy,r,height,v):
    def arc(x):
        return cy-r*(1.-math.sqrt(max(0.,1-.963*((x-cx)/r)**2)))*.143
    whole=[(x,arc(x)) for x in np.arange(cx-r,cx+r,1)]
    poly(c,whole+[drop(p,height) for p in whole[::-1]],v)
    for i in range(int(r*10)):
        xx=uniform(cx-r,cx+r)
        yy=arc(xx)+uniform(0,height)
        line(c,[(xx,yy),(xx+uniform(.1,6),yy+gauss(0,.46))],choice([15,70,125,215]),uniform(.48,1.4),uniform(.12,.53))
    for dy,ink,wt in ((0,23,2.1),(.27,207,.85),(.4,53,1),(.91,41,1.65)):
        line(c,[drop(p,height*dy) for p in whole],ink,wt,.8)
    for p in whole[::6]:
        line(c,[drop(p,2),drop(p,height*.31)],31,1.28)


def bridge(c,x,y,end,rise,w=1):
    slope=-.112*w
    def pt(t,bias=0):
        return x+t*(end-x),y+4*rise*t*(t-1)+t*slope*(end-x)+bias*w
    points=[i/90 for i in range(91)]
    for k in range(12):
        t=(k+.15)/12
        u,v=pt(t)
        h=max(y+slope*t*(end-x)+6,v+6)
        line(c,[(u-2*w,h),(u+w,v),(u+w*4,h)],29,w*2.35)
        line(c,[(u-w,v+.27*(h-v)),(u-8*w,v+w*1)],42,w*1.1)
        line(c,[(u,h-1.6*w),(u+6*w,v+.11*(h-v))],34,w*.84)
        dab(c,u,h,w*8,w*.77,32,.47)
    for shift,val,weight in [(0,15,5.5),(2,142,.74),(-2.2,224,1),(-4,24,1.42),(-8,32,1.4),(-10,23,.94)]:
        line(c,[pt(i,shift) for i in points],val,weight*w)
    for t in points[::2]:
        line(c,[pt(t,1),pt(t,-10.4)],16,max(.4,.91*w))
    for t in points[::8]:
        line(c,[pt(t,2),pt(t,-13)],19,2.04*w)
        dab(c,*pt(t,-13),1.58*w,1.48*w,15)
    for i in range(10):
        t=choice([uniform(.21,.39),uniform(.65,.82)])
        u,v=pt(t,-4)
        dab(c,u,v-13*w,1.16*w,1.31*w,20)
        poly(c,[(u,v-13*w),(u-3*w,v-w*1),(u+w*1.8,v-w)],10)
        if i%3==2:
            dab(c,u,v-14*w,3.3*w,.8*w,18)


def atmosphere(plate,level,reach,opacity):
    a=np.array(plate)
    h,w=a.shape[:2]
    y=np.arange(h)[:,None]/S
    scatter=noise((w,h),86*S,7,.61,7.8)
    mask=clamp(.84+.24*scatter)*np.exp(-((y-level-8.*scatter)/reach)**2)*opacity
    a[...,3]=(1.-mask)*a[...,3]
    return Image.fromarray(a)


def reflect(city,waterline=646):
    # Distort the wet print only in the lower half of the folded sheet.
    cut=waterline*S
    dim=(W*S,H*S-cut)
    y,x=np.mgrid[0:dim[1],0:dim[0]].astype('f')/S
    grain=noise(dim,36*S,5,.65,16.)
    wave=noise(dim,55*S,6,.65,11.)
    swell=noise(dim,120*S,6,.63,6.)
    u=x+(.8+clamp(y/124))*(wave*4+grain*5+swell*4)
    v=waterline-1.47*y+(.64+clamp(y/146))*(grain*4.5+wave*8)
    alpha=clamp(.57-y/339-.15*swell)*clamp(.66+wave*.42+grain*.17)
    alpha*=clamp((281-y)/88)
    source=np.array(city.convert("RGBa"))
    reflection=np.zeros((*dim[::-1],4),dtype='uint8')
    for k in range(4):
        channel=map_coordinates(source[...,k],[v*S,u*S],order=1,mode='nearest')
        reflection[...,k]=np.clip(channel*alpha,0,255).astype('uint8')
    water=Image.frombytes("RGBa",dim,reflection.tobytes()).convert("RGBA")
    overall=Image.new("RGBA",city.size)
    overall.paste(water,(0,cut))
    overall.alpha_composite(city)
    return overall


def capital():
    start(729)
    c=brush((W,H),S)
    spur(c,[(633,615),(731,567),(816,521),(1051,483),(1355,525),(1555,550),(1600,558)],620,129,8,3)
    township(c,1090,580,409,15,104,.08)
    for x,y,r,v in [(734,564,35,68),(814,553,85,52),(878,515,70,56),(1288,520,84,45),(1389,534,116,50),(1442,520,82,67)]:
        for j in range(12):
            cedar(c,x+gauss(0,22),y,uniform(.36,1.13)*r,uniform(v*.55,v*1.38))
    keep(c,809,520,53,2)
    keep(c,1358,504,68,3,True)
    scene=atmosphere(image(c),565,103,.6)
    scene.putalpha(scene.getchannel("A").point(lambda p:p*.77))

    c=brush((W,H),S)
    spur(c,[(767,583),(825,540),(923,495),(1050,423),(1191,445),(1262,494),(1334,532),(1410,589)],602,82,12,3)
    for i in range(142):
        x=uniform(864,1276)
        y=468+44*((x-1060)/217)**2
        cedar(c,x,y+uniform(-9,26),uniform(16,87),uniform(22,93))
    for x,h in [(863,101),(893,154),(1173,115),(1203,132),(1278,94),(1303,82)]:
        cedar(c,x,478+uniform(0,20),h,uniform(13,45))
    fortwall(c,(980,418),(1116,437),537,126,8.2)
    fortwall(c,(1116,437),(1180,414),532,61,8.2)
    banner(c,975,416,89)
    banner(c,1194,461,102)
    keep(c,1086,441,194,4)
    for j in range(38):
        x=uniform(923,1254)
        y=498+32*min(1.,abs(1087-x)/160)
        if j%3:
            bush(c,x,y-14,uniform(10,32),uniform(20,78))
        else:
            cedar(c,x,y,uniform(67,100),uniform(22,79))
    fortwall(c,(869,481),(980,487),542,96,5.2)
    keep(c,928,489,116,2)
    banner(c,859,499,57)
    fortwall(c,(1176,474),(1287,465),533,73,6.7)
    keep(c,1233,482,109,3,True)
    for k in range(100):
        x=uniform(870,1323)
        y=534+((x-1082)/213)**2*14
        if k%6==1:
            cedar(c,x,y,uniform(39,112),uniform(23,69))
        else:
            bush(c,x,y-16,uniform(6,24),uniform(19,109))
    township(c,1091,533,164,23,17,.09)
    curtain(c,1099,528,187,23,148)
    township(c,1101,561,253,24,31,.07)
    township(c,1117,573,267,19,34)
    for x,y,r in [(866,540,44),(1055,560,64),(1167,553,68),(1339,537,56)]:
        keep(c,x,y,r,1)
    upper=atmosphere(image(c),523,34,.58)
    scene.alpha_composite(upper)

    c=brush((W,H),S)
    spur(c,[(774,617),(821,574),(914,568),(975,582),(1130,568),(1320,562),(1441,604)],634,89,8,2.2)
    for k in range(63):
        x=choice([uniform(765,887),uniform(1276,1411)])
        y=583+uniform(-8,35)
        if k%4==3:
            cedar(c,x,y,uniform(42,112),uniform(9,65))
        else:
            bush(c,x,y-randint(0,29),uniform(6,20),uniform(28,89))
    curtain(c,1101,576,257,19,112)
    township(c,1099,607,304,20,47,.079)
    township(c,1104,620,315,24,42,.05,.08,.92)
    curtain(c,1104,619,313,14,64)
    for x,y,h in [(848,604,42),(921,615,37),(1124,617,51),(1311,605,42)]:
        keep(c,x,y,h,1)
    for x,y,h in [(897,549,44),(1314,554,52),(1029,601,58)]:
        banner(c,x,y,h)
    for i in range(240):
        x=uniform(774,1450)
        y=640-.000321*(x-1110)**2+gauss(0,3)
        r=uniform(3,17)
        if i%5==1:
            cedar(c,x,y,uniform(12,57),uniform(16,78))
        else:
            bush(c,x,y-1.2*r,r,uniform(17,108))
    # The quay and its two-storey gate.
    fortwall(c,(955,607),(1055,612),641,94,4.2)
    poly(c,[(983,604),(1021,608),(1021,638),(983,642)],18)
    for x in (986,994,1011,1018):
        line(c,[(x,611),(x,639)],209,2.)
    keep(c,1002,611,79,1)
    for _ in range(790):
        x=uniform(750,1572)
        y=642-.00016*(x-1092)**2+gauss(0,2.7)
        dab(c,x,y,uniform(1.8,23),uniform(.2,1.7),choice([20,32,58,178,229]),uniform(.18,.87))
    bridge(c,749,661,1003,26,1.05)
    bridge(c,1267,624,1485,12,.69)
    for x,y in [(915,656),(1264,646),(1090,656),(807,663),(1053,649),(743,667)]:
        for i in range(7):
            dab(c,x+gauss(0,11),y+gauss(0,2),uniform(1,30),uniform(.1,.62),choice([34,94,191]),.66)
    scene.alpha_composite(atmosphere(image(c),600,12,.22))
    scene=atmosphere(scene,572,29,.41)
    scene=give_grain(scene,1.19,1.42)
    sea=reflect(scene)
    sea.alpha_composite(quay())
    save_plate("capital",sea)


def shore(c,x,y,w,height,ink):
    for i in range(int(w*1.5)):
        t=uniform(-1,1)
        px=x+t*w*.5
        a=uniform(.019,.12)*w
        v=ink*uniform(.8,1.92)
        line(c,[(px-a,y+uniform(.24,3)),(px+a*.7,y+uniform(.12,3))],v,uniform(.1,.8),uniform(.08,.7))
        hy=y-(1.-t*t)*height*uniform(.04,1.)
        poly(c,[(px-a*.5,y),(px-a*.24,hy),(px+a*.29,hy+.06*height),(px+a*.4,y)],v,.7)
    for i in range(int(w*.21)):
        t=uniform(-.86,.86)
        bush(c,x+t*w*.5,y-height*.52,height*(1.-t*t)*uniform(.41,.75),uniform(.9,2.5)*ink)


def junk(c,x,y,scale,crimson=True):
    c.save()
    c.translate(x,y)
    c.scale(scale,scale)
    pigment=(173,38,20) if crimson else (65,70,66)
    for _ in range(90):
        px,py=uniform(-64,64),random()**2*17
        width=uniform(1,17)
        dab(c,px-py*.4,py,width,uniform(.1,.94),choice([21,pigment,65]),uniform(.08,.7)*(1.-py*.051))
    for _ in range(68):
        px,py=gauss(-4,12),uniform(0,62)
        dab(c,px,py,uniform(1,14),uniform(.15,.72),pigment,uniform(.09,.44)*(1.-py*.015))
    poly(c,[(-78,-21),(-58,-14),(22,-10),(56,-14),(79,-24),(67,-9),(43,-1),(-48,0),(-66,-6)],15)
    poly(c,[(-52,-11),(-45,-23),(-23,-25),(-10,-19),(2,-12)],41)
    line(c,[(-75,-18),(-38,-10),(21,-8),(61,-11),(77,-18)],213,1)
    for j in range(7):
        line(c,[(-52+j*4,-20),(-53+j*4,-13)],186,.8)
    poly(c,[(-58,-22),(-45,-26),(-19,-27),(-10,-22)],15)
    for k in range(2):
        xx=22+k*11
        dab(c,xx,-28,1.5,1.76,13)
        dab(c,xx,-29,3.5,.59,19)
        poly(c,[(xx,-28),(xx+3,-24),(xx+4,-14),(xx-4,-13),(xx-1,-24)],20)
    line(c,[(-7,-13),(3,-127)],17,2.46)
    line(c,[(-68,-14),(3,-118),(67,-17)],20,1.03)
    line(c,[(-40,-15),(2,-108),(13,-16)],65,.75)
    policy=[(-36,-98),(2,-115),(14,-102),(26,-81),(29,-58),(28,-46),
            (21,-35),(7,-30),(-38,-34),(-30,-50),(-29,-72)]
    poly(c,policy,pigment)
    for _ in range(400):
        p=uniform(-27,9)
        d=uniform(-98,-39)
        line(c,[(p,d),(p+1,d+uniform(.35,5.5))],choice([136,237,41,24]),uniform(.3,1.43),uniform(.035,.22))
    for side in [[(-36,-98),(2,-115)], [(-33,-88),(14,-102)],[(-31,-77),(21,-91)],
                 [(-29,-66),(26,-81)],[(-30,-55),(29,-65)],[(-34,-45),(29,-49)],[(-38,-34),(16,-33)]]:
        p,q=side
        line(c,sweep(p,q,2.),19,1.31,.84)
        line(c,sweep(drop(p,-1.21),drop(q,-1.21),2.),231,.72,.54)
    line(c,policy[:8],21,1.05)
    line(c,[(2,-115),(-8,-31)],23,1.32,.96)
    line(c,[(8,-111),(12,-31)],47,.65,.83)
    poly(c,[(3,-127),(-16,-130),(-28,-127),(-39,-129),(-28,-124),(-16,-125),(3,-119)],pigment)
    c.restore()


def quay():
    start(986)
    c=brush((W,H),S)
    shore(c,755,665,108,6,27)
    shore(c,1468,610,160,11,24)
    for j in range(14):
        x=uniform(708,759)
        h=uniform(1.,18)
        line(c,[(x,664),(x+1,654-h)],25,uniform(.4,1.46))
    line(c,[(727,656),(770,655)],24,1.7)
    for x,y,r in [(743,658,19),(756,660,27),(717,661,21)]:
        cedar(c,x,y,r,31)
    junk(c,1237,686,.28,False)
    return give_grain(image(c),.67,.92)


def boat():
    start(821)
    c=brush((228,238),S)
    junk(c,114,152,.98)
    give_grain(image(c),.67,.92).save(OUT/"boat.webp",quality=94,alpha_quality=97)


def stroke():
    start(187)
    c=brush((W,H),S)
    coords=np.array([[-40,777,11],[43,803,20],[165,823,14],[245,822,12],[386,800,7],
                     [489,772,3.86],[599,751,1.5],[649,749,.24]])
    spline=CubicSpline(coords[:,0],coords[:,1:])
    x=np.arange(-40,642)
    y,r=spline(x).T
    for k in range(266):
        b=uniform(-1.16,1.13)
        edges=max(0.,abs(b)-.42)
        path=y+b*r+uniform(.225,1.)*(1.+edges*7)*noise((len(x),1),99,7,.46).ravel()
        f=uniform(.7,1.2)
        first=int(max(0,gauss(-8,86*edges)))
        length=int(len(x)-uniform(0.,490*edges**2))
        width=uniform(.09,1.25)*f
        ink=(uniform(128,222),uniform(25,63),uniform(11,34))
        line(c,list(zip(x[first:length:3],path[first:length:3])),ink,width,uniform(.25,.93)*(.97-.87*edges))
    for mul,ofs,thick in [(-1.4,-4,.39),(.32,5,1.27),(1.5,4,.88),(-.81,3,.63)]:
        z=y+mul*r+np.sin(x/108)*ofs+.22*noise((len(x),1),28,5).ravel()
        line(c,list(zip(x[60:-30:3],z[60:-30:3])),(154,40,23),thick,.69)
    for k in range(715):
        t=int(random()**1.83*636)
        tilt=(spline(t+.54)[0]-spline(t-.54)[0])
        l=random()**4*8+.11
        y0,r0=spline(t)
        j=choice([-1,1])
        yy=y0+j*r0*uniform(.57,1.29)+gauss(0,11)
        dab(c,t,yy,l,uniform(.085,1.15),choice([RED,(112,21,18),(201,48,33)]),uniform(.14,.76),tilt+gauss(0,.074))
    strip=image(c).crop((0,703*S,650*S,890*S))
    give_grain(strip,.58,1.28).save(OUT/"stroke.webp",quality=93,alpha_quality=93)


def title_wash():
    """Slide the dry edge across the type. Both ends must cover a whole card."""
    start(713)
    w, h = 1152, 480
    y, x = np.mgrid[:h, :w] / np.array([h, w])[:, None, None]
    fibre = noise((w, h), 87, 5, .61, 27)
    pool = noise((w, h), 65, 6, .55, 1.6)
    edge = .50 - .114*(y-.5) + .014*np.sin(y*12) + .018*pool + .012*fibre
    wet = clamp(.5 + (np.clip(edge, .408, .592) - x) / .14)
    alpha = wet*wet*(3-2*wet)
    mask = Image.new("RGBA", (w, h), "white")
    mask.putalpha(pixels(255*alpha))
    mask.save(OUT.parent / "scene" / "ink-wash.webp", alpha_quality=74, method=6)


def pinepad(c,x,y,r,h,tilt,shade):
    clusters=[]
    for i in range(46):
        a=uniform(-2.99,.15)
        d=uniform(.26,1.04)
        s,t=cos(a)*r*d,sin(a)*h*d
        rad=uniform(.052,.26)*r
        clusters.append((x+s,y+t+s*tilt,rad))
    for xx,yy,rad in clusters:
        line(c,[(x,y+h*.275),((xx+x)*.5,yy*.21+y*.79+.14*h),(xx,yy)],shade,max(.4,rad*.096),uniform(.49,.82))
    for xx,yy,rad in clusters:
        color=shade+uniform(-4,22)
        a=uniform(.48,.94)
        for j in range(25):
            theta=uniform(-3.14,3.14)
            dx=uniform(.05,1.25)*rad*cos(theta)
            dy=uniform(.066,.67)*rad*sin(theta)
            px=xx+dx
            py=yy+dy+tilt*dx
            dab(c,px,py,rad*uniform(.08,.32),rad*uniform(.079,.21),color,a,theta)
        for j in range(78):
            theta=uniform(-3.6,.67)+tilt
            growth=rad*uniform(.67,1.52)
            dx,dy=cos(theta)*growth,sin(theta)*growth*.77
            line(c,[(xx+dx*.38,yy+dy*.28),(xx+dx,yy+dy)],shade,uniform(.17,1.02),uniform(.27,1))


def pine():
    start(142)
    c=brush((W,H),S)
    spur(c,[(1013,1025),(1151,943),(1220,928),(1262,870),(1360,839),(1412,834),
        (1468,769),(1536,722),(1601,696)],1032,42,28,.51)
    for x,y,h in [(1335,878,105),(1277,896,81),(1440,804,110),(1492,783,131),(1598,769,223)]:
        for _ in range(8):
            cedar(c,x+gauss(0,23),y,uniform(.21,1.13)*h,uniform(14,57))
    # Windswept black pine in the foreground.
    arms=[
        [(1664,896,67),(1571,795,33),(1573,728,30),(1517,671,23),(1475,613,16),(1452,543,12),
         (1392,502,9),(1387,447,6),(1340,413,4),(1316,393,2),(1277,391,.6)],
        [(1571,734,24),(1531,721,21),(1453,731,16),(1409,710,7),(1351,712,5),
         (1323,688,3),(1287,684,.6)],
        [(1456,732,12),(1420,743,5),(1361,744,2),(1311,766,.3)],
        [(1493,642,12),(1468,594,11),(1502,537,9),(1494,493,7),(1513,447,6),
         (1486,403,4),(1491,360,2),(1453,343,.5)],
        [(1536,692,15),(1542,651,14),(1593,592,8),(1627,561,7),(1642,484,4)],
        [(1605,614,6),(1572,562,5),(1596,487,3),(1568,448,.2)],
        [(1461,572,8),(1431,573,6),(1381,537,5),(1321,553,2),(1284,548,.2)],
        [(1402,517,4),(1367,509,4),(1303,500,2),(1263,504,.1)],
        [(1391,458,5),(1352,475,3.2),(1315,449,1.8),(1295,454,.1)],
        [(1417,520,5),(1444,459,4),(1422,407,2),(1441,362,.2)],
        [(1394,495,4),(1379,458,3),(1404,421,2),(1371,365,1),(1379,334,.1)],
        [(1509,563,6),(1544,548,4),(1559,496,3),(1536,433,.3)],
        [(1494,404,4),(1467,365,2.5),(1405,343,1),(1379,303,.1)],
    ]
    c.save()
    c.translate(186,226)
    c.scale(.938,.842)
    for limb in arms:
        bristle(c,limb,uniform(15,30),1,.172)
        if limb[0][2]>6:
            for k in range(24):
                offset=uniform(-.94,.04)
                points=[(x+offset*w+gauss(0,2),y+uniform(-3,3),uniform(.1,1.3)) for x,y,w in limb]
                bristle(c,points,uniform(43,225),uniform(.14,.51))
    for xx,yy,rx,ry,tilt in [(1305,386,60,23,-.05),(1348,404,34,27,-.3),(1380,360,49,27,.34),
                  (1293,463,59,25,.12),(1361,467,49,16,.25),(1310,502,90,22,-.168),
                  (1309,559,34,15,.2),(1450,364,83,40,.29),(1404,329,46,23,.21),(1384,312,27,16,.21),
                  (1440,421,47,20,.08),(1541,439,63,21,.06),(1580,479,70,31,.18),
                  (1281,687,55,26,-.21),(1388,709,51,31,.052),(1319,754,70,28,-.28),
                  (1618,545,95,34,.28),(1528,506,41,14,.21),(1485,536,40,17,-.23)]:
        pinepad(c,xx,yy,rx,ry,tilt,uniform(10,32))
    c.restore()
    for j in range(290):
        x=uniform(1080,1650)
        y=1010-(x-1120)*.57+gauss(0,36)
        if y<980:
            bush(c,x,y,uniform(4,33),uniform(4,71))
    for _ in range(550):
        x=uniform(1100,1650)
        y=uniform(1029-(x-1100)*.42,1090)
        r=uniform(8,59)
        dab(c,x,y,r*2.,r*.54,uniform(8,33),.68,-.5)
    for k in range(290):
        x=uniform(1125,1600)
        y=1012-(x-1120)*.55+gauss(0,29)
        h=uniform(8,74)
        length=h*uniform(.24,1.53)
        bristle(c,[(x,y,uniform(.6,2.2)),(x-.27*length,y-h*.53,uniform(.45,1.65)),(x-length,y-h,.01)],uniform(12,66),.85)
    fg=give_grain(image(c),1.86,1.92)
    save_plate("pine",fg)


if __name__=="__main__":
    paper()
    distant()
    capital()
    pine()
    boat()
    stroke()
    title_wash()
