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
scarp([(-39,155),(-33,159),(-31,164),(-29.6,172),(-30,178),(-31,185),(-35,194)],1,19.,4.,82)
scarp([(-36,189),(-32,197),(-27.5,207),(-29,219),(-35,228),(-41,242)],1,24.,4.8,37)
scarp([(1,176),(-7,181),(-6.7,191),(-2,199),(-.5,208),(-4,222),(-11,227),(-13,237)],-1,25.,4.,106)
scarp([(32,26),(24,40),(29,59),(22,69),(26,83),(26,102),(32,119),(37,131)],-1,23.,4.7,194)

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
        return core & (grade(x,y)<1.31)&(land.at(x,y)>1.3)&offroad(x,y)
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
        x,y = scatter(520,(2.9,16,-6,20),lambda x,y: (x>y*.703+.48)&(grade(x*s,y)<1.28),194+s)
        P = xy(x*s,y,-.53)
        P = P[clear(P,3.8,28)]
        grow("Spar grove",P,stems,["#266735","#699234","#20763b"],
             "#072515",(.82,1.43),lean=.056,shiver=.009,seed=53+s)
    # This smaller stand is on the ledge itself, leaving the stair visible.
    P = np.array([xy(x,y,-.24) for x,y in [(-3.16,3.35),(-4.59,4.66),(-4.92,5.51),(-4.58,5.98),
                  (-3.82,4.39),(-5.9,7.32),(4.3,5.71),(3.91,4.1),(6.7,7.41)]])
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
    grow("Light catchers",P[clear(P,5.,12)],groves,["#27833a","#3a9135","#75a832","#1a7640"],
         "#15372d",(.57,1.24),lean=.052,shiver=.012,seed=221)
    x,y = np.array([(-57,141),(-59,99),(-31.4,123),(6,174),(13,72),(-31,34),
                    (-46,198),(25,113),(-71,154),(-12,223)]).T
    grow("Flecks of yellow",xy(x,y,-.29),groves,["#f5b526","#dfd136"],"#746120",(.68,1.09),seed=630)
    # Cushion growth in damp fissures, thicker below the fall line.
    x,y = scatter(3400 if quick else 7900,(-89,58,22,238),
        lambda x,y: (land.at(x,y)>-.08)&(grade(x,y)>.24)&gardenwall(x,y)&offroad(x,y),109)
    P = xy(x,y,-.22)
    P = P[clear(P,2.85,3.8)]
    grow("Scrub",P,bushes,["#648d2b","#89ab27","#307930"],"#133c2a",(.65,1.86),lean=.068,seed=410)
copses()
