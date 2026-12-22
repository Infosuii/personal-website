# Flags are small enough to pass under the tie beam. All open towards the same wind.
carmine, cream, indigo = "#eb3518", "#fff0c1", "#14303c"
flags = [material("Chrysanthemum", crest_(g, a, n, a, .16, size=.34, tall=1.94))
         for g,a,n in [(carmine,cream,8),(cream,carmine,6),(indigo,"#ffb63e",5)]]
def flag(k, p, w, h, index, seed, yaw=0.):
    p = np.asarray(p,float)
    d = axis2(yaw_to(WIND)-yaw)
    k.pole(p,p+UP*(h+.25),.037*w,BAMB,.024*w,7)
    tip = p + UP*h
    k.pole(tip-d*.095*w,tip+d*w*1.04,.027*w,OLD,m=7)
    k.blob(tip+UP*.25,.126*w,brass_lake,kind="metal")
    v,u = np.meshgrid(np.linspace(0,1,21),np.linspace(.036,1,13),indexing="ij")
    P = tip + d*(w*u+.27*w*v**2)[...,None] - UP*(h*.85*v)[...,None]
    P += np.cross(UP,d)*(.09*w*v*sin(u*5+v*4+seed))[...,None]
    return cloth("Silk ballot",P,v*(.24+.76*u),flags[index],.21*w,.81,3.6,seed=seed)
brass_lake = "#da9e35"

# The vermilion gate: a deep foundation, tide marks and four storm props.
gatebase = np.array([-11.8,142.,0.])
def gate_lacquer(t):
    p,z = where_(t)
    h = p.split()[2]
    grain = noise(t,p*(3.,3.,.24),2.4,6,.66)
    red = mix(t, smooth(t,.24,.73,grain),C_("#ba1a0b"),C_("#fb4a0d"))
    age = smooth(t,.585,.68,noise(t,p,.8,5,.67))*.68
    c = mix(t,age,red,C_("#845126"))
    c = mix(t,smooth(t,.5,2.3,h+.58*grain),C_("#301e1b"),c)
    return pbr(t,c,.39+grain*.23,grain*.013,coat=.16,spec=.48,emit=c*.235)

def red_gate():
    o = torii("The narrows",21.,21.5,carmine,seed=32)
    o.location = gatebase
    # Restrict the cinnabar finish to the kit's red, keeping tarred shoes and cap.
    m = material("Cinnabar and cedar",gate_lacquer)
    for slot in o.material_slots:
        if slot.material == SKINS["lacquer"]:
            t = m.node_tree
            original = next(n for n in t.nodes if n.type=="BSDF_PRINCIPLED")
            tint = attr(t,"tint")
            red = smooth(t,.06,.37,tint.split()[0])
            for key in ("Base Color","Emission Color"):
                link = E(t, original.inputs[key].links[0].from_socket,True)
                put(t,original.inputs[key],mix(t,red,tint*.47,link))
            slot.material = m
            break
    k = Works(15)
    k.even = True
    steel = "#252125"
    for s in (-1,1):
        A = np.array([11.27*s,0.,0.])
        k.turned([(1.92,-3),(1.92,.08),(1.78,.23),(1.5,.24),(1.5,.39),(0,.42)],A,"#555049",24,kind="stone")
        for z in (1.54,1.83,14.5,16.99,19.0):
            r = 1.20 if z<2 else .89
            at = (s*(11.23-.036*z),0,z)
            k.turned([(r,0),(r+.05,.025),(r+.04,.111),(r,.156)],at,brass_lake,32,kind="metal")
        for u in (-1,1):
            B = A+(0,3.65*u,0)
            k.pole(B-3*UP,B+6.88*UP,.55,carmine,.43,24)
            k.pole(B-1*UP,B+1.31*UP,.61,steel,.59,24)
            k.turned([(.5,0),(.54,.11),(.52,.24),(0,.41)],B+6.83*UP,steel,20,kind="metal")
            k.beam(B+UP*3.95,A+UP*9.3,.34,.46,carmine)
            k.beam(B+UP*5.84,A+UP*5.84,.51,.67,carmine)
            ring(k,B+1.26*UP,.595,.04,brass_lake,20,"metal")
        for i in (-1,1):
            p = np.array([10.72*s,.55*i,15.6])
            k.box(p,(1.51,.12,1.31),steel,kind="metal")
            k.blob(p+np.array([0,.07*i,0]),(.79,.15,.79),brass_lake,kind="metal")
    # Plait, rice tassels, and paper folded by the same hands as the wishes.
    p = sag((-10.86,-.87,15.),(10.86,-.87,15.),1.89,181)
    for a in (0,2*pi/3,4*pi/3):
        phase = np.linspace(0,41*pi,len(p))+a
        k.tube(p+xyz(0,cos(phase)*.087,sin(phase)*.087),.099,"#d29c4d",7,kind="rope")
    for i in range(12,175,13):
        a = p[i]
        if i%2:
            k.turned([(.19,-.06),(.17,-.31),(.35,-1.32),(.31,-1.47),(.05,-1.47)],a,"#dda345",16,kind="straw")
            ring(k,a-.37*UP,.18,.045,RED,14,"rope")
        else:
            q = a+xyz([0,.2,.14,.5,.48,.91],[-.1,-.13,-.26,-.23,-.36,-.32],[0,-.4,-.54,-.74,-.91,-1.55])
            k.sheet(np.stack([q-right*.19,q+right*.19],1),cream,.12,False,"paper")
    k.done("Footings and sacred rope",at=gatebase)
    # A pair of lantern barges made fast at the gate.
    for s in (-1,1):
        x,y,z = gatebase + (16.3*s,-.8,0)
        k = Works(50+s)
        k.box((x,y,.16),(2.55,3.98,.3),OLD,kind="planks")
        for j in (-1,1):
            k.pole((x+j*.94,y,-3),(x+j*.94,y,.68),.13,OLD)
        toro(k,(x,y,.31),1.26,10)
        k.done("Light on the shoals")
        glowball("Sidelight",(x,y,2.52),144,"#ffa140",.36)
red_gate()

# Fish are weighed on a portable steelyard, not on a market counter.
def scale_bar(k,c):
    k.box(c+UP*.12,(1.02,.67,.24),"#764125",kind="wood")
    for s in (-1,1):
        k.beam(c+(0,s*.24,.24),c+(0,0,1.43),.069,.065,OLD)
        k.box(c+(s*.424,0,.124),(.062,.681,.25),IRON,kind="metal")
    k.pole(c+(0,-.15,1.43),c+(0,.15,1.43),.055,brass_lake,m=12,kind="metal")
    k.beam(c+(-.66,-.158,1.26),c+(.92,-.158,1.47),.05,.063,brass_lake,kind="metal")
    k.path([c+(0,-.158,1.43),c+(0,-.158,1.35)],.016,IRON,kind="metal")
    for s,z in [(-1,1.28),(1,1.436)]:
        t = c+(.57*s,-.158,z)
        q = t-.59*UP
        for a in np.arange(3)*2*pi/3:
            k.path([t,q+axis2(a)*.252],.0061,IRON,4,kind="metal")
        k.turned([(0,-.075),(.18,-.06),(.26,0),(.259,.014),(.18,-.044),(0,-.062)],q,brass_lake,19,kind="metal")
        if s<0: add(k,"bream",q,.09,1.13,roll=1.25)
        else:
            for x in (-.083,.07):
                k.turned([(.062,0),(.058,.105),(.024,.133),(0,.135)],q+(x,0,-.05),IRON,10,kind="metal")
    r = np.arange(12)
    k.box(c+xyz(.04+.066*r,-.186,1.348+.0088*r),(.011,.008,.041),cream,kind="paper")

def fish_pier():
    k = Works(782)
    x,y,z = -43.,65.,.94
    u = np.arange(-4.8,4.87,.26)
    C = xyz(x+u,y,z-.07)
    k.beam(C-(0,2.05,0),C+xyz(0,k.r.uniform(2,2.1,len(u)),0),.249,.14,"#a6784c")
    A = np.array([(x+a,y+b,0.) for b in (-1.81,1.81) for a in (-4.55,-1.15,2.07,4.44)])
    k.pole(A-UP*3,A+UP*k.r.uniform(1.2,1.59,(len(A),1)),.175,OLD,.152,12)
    for a in A:
        for t in (.69,1.08,1.12): ring(k,a+UP*t,.169,.024,ROPE,14)
    for i in (-1,0,1):
        k.beam((x-4.81,y+i*1.8,z-.31),(x+4.93,y+i*1.8,z-.31),.22,.36,OLD)
    c = np.array([x,y,z])
    scale_bar(k,c+(.62,-.81,0))
    for i,(name,a,b,s) in enumerate([
        ("net",2.7,.48,1.14),("fishtray",1.47,-.55,.94),("coil",3.65,-.76,1.23),
        ("creel",1.45,1,.92),("rod",3.46,1.16,1.06),("fishpail",2.29,-.77,1.23),
        ("bucket",1.95,1.16,.99),("fishtray",-.44,-.69,1.04),("fishrack",-2.65,-1.2,1.08),
        ("fishtrap",-.9,.69,1.1),("net",-2.24,1,1.13),("crate",-3.84,.44,.95)]):
        add(k,name,c+(a,b,0),k.r.uniform(-.2,.21),s,i%2)
    k.done("Fisher's scales, the last catch, and a leaking net")
    for j,(x,y,yaw) in enumerate([(-35.8,71.4,-.31),(-30.9,64.,.02),(-33,57.9,.27)]):
        o = sampan("Dawn catch %d"%j,51+j)
        o.location, o.rotation_euler.z = (x,y,0),yaw
        rig = Works(93+j)
        rig.pole((-2.35,0,.27),(-2.35,0,3.42),.045,OLD,.031,9)
        rig.pole((-2.45,0,3.3),(-1.69,0,3.3),.042,BAMB,m=7)
        add(rig,"lamp_plain",(-1.79,0,3.27),0.,1.38)
        rig.done("Fishing lights").parent = o
        glowball("Orange in the pond",(-1.79,0,2.83),52,"#ffa542",.24).parent = o
fish_pier()

# A string of votes passing through the lake. One of them crosses the camera's path.
def procession():
    fleet = [
        (-25,122,.34),(-19.1,124.3,.23),(-12.9,126,.42),(-7.4,129,.78),
        (-5.9,135.2,1.67),(-6.5,142,1.71),(-8,148.9,2.08),(-12,154.2,2.29),
        (-18,158.6,2.67),(-19,135.,1.26),(-17.5,141,1.37),(-17,148,1.51)]
    for j,(x,y,yaw) in enumerate(fleet):
        boat = sampan("Ballot %d"%j,88+j)
        boat.scale = (.72,)*3
        boat.location,boat.rotation_euler.z = (x,y,0),yaw
        w = Works(350+j)
        sail = flag(w,(-.24,0,.2),1.72,4.61,j%2,j,yaw)
        sail.parent = boat
        w.done("Pennon").parent = boat
    ferry = yakata("Southbound",L=13.6,seed=199)
    ferry.scale = (.78,)*3
    for f,x in [(1,3.8),(240,9.),(480,15.8)]:
        ferry.location = (x,136.4-.46*x,0)
        ferry.keyframe_insert("location",frame=f)
    ferry.rotation_euler.z = -.432
procession()
