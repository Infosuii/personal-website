# The sky opens a little beyond the broken crown. Keep dark steps below the snow.
def ranges_cold():
    m = massif("The snow line","#0a191c","#162025","#afd0db",.698,.081, "#b2d8ee",(-.5,-1.,.2))
    mass("Volcano","volcano",(595,980,-65),195,312,m,-8,step=10 if QUICK else 5)
    for i,(x,y,s,h,a) in enumerate([(623,841,176,151,-36),(660,542,136,135,-57),(365,447,93,101,-53)]):
        m = massif("Back range", "#102d2c","#243732","#849e9d",.97,.14)
        mass("Rain divide","range"+str(i),(x,y,-55),s,h,m,a,step=12 if QUICK else 7)
    mass("Eastern ridge","range0",(709,-82,-64),122,128,m,-86,step=10)
    mass("East shoulder","range2",(487,-100,-69),94,94,m,-99,step=9)
    Land((-780.,1690.,-1400.,1660.),23.,lambda x,y:-59.+3.4*fbm2(x/31,y/32,3,39)).build("Bottom of the valley",rock_cut)
    veils("Wisps around the snow shoulder",
          [((479,817,97),560,33,.49), ((442,743,78),450,51,.58), ((297,612,52),620,95,.62),
           ((382,415,27),630,92,.48), ((238,239,2),472,71,.44)],
          bare("Blue silver",veil_("#335961","#82a596",1.46,3.7)), (6,-19))

# Innumerable lamps, but only one road wakes up. Each point knows the time it gets the word.
def early(t,T):
    """Every lamp burns while the camera comes in over the gorge. They go out behind the cedars, so that the word can be passed on again."""
    return 1. - smooth(t,.7,1.7,T)
def distant(t):
    q = now(t); T = q["time"]
    start = attr(t,"message","INSTANCER","Fac")
    turn_on = (smooth(t,start,start+.29,T) + early(t,T)).min(1.)
    on = turn_on * attr(t,"light","INSTANCER","Fac")
    breath = (T*4.+rnd(t)*45.).sin()*.16
    return emit(t,inst(t,"tip"),on*(1.+breath))

def valley_light(t):
    p, nz=where_(t)
    grass=noise(t,p,.093,6,.64)
    fields=smooth(t,.46,.94,nz)*smooth(t,.27,.71,grass)
    lit=attr(t,"fires",out="Fac")
    c=mix(t,fields,C_("#112327"),C_("#3c5736"))
    return pbr(t,c,.76,h=grass*.52,emit=vec(t,lit*.32,lit*.088,lit*.013))

def low_country():
    # Folded, human-scale terraces on the near side; the second spur receives the bypass.
    def hills(x,y):
        s = fbm2(x/104.,y/126.,4,702); v = fbm2(x/21.,y/23.,3,51)
        high = -48. + ss(66,233,y+13*s)*(77.+9*s) + 5*np.sin(.027*x+.04*y)
        saddle = ss(14.,83.,abs(x-160.-34*np.sin(.071*y)))
        high = high + 9*saddle + 12*s + 2.9*v - ss(209.,289.,y)*41.
        high -= 26 * ss(160.,270.,x)
        tier = high/3.6
        return high*.76 + .864*(np.floor(tier)+ss(.57,1.,tier%1.))
    L = Land((-89,491,-156,413), 2.5 if QUICK else 1.29, lambda x,y: basin(x,y,hills(x,y)))
    global VALLEY; VALLEY = L
    SHELF[:,2] += ss(75.,120.,SHELF[:,1]) * (L.at(*SHELF[-1,:2]) - SHELF[-1,2])
    # Linear chains along the branching roads, with the old crossing dark between its abutments.
    points=[]; colors=[]; sizes=[]; strengths=[]; times=[]; r=np.random.default_rng(475)
    settlements=[]
    def route(points_,primary=False,gap=False):
        P = steps_(bend_([(*p,0.) for p in points_],101),2.55 if primary else 3.14)[:,:2]
        x,y = P[:,:2].T; z = L.at(x,y)
        delta = np.gradient(P,axis=0); delta /= np.linalg.norm(delta,axis=1)[:,None]
        side = np.column_stack([delta[:,1],-delta[:,0],0*x])
        c = np.column_stack([x,y,z+.28])
        skin("Road below", np.stack([c-side*1.18,c+side*1.18],1), FLAGS, flip=True)
        n=len(c); k=np.linspace(0,1,n)
        keep = r.random(n) > (.018 if primary else .115)
        if gap: keep &= (k<.32)|(k>.56)
        j = np.where(keep)[0]
        points.append((c + UP * r.uniform(1.72,2.82,(n,1)))[j])
        colors.append(np.linspace(C_("#ff7a26"),C_("#ffce73"),12)[r.integers(0,12,len(j))])
        sizes.append(r.uniform(.19,.38,len(j))*(1.51 if primary else 1.))
        strengths.append(r.uniform(8.,21.,len(j))*(1.7 if primary else .77))
        times.append(10.2 + 2.2*k[j] if primary else k[j]*0.-1.)
        for i in range(1,len(c)-1,8):
            if not keep[i] or r.random()>.36: continue
            for _ in range(int(r.integers(1,5))):
                q = c[i] + side[i]*r.choice((-1,1))*r.uniform(6,14)+r.normal(0,3,3)
                if q[0]>52 or q[1]>120: settlements.append(q[:2])
    route([(69,121),(62,151),(88,177),(116,174),(140,200),(178,206),(214,242)],gap=True)
    route([(70,122),(94,134),(125,118),(155,139),(142,162),(140,200)],True)
    route([(61,151),(122,149),(181,155),(196,185),(231,201),(268,192)])
    route([(67,20),(74,57),(103,81),(94,134)])
    route([(45,97),(82,91),(133,74),(149,101),(125,118)])
    route([(155,139),(183,112),(191,59),(177,40),(184,-27)])
    route([(263,44),(218,69),(191,59),(133,74),(112,34),(78,31),(45,-11)])
    route([(25,174),(61,190),(82,217),(121,223),(142,200)])
    route([(103,81),(119,94),(166,96),(185,111),(220,84),(218,69)])
    route([(142,201),(156,176),(178,171),(207,144),(241,149),(266,124)])
    route([(181,155),(206,144),(209,91),(266,124),(265,79)])
    # A warm wash under the village lights is baked into the hills, not hundreds of point lights.
    wash=np.zeros_like(L.Z)
    for P in (np.concatenate(points),np.array(settlements)):
        x,y=P[:,:2].T
        np.add.at(wash,(((y-L.y0)/L.step).astype(int),((x-L.x0)/L.step).astype(int)),1./L.step**2)
    wash=blur(wash,3)*.78 + blur(wash,8)*1.3
    L.build("Rice terraces through rain",material("Valley at dusk",valley_light),{"fires":wash})
    # Lanterns in windows are less regular than the road itself.
    P = np.array(settlements); z = L.at(*P.T)
    stand("Outlying farmsteads",np.column_stack([P,z-.62]),houses,size=r.uniform(.38,.65,len(z)),seed=224)
    halos = collection("Points of flame"); v,f=ball_(4,6)
    mesh("Valley light",v,f,material("Fire through water",distant),where=halos)
    chain=stand("The new way round",np.concatenate(points),halos,0.,np.concatenate(sizes),
                tip=np.concatenate(colors),light_=np.concatenate(strengths))
    tag(chain,"message",np.concatenate(times))
    # Leave the lit routes open between ragged fir forests.
    x,y = scatter(4800 if not QUICK else 1300,(-40,330,0,286),
                  lambda x,y: ((x>51)|(y>118))*ss(.03,.43,fbm2(x/32.,y/29.,3,123)),27)
    stand("Fir ridges",L.points(x,y,-.61),greenfirs,size=r.uniform(.21,.85,len(x)),
          tip=C_("#254333"),root=C_("#081b1b"))
    banks = [((94,69,-17),97,21,.34), ((165,41,-24),171,37,.41),((78,169,4),143,26,.36),
             ((146,133,-6),208,41,.46), ((213,227,12),206,42,.42), ((236,64,-11),158,36,.39)]
    veils("Smoke in the folds",banks,bare("Low scud",veil_("#37595a","#77989a",.72,1.73)), (21,21))

# A shelf bent round the gorge wall. v is the signed distance inwards from the road centre.
SHELF = bend_([pt(*p) for p in [(15.78,10.46,.72),(18.39,13.08,1.09),(20.5,17.1,1.76),(21.2,24,2.16),
                               (24.6,29.8,3.06),(31.,34.8,3.81),(35.6,42.,4.97),(35.,50,5.62),
                               (32.,57.,6.45),(32.6,67.,8.42),(39.,78.,10.05),(41.,93.,12.91),
                               (48.,104.,14.2),(61.,114.,13.),(69.,121.,10.)]],420)
arc = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(SHELF,axis=0),axis=1))]
INTO = np.cross(UP,np.gradient(SHELF,axis=0))
INTO /= np.linalg.norm(INTO,axis=1)[:,None]
def shelf(v,s):
    p = np.stack([np.interp(s,arc,a) for a in SHELF.T],-1)
    side = np.stack([np.interp(s,arc,a) for a in INTO.T],-1)
    return p + side*np.asarray(v)[...,None]

def ravine():
    # Columnar rock below the path; hook the top of the cut directly onto the sill.
    s = np.linspace(0,arc[-1],370 if QUICK else 704)
    Z = lambda a: np.interp(a*arc[-1], arc, SHELF[:,2])
    _, P, N = cliff("Over the gorge", shelf(-2.87,s)[:,:2], -69., lambda a:Z(a)-1.48,rock_cut,
                    len(s),75 if QUICK else 146,41,1,(2.24,16),(.66,3.7),(.65,9),.46,prof=lambda u,v: 7.31-1.12*v)
    def hem(a,b,scale,seed):
        v = np.linspace(0.,1.,21)[None,:,None]
        X = a[:,None]*(1-v) + b[:,None]*v
        displacement=fbm3(*(X.transpose(2,0,1)*.91),4,seed)
        X[:,:,2] += np.sin(v[0,:,0]*math.pi) * displacement * scale
        skin("Broken shoulder",X,rock_cut,{"cav":.58+displacement*.81})
    hem(P[:,-1],shelf(-2.57,s)-UP*.37,.79,32)
    lip = shelf(-2.29,s)
    k = Works(76)
    masonry(k, np.stack([shelf(-2.74,s)-UP*1.06,lip]),.66,.19,"#646852",63,fine=7)
    k.done("Cap of the scarp")
    y = np.linspace(0.,arc[-1],502)
    X = np.stack([shelf(v,y)-UP*.143 for v in np.linspace(-2.59,5.91,38)],1)
    X[:,20:,2]+=(np.linspace(0.,.68,18) + fbm2(X[:,20:,0]*.92,X[:,20:,1]*.88,4,52) * .4)*ss(1.84,3.2,np.linspace(-2.59,5.91,38)[20:])
    skin("Shelf roadbed",X,rock_cut)
    # A second, inward-facing cut leaves a standing terrace above the road.
    def wall_top(u):
        return Z(u) + .75 + ss(.139,.36,u) * (2.7+np.sin(u*28)*1.59+fbm2(u*18,u*3,4,46)*2.1)
    _,P,N = cliff("The cut", shelf(4.04,s)[:,:2],lambda u:Z(u)-1.8,wall_top,rock_cut,len(s),73,
                  68,1,(1.15,7),(.62,2.),(.42,3.),.32)
    q = P[:,-1]
    left = shelf(8.15,s); left[:,2] = q[:,2]*.9 + .4
    hem(q,left,.94,52)
    skin("Outer wall of the cleft",np.stack([left,left - UP*79],1),rock_cut)
    # A broken green skyline with just one windswept pine over the first turn.
    r = np.random.default_rng(65)
    P = (q + left) * .5
    a = np.arange(int(len(s)*.33),len(s),29)
    stand("Scots on the shelves",P[a]-UP*.52,pines,r.uniform(-1.6,.2,len(a)),
          r.uniform(.18,.37,len(a)),tip=C_("#405533"),root=C_("#172b1c"))
    a = r.integers(4,len(P)-4,152)
    grow("Wind on the ledge",P[a]-UP*.33,bushes,"#577331",size=(.6,1.6),seed=62)
    spot("Rain light across the cut",(45.,24.,24.),(19.,27.,7.),6500.,"#8ec1c1",17.)
    # Abutments shelter the last dry stone from the torrent.
    for i,(x,y) in enumerate([(4.78,-.54),(15.78,10.46)]):
        k = Works(31+i); stonebase(k,2.2,4.62,-8.,.53,.14,size=.76,seed=32)
        k.box((0,0,.55),(2.27,4.58,.23),"#676557",kind="stone")
        k.done("Anchor",at=pt(x,y)+xy(.7854)*(-.94+1.88*i),yaw=.7854)
    flagstones("Path above the valley",arc[-1],3.92,shelf,790,.65)
    a,b = np.meshgrid(np.linspace(0.,arc[-1],652),np.linspace(-2.08,2.08,23), indexing="ij")
    skin("Rain on the shelf",shelf(b,a)-UP*(.015+.008*np.sin(a*3.1))[...,None],FILM)
    # Culvert and parapet. The cedar rail ends in black caps with copper collars.
    A = np.arange(0,arc[-1],.41)
    k = Works(30)
    for v in (-2.04,2.):
        Q = shelf(v,A)
        k.beam(Q[:-1]-UP*.04,Q[1:]-UP*.04,.28,.28,"#76786c",kind="stone")
        if v>0: continue
        k.beam(Q[::4],Q[::4]+UP*1.04,.136,.136,"#84402a")
        for h,w,c in ((.37,.094,"#a8301b"),(.8,.112,"#a03018"),(.93,.124,"#361e15")):
            k.beam(Q[:-1]+UP*h,Q[1:]+UP*h,w,w,c)
        k.box(Q[::4]+UP*1.04,(.18,.18,.09),"#493933",kind="metal")
        k.box(Q[::4]+UP*.26,(.143,.143,.068),"#bb8f4b",kind="metal")
    k.done("Lacquered outer rail")

def shelf_planting(c):
    # Colluvium on the cut, and stone fallen onto the thin strip outside the rail.
    r=np.random.default_rng(331)
    for j in (1,-1):
        n=480 if j>0 else 291
        p=r.uniform(0.,85.,n); p[(p>39.5)&(p<64.5)]*=.4
        w=r.uniform(.14,1.,n)
        A=shelf(j*(2.21+w*(2.24 if j>0 else .74)),p)
        size=r.uniform(.15,.95,n)**1.7*w*(3.49 if j>0 else 1.58)
        if j==1:
            A[:,2] += .81*w-.27
            size *= .67+ss(.14,.41,fbm2(p*.17,p*.16,2,73))*.91
        else: A[:,2] -= .31+.39*w
        stand("Fallen plates of shale",A,c,size=size,tilt=r.normal(0,.51,A.shape))
        p=r.uniform(.24,82.,3*n); p[(p>39.5)&(p<64.5)]*=.4
        w=r.uniform(.0,1.,len(p))
        A=shelf(j*(2.24+w*(1.48 if j>0 else .28)),p)
        A[:,2] += .64*w-.24 if j>0 else -.28
        grow("Low box",A,bushes,["#3e5a33","#4c6535","#69762e"],size=(.21,1.1 if j>0 else .6),seed=31+j)
    # Asymmetric groups growing back into the road cut.
    P=shelf(4.87,np.array([4.34,7.43,9.6,18.8,22.4,26.,26.7,31.,36.,12.,68.,74.,71.]))
    stand("Hardy pines",P-UP*.37,pines,r.uniform(1.72,2.62,len(P)),
          [.24,.27,.41,.19,.34,.36,.33,.23,.47,.53,.76,.88,.66],tip=C_("#455d3b"),root=C_("#0d1f18"))

# Rain-swollen brook below the trestles and the fall at its mouth.
def torrent():
    r = np.random.default_rng(82)
    y,v = np.meshgrid(np.linspace(-11.,120.,601),np.linspace(-1.,1.,125),indexing="ij")
    core = 10.71 + 2.35 * np.sin((y-2)*.16) + 4.1*ss(9,42,y) + 2.6*ss(-.5,-10.,y)
    x = core + (5.74-.79*np.cos(.24*y))*v
    dist = abs(x-core)
    z = ss(8,54,y)*4.4 + ss(15.,19.,y)*1.87 + ss(30.,35.,y)*1.2
    a = fbm2(x*.94,y*.61,3,18); b = fbm2(x*.52,y*.16,3,3)
    foam = ss(.06,.52,a*.42+b*.85+.15*ss(1.,6.,dist))
    Z = z + .27*a + .31*b -.46*ss(5.,8.,dist)
    river = water("Torrent","#143637",.83,.75,(.37,-2.46),.15,"#bbd2cd",glint=.26)
    skin("Fast water",np.stack([x,y,Z],-1),river,{"foam":foam},True)
    side = (dist*.083+1.27*b+.43*a) + ss(.59,1.,abs(v))**2*(2.4+.6*a)
    banks=np.stack([x,y,z-.83+side],-1)
    skin("Banks of the beck",banks,rock_cut,flip=True)
    for j in (0,-1):
        q=banks[:,j]
        dx=-1 if j==0 else 1
        T=q.copy()
        T[:,0] = edge(q[:,1])-1. if j==0 else np.interp(q[:,1],SHELF[:,1],SHELF[:,0])-3.5
        T[:,0] = q[:,0] + dx * np.maximum(1.,(T[:,0]-q[:,0])*dx)
        T[:,2] = q[:,2] + 1.68 + fbm2(T[:,0],T[:,1]*.38,3,j+2)*1.58
        v=np.linspace(0.,1.,18)[None,:,None]
        B=q[:,None]*(1-v)+T[:,None]*v
        B[:,:,2]+=np.sin(math.pi*v[0,:,0])*fbm2(B[:,:,0]*.63,B[:,:,1]*.68,4,101)*1.94
        skin("Scoured rock",B,rock_cut)
        skin("Edge of the brink",np.stack([T,T-UP*66],1),rock_cut)
        if j==-1:
            cliff("Buttresses below the spillway",T[:152,:2],-58.,lambda u:np.interp(u,np.linspace(0,1,152),T[:152,2])-.89,
                  rock_cut,260,80,321,1,(2.05,8.),(.85,3.94),(.61,14.),.58,prof=lambda u,v:4.7-1.8*v)
    skin("Mouth",np.stack([banks[0],banks[0]-UP*68],1),rock_cut)
    for at in [(13.1,-10.76,.12),(16.5,-10.8,.07)]:
        fall("Brimming over",at,-45.,4.15,out=(.24,-1),seed=int(at[0]),throw=7.3)
    veils("River mist",[((11.,9.,1.4),19.,4.9,.63),((14.,-13.,-2.4),19,14,.8)],
          bare("Cold spray",veil_("#749798","#9fc6c0",.095,1.2)),(0,-12))
    # Jointed stones rising out of aerated water.
    c=collection("Schist blocks")
    for i in range(5):
        V,F=ball_(8,10); V *= (1.+fbm3(*(V.T*2.4),3,i)[:,None]*.58)
        V[:,2] *= .75
        mesh("Broken schist",V,F,rock_cut,False,where=c)
    j = r.integers(0,len(x),370)
    P = np.column_stack([core[j,0]+r.uniform(-5.,5.,len(j)),y[j,0],z[j,0]-.39])
    stand("Boulders",P,c,size=r.uniform(.5,2.38,len(j)),tilt=r.normal(0,.45,P.shape))
    shelf_planting(c)

# Gold pooled in oiled silk. The flame and the light it casts wake on the same beat.
def message(t):
    p = where_(t)[0]; T = now(t)["time"]
    start = attr(t,"message","INSTANCER","Fac")
    w = (smooth(t,start,start+.29,T) + early(t,T)).min(1.)
    h = node(t,"ShaderNodeTexCoord","Object",True).split()[2]
    heart = (1.-smooth(t,0.,.17,(h-.221).abs())) * .58
    threads = noise(t,p,47.,3)
    fire = mix(t,heart+(threads-.5)*.27,C_("#ff770e"),C_("#ffce62"))
    return pbr(t,C_("#9f7849"),.61,threads*.0007,emit=fire*w*(5.2+.3*(T*6.+rnd(t)*31.).sin()))

def relay_lamps(points, turns, F):
    c=collection("Post lights")
    k=Works(781); a=np.arange(4)*math.pi*.5 + math.pi*.25
    foot=np.stack([.246*np.cos(a),.246*np.sin(a),0*a],-1)
    k.box((0,0,.227),(.326,.326,.351),"#ffad36",kind="lantern")
    for j in range(4):
        n=xy(j*math.pi/2)
        k.stamp(*ball_(4,4),n*.164+UP*.223,(.027,.111,.122),"#6f3813",yaw_to(n),kind="metal",soft=False)
    for z,w,h in ((.004,.41,.077),(.041,.36,.049),(.414,.36,.04),(.438,.51,.037)):
        k.box((0,0,z),(w,w,h),"#56352a",kind="lacquer")
    k.beam(foot,foot+UP*.41,.035,.035,"#2c1b15",kind="wood")
    for z in (.098,.347):
        k.beam(foot+UP*z,np.roll(foot,1,0)+UP*z,.012,.013,"#633819")
    roof = "#212222"
    for i in range(4):
        q = np.array([(0,0,.614),(.054,.054,.582),(.155,.155,.489),(.31,.31,.466)])
        R = np.stack([q*[-1,1,1],q*[0,1,1],q],1)
        R[2:,1,2]-=.052
        P = R @ Matrix.Rotation(i*math.pi/2,3,"Z")
        k.sheet(P,roof,kind="metal")
        k.path(P[:,-1],.013,"#77532e",m=7,kind="metal")
        k.beam(P[-1,:2],P[-1,1:],.028,.032,roof,kind="wood")
    k.turned([(0,.62),(.046,.625),(.056,.68),(.035,.705),(.0,.78)], (0,0,0),"#cb9048",12,kind="metal")
    o=k.done("The lamp at every turning",c)
    for slot in o.material_slots:
        if slot.material==SKINS["lantern"]: slot.material=material("Message in the paper",message)
    obj=stand("Pass it on",points,c,turns,1.)
    tag(obj,"message",np.array(F)/24.)

def crossing():
    # The arch sits between two stone shoes. The darker boards below seal the gaps at the crown.
    L=math.sqrt(2.)*11.; scale=.67; h=1.24
    deck, z = arch("Red crossing", L/scale, 3.25/scale, h/scale, "#bd2914",
                   bays=4, foot=8./scale, tall=1.33,seed=651)
    at=pt(10.28,4.96,.72); yaw=math.pi/4
    deck.location=at; deck.rotation_euler.z=yaw; deck.scale=(scale,)*3
    k=Works(77); X=np.linspace(-L*.5,L*.5,70)
    H = z(X/scale)*scale
    k.sheet(np.stack([np.column_stack([X,0*X+v,H-.097]) for v in (-1.67,1.67)],1),"#573727",kind="planks")
    # Pairs of gold-headed nails on each plank. Arrises rubbed pale on the inside of the rails.
    A=np.linspace(-L*.5,L*.5,int(L/scale/.42))
    for e in (-1,1):
        for v in (.74,1.26):
            Q=np.stack([A,0*A+e*v,z(A/scale)*scale+.034],-1)
            k.pole(Q-UP*.03,Q,.016,"#8f6f42",.014,8,kind="metal")
            k.blob(Q,(.031,.031,.012),"#946940",kind="metal")
        P=np.column_stack([X,0*X+1.625*e,H])
        for v,w,t,c in ((.943,.142,.059,"#341b12"),(.891,.124,.024,"#be9141"),(.21,.067,.067,"#aa1c0f"),(-.527,.31,.21,"#552e23")):
            k.beam(P[:-1]+UP*v,P[1:]+UP*v,w,t,c,kind="metal" if t==.024 else "lacquer")
        for x in np.linspace(-L/2,L/2,5):
            p = np.array([x,e*1.625,scale*z(x/scale)])
            for level in (.22,.84,1.09,1.15):
                k.pole(p+UP*level,p+UP*(level+.049),.143,"#ba8036",m=12,kind="metal")
            if abs(x)<L*.46:
                k.beam([p+UP*(-2.4)]*2,[p+UP*(-.6)+np.array((v,0,0)) for v in (-1.6,1.6)],.22,.29,"#652822")
    k.done("Copper work on the arch",at=at,yaw=yaw)
    points=[]; turns=[]; F=[]
    def relay(p,a,start,off):
        points.append(p); turns.append(a); F.append(start)
        if start<223:
            l=glowball("Leaping light",p+UP*.23+off*.19,0.,"#ff8e2b",.27).data
            for f,power in ((start,0.),(start+7,58.),(start+17,46.)):
                l.energy=power; l.keyframe_insert("energy",frame=float(f))
    for i,x in enumerate(np.linspace(-L/2,L/2,5)):
        for e in (-1,1):
            p = at + xy(yaw)*x + xy(yaw+math.pi/2)*1.625*e + UP*(1.243+z(x/scale)*scale)
            relay(p,yaw,152+9*i+e*1.4,xy(yaw-math.pi/2)*e)
    # The same lantern continues round the first headland and up the ledge.
    k=Works(26)
    for i,s in enumerate(np.arange(2.15,arc[-1],4.6)):
        v = 2.34 if i%4==1 else -2.13
        p=shelf(v,s); d=shelf(0.,s)-p; d/=np.linalg.norm(d)
        k.pole(p-UP*.21,p+UP*1.44,.118,"#9a341c",.095,9,kind="lacquer")
        k.turned([(0,-.12),(.24,-.12),(.24,.32),(.157,.4),(.0,.43)],p,"#686556",6,kind="stone")
        for q in (1.34,1.39): k.pole(p+UP*q,p+UP*(q+.042),.112,"#ac8041",m=9,kind="metal")
        relay(p+UP*1.46,yaw_to(d),195+i*2.78,d)
    k.done("Posts of the detour")
    relay_lamps(points,turns,F)

ranges_cold()
low_country()
ravine()
torrent()
crossing()
said("The river cleft",sum(len(o.data.polygons) for o in S.collection.objects if o.type=="MESH"),"faces so far")
