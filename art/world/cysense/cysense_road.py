# The post road. x offsets are measured from the crown rather than from the world origin.
def rx(y):
    return -6.2 + 14.2*ss(-101,-65,y) - 8.25*ss(-56,-18,y) - .49*ss(-6,2,y) - 7.1*ss(6,34,y)
def rz(y):
    return RZ + 3.15*ss(-21,-104,y) - 1.52*ss(-86,-60,y)*ss(-25,-57,y) + 4.7*ss(3,45,y)
def road(h, y, up=0.): return np.stack(np.broadcast_arrays(rx(y)+h, y, rz(y)+up), -1)
def path_grade(x, y):
    along = ss(2.23, 4.61, x - .56*(x-y-5.32))
    return .71 * along * ss(-7.,-3.23,y) * ss(4.4,.03,y)
def edge(y):
    return np.maximum(5.08 + 1.38*ss(-2.,-5.,y) + .6*np.sin(.37*y+.35) + .34*np.sin(.79*y),
                      rx(y) + 5.43 + 5.7*ss(-6.,-17.,y) + 2.1*ss(-22.,-47.,y))
def roadside(x, y):
    d = x-rx(y); t = abs(d)
    low = fbm2(x*.083, y*.091, 4, 74); small = fbm2(x*.67, y*.77, 3, 7)
    west = np.maximum(-3.32-d, 0); east = np.maximum(d-3.4,0)
    hill = (.45*west + .068*west**1.39 + ss(.5,5.,west)*.24*west*low)
    hill *= 1.-ss(-19.,-16.,y)*ss(-5.,-7.,y)*ss(13.,9.,west)
    hill *= 1.-ss(6.,.2,abs(y-.31*x))*ss(34.,7.,west)*.85
    rise = east * (.18 - ss(-27,-8,y)*.27 + low * .25)
    z = rz(y) - .21 + ss(3.16,3.86,t) * (.21 + hill + rise + .17*small + .27*low)
    z += path_grade(x,y)
    # Hollow on the uphill side where the roots levered out.
    z -= 2.03*ss(3.37,1.,np.hypot(x-2.72, y-2.46))
    return z - 13.5 * ss(.08,2.18,x-edge(y)+.24*small)

rock_cut = rock("Green schist", "#111920", "#49524e", "#87958b", "#536432", .69,
                "#36462a", wet=.93, scale=1.7, soil="#392a22")
bank = Land((-48.,23.,-140.,112.), .45 if QUICK else .24, roadside)
bank.build("Hillside below the hundred cedars", rock_cut, keep=(bank.X < edge(bank.Y) + 2.3) | ((bank.Y > -10.6) & (bank.X < 16.2)))      # beyond its rim the west wall of the gorge takes over (cysense_pool.py)

# Each stone has a battered perimeter, a rolled shoulder, and a shallow crown.
def flag_material(t):
    p = where_(t)[0]; f = attr(t,"shoulder",out="Fac"); s = own(t)
    bloom = noise(t,p,.81,4,.64); flakes = noise(t,p* (1.,1.,.53),5.6,5,.67)
    grit = noise(t,p,62.,2); water = smooth(t,.36,.6,bloom*.61+.42*flakes+f*.09)
    quartz = smooth(t,.014,.0,(noise(t,p*(1.,.46,1.),2.,5,.64)-.34).abs())
    joint = cellular(t,p+(noise(t,p,4.,3,.55,1)-.5)*.19,1.28,"DISTANCE_TO_EDGE")
    split = (1.-smooth(t,.0,.009,joint)) * smooth(t,.45,.59,flakes)
    shade = mix(t,s,C_("#333b3c"),C_("#737872"))
    shade = shade*(.22+.8*f)*(.45+flakes)*(.75+grit*.5)*(1.-.52*split)
    shade = mix(t,quartz*.4, shade, C_("#868478"))
    moss = smooth(t,.52,.68,flakes*.68 + bloom*.34 + (.71-f)*.27)
    shade = mix(t,moss,shade,mix(t,grit,C_("#27321c"),C_("#65713b")))
    h = (grit*.00044 + flakes*.0037 + bloom*.009 - split*.003 + moss*.008*grit)
    return pbr(t,shade*(1.-water*.42), .37 - water*.231 + .14*moss,h,spec=.47,coat=.18*water)

def rain_film(t):
    p, _ = where_(t); T = now(t)["time"]
    cell = cellular(t,p*(1.,1.,.01),3.15)
    phase = cellular(t,p*(1.,1.,.01),3.15,out="Color").split()[0]
    time = (T*1.91 + phase*13.).fract()
    d = cell - time*.45
    wake = (1.-smooth(t,.018,.086,d.abs())) + (1.-smooth(t,.015,.046,(d+.14).abs())) * .49
    wake = wake * (1.-time)**1.1 * smooth(t,.05,.3,time)*smooth(t,.09,.28,phase)
    h = noise(t,p+vec(t,T*-.16,T*-.061,T*.21),3.,3)*.0019 + wake*.0027
    return pbr(t,C_("#19211e"),.088,h,coat=.13, spec=.44)
FLAGS = material("Battered blue flagstone", flag_material)
FILM = material("Rain dimples", rain_film)
def crown(x,y):
    # Two shallow wheel hollows hold water. Keep the stopping place firm under the tyres.
    bed = .057 * fbm2(x*.86,y*1.06,3,72) + .03 * fbm2(x*.41,y*.44,3,32) + .003
    bed -= .034 * ss(.51,.06,abs(abs(x)-1.04)) + .047 * ss(2.,2.86,abs(x))
    level = ss(1.5,1.97,abs(x-.3))
    return bed * np.maximum(level,ss(.46,.77,abs(y+4.52)))
def flagstones(name, L, wide, lay, seed, block=.53, main=False):
    r = np.random.default_rng(seed)
    runs = np.cumsum(r.uniform(.65,1.27,int(L / block * 2)+10)*block)
    runs = np.r_[0,runs[runs < L-.3*block], L]
    rows = []
    for a, b in zip(runs, runs[1:]):
        n = max(3, int(round(wide / (block*r.uniform(1.08,1.82)))))
        X = np.r_[0,np.cumsum(r.uniform(.55,1.55,n))]
        X = (X/X[-1]-.5)*wide
        rows.extend((x,u,a,b) for x,u in zip(X,X[1:]))
    x,u,y,v = np.array(rows).T; n = len(rows)
    th = np.linspace(-math.pi,math.pi,17 if QUICK else 25)[None,None,:]
    r0 = r.uniform(.93,1.026,(n,1,th.shape[-1])); r0[...,-1] = r0[...,0]
    width = r.uniform(.42,.58,(n,1,1)); cut = r.uniform(4.2,11.4,(n,1,1))
    lift = r.uniform(-.011,.018,(n,1,1)); tilt = r.normal(0,.011,(n,2,1))
    w = np.array([.955,1.,.957,.832,.54,.025,.0])[None,:,None]
    def rnd_edge(t): return w * r0 * t / ((abs(np.cos(th))**cut + abs(np.sin(th))**cut)**(1./cut))
    a, b = rnd_edge(np.cos(th)), rnd_edge(np.sin(th))
    U = (x+u)[:,None,None]*.5 + (u-x)[:,None,None]*a*.491
    V = (y+v)[:,None,None]*.5 + (v-y)[:,None,None]*b*.493
    U += .094*np.sin(V*1.8+.34*U)*ss(wide*.5,wide*.39,abs(U))
    V += .042*np.sin(U*3.4+V*.71) + .019*np.sin(12*U+V)
    dz = np.array([-.19, -.048,-.014,-.004,.0,.003,.003])[None,:,None]
    pitch = tilt[:,:1]*a + tilt[:,1:]*b
    if main:
        Y = V - 129
        bed = crown(U,Y)
        firm = ss(1.47,1.85,abs(U-.3)) + ss(.5,.72,abs(Y+4.52))
        lift = lift * np.minimum(1.,firm)
        pitch *= np.minimum(1.,firm)
    else: bed = 0.
    P = lay(U,V) + (bed+dz+lift+pitch*.72)[...,None]*UP
    m = P.shape[2]; q = grid(w.shape[1],m)
    if main: q = q[:,::-1]
    F = q[None] + (np.arange(n)*m*w.shape[1])[:,None,None]
    own_ = np.broadcast_to(width*5.-2., U.shape)
    f = np.broadcast_to(np.array([.02,.13,.62,.94,1.,1.,1.])[None,:,None],U.shape)
    mesh(name,P.reshape(-1,3),F.reshape(-1,4), FLAGS, attrs={"own":own_.ravel(),"shoulder":f.ravel()})

def paving():
    flagstones("The old highway", 163., 5.56, lambda x,y: road(x,y-129), 701, main=True)
    y,x = np.meshgrid(np.linspace(-129,33,972),np.linspace(-2.81,2.81,54),indexing="ij")
    z = -.013 + .023*fbm2(x*.67,y*.68,2,77) - .046*ss(2.08,2.78,abs(x))
    z -= .033*ss(1.,.54,abs(y+4.6))
    skin("Ruts full of sky",road(x,y,z),FILM,flip=True)
    # Running water between the kerbs, fed by the cut. Stone lips stop at both turnings.
    flow = water("Black gutters","#13282a",.18,.27,(.06,1.3),.12,glint=.52)
    y = np.linspace(-120.,34.,700)
    for side in (-1,1):
        h = (3.08 + .055*np.sin(y*.21))*side
        Q = np.stack([road(h+i,y,-.111) for i in (-.24,.24)],1)
        skin("Running gutter",Q,flow,flip=True)
        k = Works(37+side)
        for d, width, z in [(2.8,.129,-.025),(3.35,.21,.063)]:
            T = np.cumsum(k.r.uniform(.53,1.32,175))-122
            cut = ((T< -6.2)|(T>1.3)) if side>0 else ((T< -17.1)|(T> -7.7))
            a,b = T[:-1][cut[:-1]], T[1:][cut[:-1]]
            k.beam(road(d*side,a,z-.117),road(d*side,b-.006,z-.117),width,.23,"#737772",kind="stone")
        k.done("Chamfered gutter lips")
    # Small triangular apron on the curving inside of the turn to the red bridge.
    def way(v,s):
        f = s/2.74; yy = -3.0 + 1.22*v
        x = (1.-f)*(rx(yy)+2.76) + f*(4.78-v*.7071)
        y = yy*(1.-f) + f*(-.54+v*.7071)
        return np.stack((x,y,RZ+path_grade(x,y)-.035+.024*f),-1)
    flagstones("Turn to the ford", 2.74, 3.49, way, 765, .42)
    a, b = np.meshgrid(np.linspace(0.,2.78,16),np.linspace(-1.78,1.78,20))
    skin("Water across the apron",way(b,a)-UP*.018,FILM,flip=True)

def walls():
    # North of the tea door the stonework gives way twice, finally at the cedar.
    k = Works(149)
    for i, (lo,hi,elev,side) in enumerate([(-124.,-17.3,1.58,-1),(-8.2,4.2,1.49,-1),(4.2,42.,1.56,-1),
                                          (-118.,-8.7,.62,1),(5.7,32.,.73,1)]):
        a = np.linspace(lo,hi,max(12,int(6*(hi-lo))))
        y = a[:: -side]
        z = elev*(.94 + .12*np.sin(.39*y+side) + .063*np.sin(y*.81))
        if i==1: z *= .18+.82*(ss(-1.5,-3.56,y)+ss(1.,3.9,y))
        upper = road((3.83+.07*np.sin(y*.67))*side, y, z)
        lower = road(3.54*side, y, -.27)
        masonry(k, np.stack([lower,upper]), .65, .134, "#6e7264", 82+i, fine=8 if QUICK else 13, moss=.92)
        back = upper + np.array((.59*side,0,0))
        k.sheet(np.stack([upper,back]),"#566445",kind="stone")
        k.sheet(np.stack([back, lower + (1.01*side,0,0)]),"#44493c",kind="stone")
        pts = steps_(upper, .76)
        move = np.array((.19*side,0,.039))
        k.beam(pts[:-1]+move,pts[1:]+move,.83,k.r.uniform(.109,.21,len(pts)-1),"#687056",kind="stone")
    k.done("Split dry walls")
    # Sheltered stone lanterns. A broken dark one is tucked below the nearest cedar.
    c = collection("Snow hats")
    for i in range(3):
        k = Works(80+i)
        toro(k, (0,0,0),1., 5.1-.54*i,"#807c69")
        for z,r in ((1.54,.48), (2.,.36), (.237,.49)):
            k.turned([(r,z), (r+.018,z+.025), (r*.9,z+.053)], (0,0,0), "#666652",6,kind="stone")
        k.done("Lichen and paper", c)
    for side, places in ((-1,[-109,-94,-84,-74,-58,-49,-39,-29,-19.5]),(1,[-115,-99,-89,-71,-63,-54,-42,-34,-24,-15.9,-11.3])):
        r = np.random.default_rng(134+side); y = np.array(places)
        h = r.uniform(.76,.99,len(y)); a = road(side*3.14,y,.041)
        k = Works(133); k.box(a-UP*.145,(1.06,1.03,.29),"#777467",kind="stone")
        k.done("Plinths over the runnel")
        stand("Way lights",a,c,r.uniform(-.3,.3,len(y)),h)
        for p,s in zip(a,h):
            glowball("Oil on water",p+UP*1.76*s-(side*.24,0.,0.),98*s,"#ff9a40",.38)
            spot("Pool",p+UP*1.62*s-(side*.29,0,0),p-(side*1.79,0,0),54*s,"#ff9d38",.84)

# A tongue of loose soil on the paving, wall stones blown past the drain and a spray of bast.
def impact():
    def spoil(x,y):
        g = .5 * fbm2(x*1.1,y*1.1,4,35) + .28*fbm2(x*2.1,y*2.1,3,36)
        stone = ss(3.27,.09,np.hypot((x+3.41)*1.23,(y+1.2)*.9))
        z = (.84+g*.54)*stone + (.39+.22*g)*ss(-3.4,-.8,y+.62*g) - .12
        return z + RZ
    L = Land((-5.2,2.16,-5.17,.5), .057,spoil)
    L.build("The cedars earth",rock("Wrenched turf","#181c13","#433223","#704829","#443122",.66,scale=5.,wet=1.))
    c = collection("Shoulder stones")
    for i in range(8):
        k = Works(34+i)
        v,f = ball_(8,13)
        v = .5*np.sign(v)*abs(2*v)**.46
        v *= (1+fbm3(*(v.T*2.4),3,84+i)[:,None]*.26) * (1.,.82,.63)
        k.stamp(v,f,(0,0,0),1.,"#79776a",kind="stone",soft=False)
        k.done("Spalled granite",c)
    r = np.random.default_rng(72)
    A = np.concatenate([r.normal((-3.31,-2.01),(.89,.71),(121,2)),r.normal((-.41,-1.27),(1.25,.75),(214,2))])
    A = A[(A[:,0]<1.77) & (A[:,1]>-3.6)]
    H = L.at(*A.T)
    size = r.uniform(.09,.91,len(A))**2 * np.where(A[:,0]>-2.1,.48,1.)
    P = np.column_stack([A,np.maximum(H-.019,RZ-.012)+size*.23])
    stand("The crushed courses",P,c,size=size,tilt=r.normal(0,.45,A.shape[:1]+(3,)))
    # Splinters aligned with the broken branch, some still on top of the heap.
    k = Works(76); n = 210
    x,y = r.normal((-2.06,-2.5),(.77,.52),(n,2)).T
    a = r.normal(-.91,.74,n)
    Q = np.column_stack([x,y,np.maximum(L.at(x,y)+.01,RZ+.018)])
    k.pole(Q,Q+np.column_stack([np.cos(a),np.sin(a),r.normal(.04,.12,n)])*r.uniform(.03,.36,(n,1)),
           r.uniform(.005,.025,n),np.array(C_("#dd9c56"))*r.uniform(.12,.98,(n,1)),.001,5,kind="wood")
    k.done("Fresh chips")

paving()
walls()
impact()
said("Post road", sum(len(o.data.polygons) for o in S.collection.objects if o.type=="MESH"), "faces so far")
