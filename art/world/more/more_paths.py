# Two systems of paths: the pass curves with the strata, the footpath steps across them.
passway = bend_([(8,93,1.12),(12,106,1.35),(21,117,2),(26,131,3.9),(26,146,5),
                 (20,157,5.7),(7,163,6.7),(-2,169,8.1),(0,174,9.4),(14,180,12.5),
                 (18,185,14.2),(14,190,15.6),(-1,195,17.9),(-3,200,19.5),(1,204,21.4),
                 (16,210,24.6),(17,215,26.8),(10,220,28.2),(-3,225,30.4),
                 (-4,230,31.5),(5,237,33.1),(18,240,34.5),(29,250,35)], 310)
paths = np.zeros_like(land.Z)
goldway = np.zeros_like(land.Z)
def cut(P, width, feather, field_, wear=.0):
    # Only visit height samples within a brush width of a segment.
    P = np.asarray(P, float)
    R = width*.5+feather
    dist, H = np.full_like(land.Z, R), land.Z.copy()
    for a, b in zip(P, P[1:]):
        lo, hi = np.minimum(a,b)-R, np.maximum(a,b)+R
        i, j = land.x.searchsorted([lo[0],hi[0]])
        u, v = land.y.searchsorted([lo[1],hi[1]])
        box = np.s_[u:v, i:j]
        x,y = land.X[box]-a[0], land.Y[box]-a[1]
        dx,dy,dz = b-a
        t = np.clip((x*dx+y*dy)/(dx*dx+dy*dy),0,1)
        d = np.hypot(x-t*dx, y-t*dy)
        keep = d < dist[box]
        dist[box][keep] = d[keep]
        H[box][keep] = a[2]+dz*t[keep]
    active = dist < R
    d = dist[active]
    H[active] += wear * (perlin2(land.X[active]*1.3, land.Y[active]*1.3, 61)
                          - .8*np.exp(-((d-width*.221)/.17)**2))
    land.Z[active] += (H[active]-land.Z[active])*ss(R, R-feather+.28,d)
    if field_ is not None:
        field_[active] = np.maximum(field_[active], ss(width*.5+.46,width*.5-.26,d))
cut(passway, 4.65, 3.1, goldway, .075)
walks = [
    [(-12,70,1.1),(-14,65,1.4),(-14,61,1.5),(-9,56,1.7),(2,55,1.6),(8,64,1.2),(6,73,1.05)],
    [(-9,56,1.7),(-16,49,1.4),(-16,45,1.25)],
    [(-46,51,1.05),(-48,60,.93),(-47,68,.85)],
    [(8,92,1.1),(7,102,1.1),(-3,106,1.14),(-12,109,1.12),(-19,108,1.12)],
    [(-47,68,.85),(-49,76,1),(-48,80,1.25),(-47,84,2.9),(-45,88,5.16)],
    [(-40,112,5.16),(-38,114,6.2),(-39,117,8.8),(-43,119,10.75),(-45,122,10.8)],
    [(-35,104,5.14),(-32.6,106,5.25)],
    [(-45,121,10.8),(-55,121,10.8),(-59,128,10.8),(-58,136,10.8),(-53,142,10.8),
     (-43,148,12.25),(-43,151,14.6),(-51,156,19.9),(-51,163,20)],
    [(-39,120,10.8),(-34,123,10.8),(-34,131,10.8),(-37,140,10.8),(-43,148,12.25)],
    [(-39,183,20),(-34,184,20),(-31.6,184,20)],
    [(-5,184,15.6),(.5,188,15.1),(9,189,16.4),(14,190,15.6)]
]
for P in walks: cut(P, 2.45, 2.15, paths, .025)

# Above the cherry ford the river leaps from an eroded sill.
def sill():
    x,y = land.X, land.Y
    q = fbm2(x/12, y/13, 3, 17)
    u,v = x+30+q*1.9, y-259
    h = 34 + q*4 - 4.5*ss(8,3,np.abs(u))
    front = ss(-3.5,-.5,v+q*1.35)
    mask = ss(20,7,np.abs(u))*ss(-7,-3,v)*ss(37,21,v)
    land.Z += (h*front-.5-land.Z)*mask
    lagoon = water("The lip", "#2a7161", .37, flow=(.04,-1.3))
    skin("Sill", xyz(np.array([[-38,-22]]), np.array([[278],[258.7]]), 31.4), lagoon)
    # White spray, not grey: the fall stands in the shade of its own canyon.
    plain = _air_heaps
    globals()["_air_heaps"] = lambda name, C, R, heat, alpha, *a, **k: plain(name, C, np.asarray(R)*1.35, heat, np.asarray(alpha)*.5, *a, **{**k, "lit": "#ffffff", "dark": "#a9d3da", "glow": .25})
    for i,(dx,w,l,z) in enumerate([(-4.4,3.8,6.4,31.5),(.5,7.1,7.6,31.53),(4.2,2.7,5,31.46)]):
        fall("Cataract",(-30+dx,258.8,z),0,w,seed=200+i,throw=l)
    globals()["_air_heaps"] = plain
sill()

# The mill run comes out under the palisade and breaks into the red gate pool.
def sluice():
    P = np.array([(-36.5,163,14.3),(-34,158,14.15),(-31,154,14.),(-28.3,151,13.8)])
    D = side(P)
    k = Works(90)
    for s in (-1,1):
        Q = P+D*(s*2.23)
        k.beam(Q[:-1],Q[1:],.73,1.3,"#757065",kind="stone")
    k.beam(P[:-1]-UP*.59, P[1:]-UP*.59,4.85,.59,"#595643",kind="stone")
    for p,d in zip(P[1:],D[1:]):
        # Piers of fitted stone, every course laid across the one below.
        r = np.random.default_rng(int(p[1]*7))
        yaw, top = yaw_to(d), p[2]-.92
        u, v = np.array([cos(yaw),sin(yaw),0.]), np.array([-sin(yaw),cos(yaw),0.])
        z, n = top, 0
        while z > top-13.4:
            h = r.uniform(.42,.68)
            grow_ = 1.+.018*n
            cuts_ = np.sort(np.r_[-1.3,r.uniform(-.75,-.2),r.uniform(.3,.85),1.3])*grow_
            for a_,b_ in zip(cuts_,cuts_[1:]):
                for s in (-1,1):
                    e,f = (u,v) if n%2 else (v,u)
                    at = p*(1,1,0)+UP*(z-h*.5)+e*(a_+b_)*.5+f*(.66*s*grow_+r.normal(0,.03))
                    k.box(at,(b_-a_-.05,1.24*grow_,h-.045),["#6f6a58","#5c5847","#7a7461","#666e55","#57604a"][r.integers(0,5)],
                          yaw+(0. if n%2 else pi/2)+r.normal(0,.016),kind="stone")
            z -= h
            n += 1
        k.beam(p-d*2.7-UP*1.1,p+d*2.7-UP*1.1,.68,.62,OLD)
    k.done("Old spillway")
    skin("Race",np.stack([P-D*2, P+D*2],1),water("Race", "#237967", .37, flow=(.75,-1.3)))
    fall("Spillway",P[-1],0,4.2,(.64,-.77),seed=70,throw=4.6)
sluice()

# Colour is continuous through the paths, even over the eroded shoulders.
def dye():
    t = stonewall.node_tree
    p = next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
    original = E(t,p.inputs["Base Color"].links[0].from_socket,True)
    loc,up = where_(t)
    z = loc.split()[2]
    sand = noise(t,loc,1.8,6,.68)
    grain = noise(t,loc,22.,2,.64)
    cloud = noise(t,loc,.35,4,.68)
    land_ = mix(t, smooth(t,-.16,.94,z+(sand-.5)*.6),
                mix(t,cloud,C_("#232f26"),C_("#8b8460")),original)
    way, gold = [attr(t,a,out="Fac") for a in ("way","gold")]
    line = smooth(t,.03,.9,way.max(gold)+(.5-sand)*.72+(.5-grain)*.2)
    earth = mix(t,gold,C_("#c5a473"),C_("#ffb42c"))*(.44+sand*.45+cloud*.5+grain*.3)
    put(t,p.inputs["Base Color"],mix(t,line,land_,earth))
    put(t,p.inputs["Emission Color"],earth*(gold*.18))
    put(t,p.inputs["Emission Strength"],1.)
dye()
# Beyond the gate the river comes through a canyon. Its walls of split stone (more_canyon.py) stand along this line, rock on the left of it, and the hills make room for them.
rim_ = bend_([(x, y, 0.) for x, y in ((-36,159), (-31.5,156.2), (-27.4,157.8), (-25.3,161.5), (-24.8,166), (-24.6,172), (-24.6,180), (-24.4,186), (-24.2,191), (-24.6,196), (-24.4,201), (-23,206), (-21.8,210.5),
    (-22,215), (-24.4,220), (-24.8,225), (-27.6,230), (-31.4,235), (-34.4,240), (-37,245), (-39,249.6), (-39.6,253.6), (-37,256.8), (-33,257.4), (-27,257.4), (-21,256.9), (-16.4,254.6), (-14.3,250), (-14.1,245), (-12.5,240),
    (-12.1,235), (-12.1,230), (-11.9,225), (-10.4,220), (-8.8,215), (-7.4,210), (-6.8,205), (-8.4,200), (-8.9,195), (-10.2,190), (-11.7,185), (-13.1,180), (-11.8,175), (-8.7,170), (-4.9,165.4), (-.8,162.6), (4,161.8), (9,164))], 560)[:, :2]
rimlong = np.r_[0, np.cumsum(np.hypot(*np.diff(rim_, axis=0).T))]
rimleft = np.gradient(rim_, axis=0) @ np.array([[0., 1.], [-1., 0.]]); rimleft /= np.linalg.norm(rimleft, axis=1)[:, None]
uncut = land.Z.copy()
def room():
    i, j = land.x.searchsorted([-60, 24]); u, v = land.y.searchsorted([146, 274])
    box = np.s_[u:v, i:j]
    x, y, z = land.X[box], land.Y[box], land.Z[box]
    best, at_ = np.full(x.shape, 1e9), np.zeros(x.shape, int)
    for k, (a, b) in enumerate(rim_):
        d = (x-a)**2+(y-b)**2
        m = d < best
        best[m], at_[m] = d[m], k
    behind = np.sqrt(best)*np.sign((x-rim_[at_,0])*rimleft[at_,0]+(y-rim_[at_,1])*rimleft[at_,1])
    toe = .5+1.7*np.exp(np.minimum(behind,0)/2.2)+.6*fbm2(x/4,y/4,3,61)
    low = np.where(behind > 0, z-(z+4.)*ss(5.3,3.7,behind), np.minimum(z,toe))
    land.Z[box] = z+(low-z)*ss(3,11,rimlong[at_])*ss(rimlong[-1]-2,rimlong[-1]-9,rimlong[at_])
room()
land.build("The eight landings",stonewall,{"way":paths,"gold":goldway})

# Deep pools, moving water, and a little white fringe just inside the bank.
flume = water("Heron water", "#095956", .28, .79, (.18,-.48), glint=.73, rough=.09)
def stream():
    x, y = np.meshgrid(np.arange(-80,66,.65 if quick else .34), np.arange(-32,264,.65 if quick else .34))
    z = land.at(x,y)
    f = .74*ss(-1.85,.1,z)+.25*fbm2(x/2.6,y/3.6,3,58)
    f += 1.24*bellhill(x,y,-30,251,8,2.9)+1.3*bellhill(x,y,-25,147,4.,3.)
    skin("Eight pools",xyz(x,y,0),flume,{"foam":np.clip(f,0,1)},True)
stream()

# Decks meet prepared landing stones; the upper crossing hangs from the cliff.
def crossings():
    k = Works(14)
    def span(a,b,wide,rise):
        d = np.subtract(b,a)
        o,_ = arch("Red moon",np.linalg.norm(d),wide,rise,"#a7331e",4,foot=8.)
        o.location = np.add(a,b)*.5
        o.rotation_euler = (0, -math.atan2(d[2],np.hypot(*d[:2])), yaw_to(d))
        for x,y,z in (a,b): k.box((x,y,z-.39),(1.55,wide+.64,.77),"#716d60",yaw_to(d),kind="stone")
    span((-32.6,106,5.25),(-19,108,1.12),2.45,1.62)
    span((-46,51,1.05),(-16,45,1.25),2.6,3.15)
    A,B = (-26.9,184,20.15),(-9.7,184,15.75)
    P = hanging("Listening bridge",A,B,1.7,2.6)
    for x,z,l in ((-28.9,20.02,4.4),(-7.5,15.62,4.8)):
        for i in range(int(l/.31)): k.box((x-l*.5+.31*(i+.5),184,z),(.27,2.9,.13),OLD)
        for y in (182.8,185.2): k.box((x,y,z-.2),(l,.24,.26),OLD)
    string_of("Bridge lamps", [P+(0,1.43,1.69)], lamps("Small amber"), 3.5, .85)
    for i,y in [(4,80),(5,111),(7,144)]:
        curve = along(walks[i],.25)
        q = curve[curve[:,1]>=y]
        a = stairs(k,q+UP*.067,2.32)
        for s in (-1,1):
            b = a[::7]+side(a)[::7]*1.16*s
            k.pole(b-UP*.36,b+UP*1.06,.068,OLD,m=8)
            k.path(b+UP,.059,BAMB,7)
    k.done("The stair between gardens")
crossings()
