# Chess960 | squares four paces across; the pieces are built like stone towers.
def raked_(t):
    p = attr(t,"rake",out="Vector")
    x,y,g = p.split()
    seed = attr(t,"pebble",out="Fac")
    loc,_ = where_(t)
    q = noise(t,loc,3.6,5,.66)
    fine = noise(t,loc,41.,4,.71)
    furrow = ((p*(1.,1.,0.)).len()*47.+q*1.34).sin()
    broken = cellular(t,loc,20.,feature="DISTANCE_TO_EDGE")
    c = mix(t,q,C_("#cec7ab"),C_("#fffcdf"))*(.88+furrow*.055+.12*seed)
    moss = mix(t,q,C_("#112f17"),C_("#689125"))*(.75+fine*.6)
    color = mix(t,g,c*(.71+.29*smooth(t,.0,.12,broken)),moss)
    return pbr(t,color,.87,fine*.014+q*.043+broken*.021+furrow*.009*(1.-g),spec=.24)

def court():
    # A single masonry plinth with ashlar corners, a drainage seam and coping.
    k = Works(452)
    k.box((0,0,.36),(35.35,35.35,1.46),"#514b40",kind="stone")
    for x,y,i in square(17.68,27):
        d = RUN4[i]
        p = xyz(x,y,0)
        for j in range(4):
            q = p + UP*(.97-j*.49) + OUT4[i]*j*.093 + d*(j%2)*.62
            k.beam(q[:-1]+d*.007,q[1:]-d*.007,.4,.477,"#696b61",kind="stone")
        for u in np.linspace(.1,.9,4):
            m = (p[:-1]+p[1:])*.5 + UP*1.26-OUT4[i]*u
            k.beam(m-d*.669,m+d*.669,.237,.24,"#95876c",kind="stone")
        k.beam(p[0]+1.373*UP-OUT4[i]*.816,p[-1]+1.373*UP-OUT4[i]*.816,.096,.062,brass_lake,kind="metal")
        for j in (0,26): k.box(p[j]+UP*.35,(1,1,2.),"#746f60",kind="stone")
    k.done("Checkered court",at=(*chess,0.),yaw=angle)
    # Moss rises through the mortar. The rake ran in rings around the stones.
    n = 21 if quick else 39
    x,y = np.meshgrid(np.linspace(-2.097,2.097,n),np.linspace(-2.097,2.097,n))
    i,j = np.indices((8,8)).reshape(2,64,1,1)
    a,b = x+(i-3.5)*4.2,y+(j-3.5)*4.2
    g = (i+j)%2
    h = fbm2(a*1.8,b*1.8,3,49)
    edge = ss(2.11,1.89,np.maximum(np.abs(x),np.abs(y)))
    Z = 1.295+.07*edge+.011*h+g*edge*(.064+.128*h)
    Q = xyz(a,b,Z)
    F = grid(n,n)[:,::-1][None]+(np.arange(64)*n*n)[:,None,None]
    T = xyz(x,y,g)
    o = mesh("Sixty-four gardens",Q.reshape(-1,3),F.reshape(-1,4),material("Granite gravel and moss",raked_),
             attrs={"rake":T.reshape(-1,3),"pebble":np.repeat(k.r.random(64),n*n)})
    o.location, o.rotation_euler.z = (*chess,0.),angle
court()

# Dark volcanic stone and pale tuff, with copper repairs in the stress rings.
def tuff_(t):
    p,z = where_(t)
    col = attr(t,"tint")
    grain = noise(t,p,1.23,6,.7)
    fleck = noise(t,p,28.,5,.74)
    coarse = noise(t,p*(1.,1.,.24),1.3,4,.6)
    crack = 1.-smooth(t,.0,.019,cellular(t,p+vec(t,coarse,grain,fleck)*.285,.78,"DISTANCE_TO_EDGE"))
    line = smooth(t,.44,.6,grain)*crack
    damp = smooth(t,.48,.74,grain*.36+coarse*.24+fleck*.32+z.abs()*.185)
    c = col*(.63+coarse*.46+grain*.37)*(1.-line*.59)
    c = mix(t,damp*.66,c,mix(t,fleck,C_("#243d21"),C_("#9eaa50")))
    return pbr(t,c,.57+grain*.35,grain*.044+fleck*.012-line*.028,damp*.03,spec=.33)
tuff = material("Incised tuff",tuff_)

def monument(kind,dark):
    k = Works(820+int(dark))
    t = "#182321" if dark else "#f5f1db"
    gilt = "#d79c30" if dark else "#ba812c"
    h = dict(king=7.45,queen=7.12,pawn=4.46,rook=5.4)[kind]
    r = dict(king=1.,queen=.93,pawn=.78,rook=1.)[kind]
    def carve(prof):
        k.turned([(a*r,z) for a,z in prof],(0,0,0),t,56,kind="stone")
    def band(z,s,w=.05):
        k.turned([(s*r,z-w),((s+.06)*r,z-w*.7),((s+.06)*r,z+w*.7),(s*r,z+w)],
                 (0,0,0),gilt,44,kind="metal")
    # Plinth, torus, bell, fillet and gorge.
    carve([(0,-.061),(1.81,-.061),(1.84,.031),(1.84,.24),(1.76,.32),
           (1.72,.33),(1.71,.39),(1.74,.44),(1.74,.67),(1.68,.7),
           (1.62,.72),(1.58,.82),(1.65,.94),(1.66,1.048),(1.59,1.21),
           (1.41,1.35),(1.24,1.39),(1.23,1.44)])
    band(.46,1.73,.088)
    band(.733,1.617,.026)
    a = np.arange(26)*2*pi/26
    k.blob(xyz(cos(a)*1.75*r,sin(a)*1.75*r,.604),.079,gilt,kind="metal")
    if kind=="rook":
        carve([(1.24,1.4),(1.18,1.71),(1.016,h-1.35),(1.06,h-.29),(1.44,h),
               (1.46,h+.18),(1.5,h+.21),(1.51,h+.87),(0,h+.87)])
        band(h+.21,1.488,.086)
        for a0 in np.arange(7)*2*pi/7:
            a = np.linspace(a0-.289,a0+.289,9)+.12
            P = np.stack([xyz(r*cos(a),r*sin(a),h+z) for r,z in
                          [(1.5,.83),(1.5,1.66),(1.466,1.72),(1.,1.72),(1.,.83)]])
            k.sheet(P,t,kind="stone")
            for j in (0,-1): k.sheet([[P[0,j],P[4,j]],[P[1,j],P[3,j]]],t,kind="stone",soft=False)
    else:
        u = np.linspace(0,1,19)
        shaft = 1.237-.654*(1-(1-u)**3.1)+u**6*.19
        carve(list(zip(shaft,1.43+(h-1.79)*u))+[(.81,h-.33),(1.08,h-.247),(1.11,h-.106),
              (1.26,h-.06),(1.31,h+.1),(1.17,h+.225),(.85,h+.28),(.83,h+.48)])
        band(h-.186,1.079,.042)
        band(h+.331,.86,.074)
        if kind=="king":
            carve([(.79,h+.41),(.97,h+.53),(1.28,h+1.33),(1.28,h+1.6),
                   (1.075,h+1.8),(.695,h+1.91),(.447,h+1.93),(0,h+2.11)])
            band(h+1.42,1.28,.087)
            k.box((0,0,h+2.789),(.482,.42,1.85),t,kind="stone")
            k.box((0,0,h+2.968),(1.52,.435,.49),t,kind="stone")
            k.blob([(0,-.245,h+2.96),(0,.245,h+2.96)],(.314,.087,.314),gilt,kind="metal")
        elif kind=="queen":
            a = np.linspace(0,2*pi,145)
            flutes = (.5+.5*cos(9*a))**2
            k.sheet(np.stack([xyz(r*s*cos(a),r*s*sin(a),h+z) for s,z in
                              [(.842,.433),(1.,1.24),(1.35,2.115),(1.4+.143*flutes,2.246+.51*flutes),
                               (1.25+.133*flutes,2.246+.51*flutes),(.954,1.94),(0,2.48)]]),t,kind="stone")
            band(h+1.3,1.038,.075)
            a = np.arange(9)*2*pi/9
            k.blob(xyz(1.4*r*cos(a),1.4*r*sin(a),h+2.811),.29,gilt,kind="metal")
            k.blob((0,0,h+2.39),.97,t,kind="stone")
            k.blob((0,0,h+2.975),.377,gilt,kind="metal")
        else:
            a = np.linspace(-1.04,pi/2,30)
            carve([(1.336*cos(q),h+1.575+1.157*sin(q)) for q in a])
    o = k.done(("Basalt " if dark else "Limestone ")+kind)
    for s in o.material_slots:
        if s.material==SKINS["stone"]: s.material=tuff
    return o

def endgame():
    pieces = {}
    for i,j,name,dark in [(0,3,"rook",0),(2,2,"king",0),(1,6,"pawn",1),(3,0,"pawn",0),
                          (5,3,"queen",1),(6,6,"king",1),(7,2,"pawn",0),(6,1,"rook",1),
                          (5,5,"pawn",1)]:
        p = np.array((*chess,1.361))+4.2*((i-3.5)*axis2(angle)+(j-3.5)*axis2(angle+pi/2))
        key = (name,dark)
        if key in pieces: copy(pieces[key],p,angle)
        else:
            o = pieces[key] = monument(name,dark)
            o.location,o.rotation_euler.z = p,angle
    k = Works(86)
    for i in (-1,1):
        for j in (-1,1):
            at = np.array((*chess,1.36))+17.3*(i*axis2(angle)+j*axis2(angle+pi/2))
            toro(k,at,.706,5.5)
            glowball("The four corners",at+1.27*UP,33,"#ffa953",.23)
    k.done("Corners of the board")
endgame()

# Iris | Yatsuhashi: just eight huge cedar boards, cut to share each angled joint.
yatsu = np.array([(-45,87),(-45,91),(-37.5,93.83),(-39,96.7),(-49.2,98.84),
                  (-48.67,102.38),(-36.4,105.13),(-37.32,108.5),(-40,112)])
def eight_planks():
    k = Works(419)
    P = xyz(*yatsu.T,6.08)
    dirs = np.diff(P,axis=0)
    dirs /= np.linalg.norm(dirs,axis=1)[:,None]
    D = np.cross(dirs,UP)
    m = (D[1:]+D[:-1])*.855/(1.+(D[1:]*D[:-1]).sum(1)[:,None])
    mitre = np.vstack([D[0]*.855,m,D[-1]*.855])
    for j,(a,b) in enumerate(zip(P,P[1:])):
        c = np.array([a-mitre[j],b-mitre[j+1],b+mitre[j+1],a+mitre[j]])
        q = np.array([dirs[j],D[j],UP])
        V = np.vstack([c-UP*.24,c])
        V[[0,3,4,7]] += .016*dirs[j]
        V[[1,2,5,6]] -= .016*dirs[j]
        faces = np.array([(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)])
        k._add(V[None],faces,"#c28040",kind="wood",loc=(V-(a+b)/2)@q.T)
        N = np.array([a+.48*dirs[j],b-.48*dirs[j]])
        for s in (-1,1):
            Q = N+D[j]*.284*s
            k.pole(Q-.04*UP,Q+.009*UP,.041,IRON,m=8)
            k.pole(Q+.009*UP,Q+.016*UP,.041,IRON,.001,8)
        if np.linalg.norm(a-b)>5:
            p = (a+b)/2
            k.beam(p-D[j]*1.01-.34*UP,p+D[j]*1.01-.34*UP,.225,.25,OLD)
            for s in (-1,1):
                q = p+D[j]*.61*s
                k.pole(q-2.3*UP,q-.32*UP,.147,inkwood,m=9)
    for p,t in zip(P,mitre):
        k.beam(p-t*1.12-.34*UP,p+t*1.12-.34*UP,.33,.27,OLD)
        for s in (-1,1):
            q = p+t*.88*s
            k.pole(q-UP*2.5,q-UP*.39,.148,inkwood,m=12)
    for j in (2,4,6,8):
        p = P[j]+mitre[j]*1.16
        k.box(p-.53*UP,(.41,.41,1.061),inkwood)
        add(k,"andon",p,yaw=.4,size=.94)
        glowball("Path lights",p+.43*UP,23,"#ffad57",.16)
    k.done("Eight planks")
eight_planks()
