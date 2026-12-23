# Rounded edges of the earth break into strata in the steeper cuts.
granite = rock("Column joints","#0d201d","#39493e","#696958","#547427",.64,"#274b23",wet=.56,scale=1.66)
def scarp(points, sign_, h, step, seed):
    pts = along([(*p,0) for p in points],.66)
    u = np.linspace(0,1,len(pts))
    heights = np.minimum(land.at(pts[:,0],pts[:,1])-.78,h)
    def backing(t,v):
        taper = 1.-ss(0,.096,t)*ss(1,.896,t)
        return step*(1. - .95*v - 1.48*ss(.72,1,v)-2.4*taper)
    n = int(len(pts)*(1.77 if quick else 3.32))
    _,P,N = cliff("Split basalt",pts[:,:2],-2.6,lambda t: np.maximum(1.,np.interp(t,u,heights)),granite,
                  n,41 if quick else 78,seed,sign_,(1.91,11.2),(.61,3.2),(.32,5.7),.34,backing)
    r = np.random.default_rng(seed)
    ok = (N[...,2]>.4)&(P[...,2]>.43)&(land.at(*P[...,:2].transpose(2,0,1))<P[...,2]+.4)
    ledges = P[ok]
    r.shuffle(ledges)
    grow("Jade shelves",ledges[:len(pts)*2]-.14*UP,bushes,["#489334","#aaca3b","#62863a"],
         "#193923",(.35,1.24),seed=seed)
scarp([(-55,116),(-41,116.6),(-32.2,119.6),(-31.5,125),(-31.6,135),(-36,145)],1,10.1,3.1,65)
scarp([(32,26),(24,40),(29,59),(22,69),(26,83),(26,102),(32,119),(37,131)],-1,23.,4.7,194)

# The walls of the canyon beyond the gate have a part of their own, more_canyon.py.

# Keep tall growth out of the travelling lens, including the approach below the ledge.
def clear(P, w, h):
    mask = np.full(len(P),True)
    for a,b in zip(route_,route_[1:]):
        v = b-a
        t = np.clip(((P[:,0]-a[0])*v[0]+(P[:,1]-a[1])*v[1])/(v[:2]@v[:2]+1e-7),0,1)
        q = (P[:,0]-a[0]-v[0]*t)**2 + (P[:,1]-a[1]-v[1]*t)**2
        mask &= (q>w*w) | (P[:,2]+h < a[2]+v[2]*t)
    return mask
def offroad(x,y): return (land.sample(paths,x,y)<.12)&(land.sample(goldway,x,y)<.05)
slope = np.hypot(*np.gradient(land.Z,land.step))
def grade(x,y): return land.sample(slope,x,y)
def gardenwall(x,y):
    a,b = boardxy(x,y)
    return ((np.maximum(np.abs(a),np.abs(b))>18.9)&(bed(x,y)>.5)&(field(x,y)>.75)&
            (plot(x,y,-45,130,12.7,9.18)>0)&(plot(x,y,-53,174,22,18.4)>0))
def bamboo_hills():
    r = np.random.default_rng(17)
    # Clones change height and hue in broad sloping bands, not culm by culm.
    def forest(x,y):
        core = (x<-62-.19*(y-94)) | (x>22+.135*(y-87)) | (y>256) | (y<34)
        core |= ((x>12)&(y>34)&(y<102)) | ((x<-47)&(y<87)) | ((x<-62)&(y<147))
        core &= (np.abs(x)>14)|(y>38)|(y<-9)
        return core & (grade(x,y)<1.31)&(land.at(x,y)>1.3)&offroad(x,y)&(land.sample(uncut,x,y)-land.at(x,y)<.6)&(land.sample(uncut,x-1.6,y-1.6)-land.at(x-1.6,y-1.6)<3)&(land.sample(uncut,x+1.6,y-1.6)-land.at(x+1.6,y-1.6)<3)
    x,y = scatter(8200 if quick else 19700,(-146,144,-19,316),forest,83)
    P = xy(x,y,-.81)
    ok = clear(P,7,25)
    P = P[ok]
    x,y = P[:,:2].T
    w = fbm2(x/36,y/29,3,50)
    K = np.clip(1.18+w*.72+.27*perlin2(x*.21,y*.13,99),.74,1.95)
    base = np.array(C_("#074131"))
    tone = ss(-.5,.59,fbm2(x/19,y/26,3,33))
    tips = base+(C_("#9bc441")-base)*tone[:,None]
    n = len(x)
    rot = xyz(r.normal(0,.055,n),r.normal(0,.06,n),r.uniform(-pi,pi,n))
    plant("Green comb",P,clumps,rot,K,.096,.017,tip=tips,root=tips*.25,light=np.ones(n))
    # Brush on the more distant folds. The silhouettes stay small here.
    x,y = scatter(3150 if quick else 8600,(-423,408,204,534),
                  lambda x,y: (hillside.at(x,y)>26)&((np.abs(x)>133)|(y>330)),132)
    grow("Ridge brush",hillside.points(x,y,-2.1),clumps,["#226644","#43863b","#218048"],
         "#12352e",(1.36,2.),seed=180)
    # A broken canopy at the mouth of the flight.
    x,y = scatter(620 if quick else 1510,(-136,-69,127,190),
                  lambda x,y:(grade(x,y)<1.4)&(land.at(x,y)>12),93)
    P = xy(x,y,-.45)
    grow("Entry", P[clear(P,5.1,34)],stems,["#93be3a","#63a62f","#aadd57"],
         "#0b4225",(.95,1.95),lean=.08,shiver=.014,seed=113)
    # Two dark wings of the proscenium, open at the centre of the ridge.
    for s in (-1,1):
        x,y = scatter(520,(2.9,16,-6,20),lambda x,y: (x>(y*1.02+3.1 if s>0 else y*.703+.48))&(grade(x*s,y)<1.28),194+s)
        P = xy(x*s,y,-.53)
        P = P[clear(P,3.8,28)]
        grow("Spar grove",P,stems,["#266735","#699234","#20763b"],
             "#072515",(.82,1.43),lean=.056,shiver=.009,seed=53+s)
    # This smaller stand is on the ledge itself, leaving the stair visible.
    P = np.array([xy(x,y,-.24) for x,y in [(-3.16,3.35),(-4.59,4.66),(-4.92,5.51),(-4.58,5.98),
                  (-3.82,4.39),(-5.9,7.32),(8.4,6.6),(9.3,8.2)]])
    grow("Shafts above",P,stems,["#2a7c32","#88b833"],"#103820",(.89,1.16),lean=.054,shiver=.012,seed=10)
bamboo_hills()

# The low, pruned trees give way to pines and a few gold crowns on the rims.
def copses():
    r = np.random.default_rng(110)
    q = [(-61,119),(-56,114),(-60,129),(-31,136),(-48,150),(-75,149),(-57,91),(-54,76),
         (-46,54),(-28,49),(-6,39),(13,53),(18,66),(19,81),(13,99),(18,119),(27,156),
         (-37,193),(-44,202),(11,173),(19,161),(5,215),(-71,115),(-17,216)]
    x,y = np.array(q).T
    P = xy(x,y,-.48)
    P = P[(P[:,2]>-.05)&clear(P,5,12)]
    grow("Pruned pines",P,pines,["#2d7435","#406c20"],"#0d241e",(.45,.83),lean=.028,shiver=.007,seed=99)
    # Broken clumps of broadleaf mark turns in the path.
    x,y = scatter(750,(-105,81,19,235),
            lambda x,y: ((x>12)|(x<-55)|(y>196))&(land.at(x,y)>1)&offroad(x,y)&
            gardenwall(x,y)&(grade(x,y)<1.6),323)
    P = xy(x,y,-.46)
    P = P[clear(P,9.5,22)]; P = P[np.max(np.abs(boardxy(P[:,0],P[:,1])),0)>20.]
    grow("Light catchers",P,groves,["#27833a","#3a9135","#75a832","#1a7640"],
         "#15372d",(.57,1.24),lean=.052,shiver=.012,seed=221)
    x,y = np.array([(-57,141),(-59,99),(-31.4,123),(6,174),(13,72),(-31,34),
                    (-46,198),(25,113),(-71,154)]).T
    maples_ = treecol('mapletree','forest' if quick else 'hero',2,5)
    stand("Flecks of red and gold",xy(x,y,-.29),maples_,r.uniform(0,2*pi,len(x)),r.uniform(.62,.92,len(x)),seed=630)
    stand("Maple by the great fall",xy(np.array([-12.6]),np.array([223.]),-.25),maples_,1.2,.47,seed=8)
    # Cushion growth in damp fissures, thicker below the fall line.
    x,y = scatter(3400 if quick else 7900,(-89,58,22,238),
        lambda x,y: (land.at(x,y)>-.08)&(grade(x,y)>.24)&gardenwall(x,y)&offroad(x,y),109)
    P = xy(x,y,-.22)
    P = P[clear(P,2.85,3.8)]; P = P[np.max(np.abs(boardxy(P[:,0],P[:,1])),0)>19.]        # none of it up through the squares of the chess court
    grow("Scrub",P,bushes,["#648d2b","#89ab27","#307930"],"#133c2a",(.65,1.86),lean=.068,seed=410)
copses()

# A sea of irises round the eight planks: violet in streams, white and blue where the water runs.
def away_from(P, x, y):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(P, P[1:]):
        v = b-a
        t = np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v),0,1)
        d = np.minimum(d, np.hypot(x-a[0]-t*v[0], y-a[1]-t*v[1]))
    return d
def iris_sea():
    x,y = np.meshgrid(np.arange(-62,-24,.42), np.arange(85,118,.42))
    mesh("Iris water", xyz(x,y,5.27+0*x).reshape(-1,3), grid(*x.shape)[(bed(x,y)<.35)[:-1,:-1].ravel()], water("Iris water","#0c4a4c",.2,.35,(.1,.04),kind="canal"))
    x,y = scatter(2600 if quick else 6400,(-62,-24,85,118), lambda x,y: (bed(x,y)<-.2)&(away_from(yatsu,x,y)>1.3), 14)
    u = fbm2(x/6.5,y/4.2,3,5)
    P = xyz(x,y,np.maximum(land.at(x,y),5.12)-.05)
    col = plants('iris',3,4)
    for n,(tips,ok) in enumerate(((["#7646e8","#5a2fd0","#9b6bff"],u<.13),(["#fbf6ff","#e9e0ff"],(u>=.13)&(u<.23)),(["#3a55e6","#4d7cf2"],u>=.23))):
        if ok.any(): grow("Iris %d"%n,P[ok],col,tips,"#2c5c2e",(1.15,1.75),lean=.1,shiver=.02,seed=40+n)
iris_sea()

# Silver grass on the near meadow. The wind has parted it in streets that all run one way.
def silver_field():
    x,y = scatter(3600 if quick else 10500,(-27,20,41,68), lambda x,y: (field(x,y)<-.2)&(land.sample(paths,x,y)<.12), 15)
    a,b = x*WIND[0]+y*WIND[1], y*WIND[0]-x*WIND[1]
    lane = np.abs(np.sin(b*.62+1.1*fbm2(a/13,b/7,3,9)*2.4))
    ok = lane>.24
    P = xy(x[ok],y[ok],-.06)
    grow("Silver grass",P,plants('pampas',3,6),["#fff6e2","#f9e6c8","#ffeeda"],"#7f7a3a",(.8,1.35),lean=.3,shiver=.05,seed=7)
    x,y = x[~ok],y[~ok]
    grow("Flowers in the streets",xy(x,y,-.04),plants('clover',3,2),["#ffd23c","#ff8a3c","#fff2c0"],"#47702c",(1.6,2.6),seed=9)
silver_field()

# The ledge we stand on: deep moss, ferns, fallen bamboo leaves and stones, never a bare slope.
def ledge_floor():
    ok = lambda x,y: ledge(x,y)>-1.6
    for s,box in ((-1,(-9.5,-1.1,1.2,9.5)),(1,(1.2,9.5,1.2,9.5))):
        carpet("Ledge %d"%s, land, 'moss', seed=21+s, box=box, density=1.35, ok=ok, step=.055, tip="#8fb648", root="#21421f")
    r = np.random.default_rng(33)
    for kind,n,size,tip in (('fern',46,(.55,1.),"#6fae3c"),('hosta',18,(.5,.8),"#7fae62"),('iris',14,(.5,.75),"#7f6cf0")):
        x,y = scatter(n*3,(-8.5,8.5,1.4,9.),lambda x,y: ok(x,y)&(np.abs(x)>1.5)&(np.hypot(x-3.3,y-5.0)>1.05),50+n)
        x,y = x[:n],y[:n]
        grow("Ledge "+kind,xy(x,y,-.03),plants(kind,3,5),tip,"#1d3a1c",size,seed=n)
    k = Works(61)
    for i in range(34):
        x,y = r.uniform(-7.5,7.5),r.uniform(1.6,7.8)
        if abs(x)<1.6 or not ok(x,y) or np.hypot(x-3.3,y-5.0)<.8: continue
        s = r.uniform(.12,.55)**1.15
        th_stone(k,xy(x,y,s*.12),(s*1.35,s,s*.72),"#6f7a68",r.uniform(0,6),.5,8,.1,i)
    k.done("Ledge stones")
ledge_floor()

# Where the wishes are written: a low desk with ink still wet, blank strips under a pebble, red cord, tea.
def desk():
    at = np.array(xy(3.3,5.0,.0),float); yaw = -.42
    k = Twn(64); r = k.r
    with k.here(at,yaw):
        # a small deck of split cedar on posts, so nothing stands on the slope
        n = 11
        for i in range(n): k.box((r.uniform(-.03,.03),-.98+i*.19,-.03),(2.5+r.uniform(-.06,.06),.182,.045),np.array(C_("#8a6f52"))*r.uniform(.7,1.15),r.normal(0,.004),kind="planks")
        for x in (-1.05,0,1.05): th_beam(k,(x,-1.02,-.11),(x,.98,-.11),.09,.12,"#5a4230",.008)
        for x in (-1.12,1.12):
            for y in (-.9,.86): th_pole(k,(x,y,-3.2),(x,y,.62 if y>0 else .02),.062,"#5a4230",.055,"bark",.004); th_lash(k,(x,y,-.1),(0,0,1),(1,0,0),.075,ROPE,.009,4)
        th_cane(k,(-1.3,.86,.56),(1.3,.86,.56),.03,"#8f9a48",.026); th_cane(k,(-1.12,.86,.3),(1.12,.86,.3),.02,"#8f9a48",.018)
        k.box((0,.02,.012),(1.5,1.25,.02),"#b9b36a",kind="straw"); [k.box((s*.74,.02,.024),(.05,1.25,.012),"#27402c",kind="cloth") for s in (-1,1)]
        th_box(k,(0,.1,.335),(1.08,.46,.035),"#7a4a28",bev=.008)
        th_box(k,(0,.1,.3545),(1.0,.4,.004),"#27304f",kind="cloth",bev=.001)
        for s in (-1,1):
            th_cut(k,[(-.2,0),(.2,0),(.16,.3),(.05,.3),(0,.24),(-.05,.3),(-.16,.3)],.03,"#6a3f22",at=(s*.46,.1,.02),yaw=math.pi/2)
        th_box(k,(0,.1,.12),(.9,.03,.05),"#6a3f22",bev=.004)
        k.set("inkset",(-.33,.12,.357),.1,1.)
        for i,c in enumerate(("#f7edd2","#f3cfd0","#cfe3c9","#cfdcf0","#f3e2a4")):
            th_box(k,(.1+.012*i,.09+.006*i,.36+.0035*i),(.085,.36,.003),c,r.normal(0,.05),kind="paper",bev=.0008)
        th_stone(k,(.12,.2,.39),(.075,.055,.036),"#5a6166",.4,.9,6,.05,4)
        for i,c in enumerate(("#f7edd2","#f3cfd0")): th_box(k,(.33+.1*i,.07,.3605),(.085,.36,.003),c,-.12+.2*i,kind="paper",bev=.0008)
        th_twist(k,np.array([(.3,.27,.36),(.36,.24,.365),(.43,.27,.36),(.47,.23,.365),(.4,.2,.36),(.34,.215,.366)]),.004,"#c9281c")
        th_lathe(k,[(0,0),(.024,0),(.036,.02),(.04,.062),(.037,.063),(.033,.022),(0,.012)],(.46,.2,.357),"#3f6a5c",22,"glaze"); th_lathe(k,[(0,0),(.034,0)],(.46,.2,.398),"#7f9a3a",18,"gloss")
        k.set("bt_kettle",(.62,-.38,.02),.6,1.); k.set("scrolls",(-.62,.42,.02),.4,.9)
        th_lathe(k,[(0,0),(.13,0),(.17,.05),(.18,.15),(.165,.155),(.155,.06),(0,.03)],(-.6,-.35,.02),"#a87f45",26,"straw")
        for i in range(9): th_rod(k,[(-.6+r.uniform(-.09,.09),-.35+r.uniform(-.09,.09),.1+.012*i),(-.6+r.uniform(-.1,.1),-.35+r.uniform(-.1,.1),.13+.012*i)],.012,("#c9281c","#e0b24a","#3f7a52")[i%3],6,"rope")
        k.set("andon",(-.78,.22,.02),.2,.9); k.lamp((-.78,.1,.5),16.,"#ffb760",.1)
    k.done("Writing desk on the ledge")
    spot("Sun through the culms", at+(2.4,2.6,4.6), at+(0,0,.3), 62, "#ffe2a0", .5, 26).visible_glossy = False
desk()

# Wherever the camera comes close, the ground is grass and flowers, not paint.
def along_the_way():
    R = np.asarray(route_)[:,:2]
    def near(x,y):
        d = np.full(np.shape(x),1e9)
        for a,b in zip(R,R[1:]):
            v = b-a
            t = np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/(v@v+1e-6),0,1)
            d = np.minimum(d,np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]))
        return d
    ok = lambda x,y: (near(x,y)<24)&offroad(x,y)&gardenwall(x,y)&(land.at(x,y)>.35)&(grade(x,y)<1.)&(y>30)
    x,y = scatter(9000 if quick else 30000,(-80,40,30,235),ok,301)
    P = xy(x,y,-.05)
    grow("Turf by the way",P,tufts,["#6f9f38","#8db544","#4f8432"],"#22421f",(.7,1.6),lean=.09,shiver=.03,seed=302)
    q = fbm2(x/6,y/6,3,77)>.16
    grow("Flowers by the way",P[q][::3],plants('clover',3,2),["#fff4d2","#ffd45c","#ff9ab0"],"#3f6b2a",(1.2,2.3),seed=303)
along_the_way()

# The lawn between the library and its path, stones along that path, and long grass down every bank by the water.
def close_ground():
    under = lambda x,y: np.maximum(np.abs(x+45)-9.4, np.abs(y-130)-6.5)
    x,y = scatter(2500 if quick else 9000,(-64,-26,110,148),
                  lambda x,y: (under(x,y)>.1)&(np.abs(land.at(x,y)-10.8)<1.)&(land.sample(paths,x,y)<.3)&(grade(x,y)<1.3),72)
    grow("Lawn by the library",xy(x,y,-.04),tufts,["#7fb33f","#a3cc52","#639a3a","#b7c25c"],"#47752f",(.35,.8),lean=.07,shiver=.025,seed=73)
    q = fbm2(x/4,y/4,3,78) > .2
    grow("Clover by the library",xy(x[q],y[q],-.03)[::2],plants('clover',3,2),["#fff4d2","#ffd45c","#ffb3c4"],"#3f6b2a",(.9,1.8),seed=74)
    x,y = scatter(1500 if quick else 7000,(-64,-10,70,166),
                  lambda x,y: (land.sample(paths,x,y)>.12)*(1.-.86*land.sample(paths,x,y)),75)
    r = np.random.default_rng(76)
    n = len(x)
    stand("Stones along the path",xy(x,y,-.004),_gr_stonecol('granite',4),r.uniform(-pi,pi,n),.02+.11*r.random(n)**2.2,seed=77)
    x,y = scatter(3500 if quick else 15000,(-66,24,34,120),
                  lambda x,y: (land.at(x,y)>.1)&(grade(x,y)>.2)&(grade(x,y)<2.8)&offroad(x,y)&(field(x,y)>-.5)&(bed(x,y)>.4)&
                  (np.max(np.abs(boardxy(x,y)),0)>18.7)&(plot(x,y,-45,130,12.7,9.18)>0),79)
    grow("Bank grass",xy(x,y,-.07),tufts,["#74b03c","#9ccb4c","#5c9c3c","#b4c456"],"#4a7a30",(.45,1.1),lean=.1,shiver=.03,seed=80)
    said("grass by the library and the water", n, len(x))
close_ground()

# The bank between the chess court and the pond lies in the shade when we fly past it: two stone lanterns, white irises and ferns in their light.
def shady_bank():
    k = Works(91)
    for x,y,h in ((-39.9,76.6,.92),(-40.3,72.9,.78)):
        at = xy(np.array(x),np.array(y),-.05)
        toro(k,at,h,9.)
        glowball("Bank lantern",tuple(at+UP*h*1.75),120,"#ffb765",.16)
    k.done("Lanterns on the shady bank")
    x,y = scatter(420,(-44,-36,69,81),lambda x,y: (land.at(x,y)>.25)&(np.hypot(x+39.9,y-76.6)>.7)&(np.hypot(x+40.3,y-72.9)>.7)&(np.max(np.abs(boardxy(x,y)),0)>19.3),92)
    P = xy(x,y,-.05)
    grow("White irises on the bank",P[::2],plants('iris',3,4),["#ffffff","#d9d2ff","#f7f3ff"],"#5c9148",(.8,1.25),seed=93)
    grow("Ferns on the bank",P[1::2],plants('fern',3,4),["#6fae45","#8cc25a"],"#335f2c",(.7,1.3),seed=94)
    spot("Sky on the shady bank",(-46,71,15),(-39,76,1.5),700,"#d6e8ff",7.).visible_glossy = False
shady_bank()
