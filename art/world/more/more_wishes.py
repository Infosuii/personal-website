# The spar and the paper share a tilted plane. A wish turns about its eyelet;
# the exported quadrilateral is the undeformed sheet at the middle of the hold.
from mathutils import Matrix

hemp, silk, brass = "#ad803c", "#cb2711", "#d5a145"
poleD = 3.68
def perch(x,h,d=0.):
    return eye + np.asarray(x)[...,None]*right + np.asarray(h)[...,None]*high + (poleD+np.asarray(d))[...,None]*ahead
X0, X1 = .665, 3.285
def ropepoint(x):
    v = (x-X0)/(X1-X0)
    return perch(x,1.545+.11*v-.062*4*v*(1-v),.034*sin(v*6))

# An ageing cane: a swollen lip before each joint, bleached sheaths and a hollow end.
def cane(k, line, R, tint, seed):
    r = np.random.default_rng(seed)
    L = np.linalg.norm(np.diff(line,axis=0),axis=1)
    u = np.r_[0, L.cumsum()]
    joints = np.arange(.16,u[-1],.39)+r.normal(0,.016,len(np.arange(.16,u[-1],.39)))
    def get(s): return xyz(*[np.interp(s,u,p) for p in line.T])
    k.tube(line, R, tint, 26, .055, seed=seed, kind="bamboo")
    for j in joints:
        at = get(j+np.array([-.028,-.014,-.006,.004,.009,.017,.024]))
        k.tube(at,R*np.array([.99,1.06,1.04,1.115,1.12,1.05,1]),tint,24,kind="bamboo")
        k.tube(at[3:5],R*1.14,"#d2b56f",22,kind="straw")
        k.tube(at[1:3],R*1.083,"#382d14",22,kind="bark")
    for p,d in [(line[0],line[1]-line[0]),(line[-1],line[-2]-line[-1])]:
        d = d/np.linalg.norm(d)
        ring_ = p+xyz([.01,-.002,.0,.016],0,0)[:,:1]*d
        k.tube(ring_,R*np.array([1,1,.754,.73]),"#b9954f",24,kind="straw")
        k.pole(p+d*.01,p+d*.08,R*.745,"#241b0e",0,24,kind="wood")

# Three laid strands, each twisted from two thinner ropes. Lint breaks the silhouette.
def plait(k):
    t = np.linspace(0,1,430 if quick else 712)
    P = ropepoint(X0+(X1-X0)*t)
    k.tube(P,.024,hemp,12,kind="rope")
    for i,tone in enumerate(["#be964d","#997333","#e1b875"]):
        a = t*2*pi*14+i*2*pi/3
        normal = ahead*cos(a[:,None])+high*sin(a[:,None])
        tangent = high*cos(a[:,None])-ahead*sin(a[:,None])
        c = P+.0135*normal
        k.tube(c,.0155,tone,9,kind="rope")
        for q in (-1,1):
            b = t*2*pi*44+i
            k.tube(c+q*.0098*(normal*cos(b[:,None])+tangent*sin(b[:,None])),.0082,tone,6,kind="rope")
        n = 200 if quick else 780
        idx = k.r.integers(0,len(c),n)
        a = c[idx]+.0165*normal[idx]
        k.pole(a,a+k.r.normal(0,(.024,.009,.012),(n,3)),.00083,tone,.00016,3,kind="straw")
def bind(k,p,d,r,w,n,tint):
    d = d/np.linalg.norm(d)
    b = np.cross(d,ahead)
    b /= np.linalg.norm(b)
    a = np.cross(d,b)
    s = np.linspace(0,n,20*n+1)
    q = p + d*(s[:,None]-n*.5)*w*1.79
    k.tube(q+(a*cos(s[:,None]*2*pi)+b*sin(s[:,None]*2*pi))*r, w, tint, 7, kind="rope")
def frame_():
    k = Works(120)
    x = np.linspace(.36,3.86,129)
    def h(s): return 2.07+.03*s+.03*cos(1.7*s)
    cane(k,perch(x,h(x),.064),.066,"#968034",30)
    # A stout fork at the anchored end and a stay led up into the canopy.
    a = perch(3.42,h(3.42),.217)
    cane(k, a+np.linspace(-5.1,2.7,155)[:,None]*(high+.013*right),.101,"#718236",14)
    bind(k,a-high*.184,high,.106,.012,7,hemp)
    b = perch(X0,h(X0),.064)
    k.tube(np.array([b,b+.31*high+.06*right,b+2.6*high+2.76*right+ahead]),.016,"#83652e",8,kind="rope")
    for x in (X0,X1):
        p = perch(x,h(x),.064)
        bind(k,p,right,.074,.011,7,hemp)
        k.path([p-ahead*.073,ropepoint(x),p+ahead*.084],.032,hemp,9)
        bind(k,ropepoint(x),right,.046,.008,4,"#6e452b")
        d = high*.126
        for i in range(5): k.tube(bend([p+right*.105+d, p-ahead*(.1+.004*i), p-right*.1-d],16),.0065,hemp,5,kind="rope")
    plait(k)
    k.done("Spar | eleven winters")
frame_()

# Fibrous kozo paper. No glyphs or printed border; leave the ink to the page.
def mulberry(t, dye="#fffbdf"):
    uv = node(t,"ShaderNodeUVMap",0,True)
    u,v,_ = uv.split()
    a = uv*(1.,6.25,1.) + rnd(t)*vec(t,1.,3.,.3)
    cloud = noise(t,a,1.55,5,.69)
    shred = noise(t,a*(7.5,.57,1.),11.,5,.64)
    dust = noise(t,a,99.,3,.63)
    flex = (1-v)*.22 + .15*(1-(u*3.14).sin())
    c = mix(t, (flex+.46*cloud+.14*shred+.12*rnd(t)).sat(), C_(dye), C_("#efbf78"))
    # flecks of leaf gold beaten into the sheet, thicker at both ends
    leaf = smooth(t,.6,.64,noise(t,uv*(9.,46.,1.)+rnd(t)*37.,1.,3,.7))*smooth(t,.3,.02,v.min(1.-v))
    c = mix(t,leaf*.85,c,C_("#e8b23c"))
    fibre = (shred-.5)*.21+(dust-.5)*.21+(cloud-.5)*.18
    c = c*(.98+fibre)
    return surface(t,c,.84,shred*.5+dust,.32,.00084,.18,.32,c*(.51+fibre), (1.14,1.,.84))
DYES = ["#fffdf0","#fff3dc","#ffe6e2","#eaf6df","#e4eefb","#fff1c4","#f1e6fb","#fff8ea","#e2f4ee"]
washi = [material("Kozo %d"%i, lambda t, c=c: mulberry(t,c)) for i,c in enumerate(DYES)]

# The weights keep the long strips flat. A cut bell, two beads and a comb of silk.
def pendant(k, p, i):
    tone = silk if i else "#dfb758"
    def wood(prof,c): k.turned(prof,p,c,18,kind="metal")
    k.path([p+.12*UP,p-.083*UP],.0045,tone,6,kind="rope")
    k.blob(p+.035*UP,(.042,.042,.044),"#7d2314",kind="lacquer")
    if i in (0,3,6):
        wood([(.005,.015),(.027,.009),(.036,-.01),(.035,-.031),(.026,-.04),
              (.027,-.053),(.042,-.069),(.042,-.073),(.036,-.073),(.029,-.052)], brass)
        k.blob(p-.078*UP,.021,"#45311f",kind="metal")
        ring(k,p-.022*UP,.036,.003,brass,22,"metal")
    else:
        wood([(.005,.016),(.018,.012),(.018,-.031),(.022,-.034),(.022,-.038),(.004,-.04)],brass)
        k.blob(p-.053*UP,(.025,.025,.032),tone,kind="cloth")
    n = 29
    a = np.linspace(0,2*pi,n)
    L = k.r.uniform(.07,.128,n)+.02*(i%3)
    A = p-.081*UP + xyz(.008*cos(a),.008*sin(a),0)
    B = p-.12*UP + xyz(.015+.013*cos(a),.014*sin(a),0)
    C = p-.146*UP + xyz(.032+.024*cos(a),-.014+.019*sin(a),-.63*L)
    k.pole(A,B,.0023,tone,m=4,kind="cloth")
    k.pole(B,C,.0026,tone,.0011,4,kind="cloth")
    bind(k,p-.091*UP,UP,.012,.0034,3,brass)

def wish(i):
    k = Works(27+i)
    x = .917 + .2717*i
    lash = ropepoint(x)
    # Cords alternate between a stopper and a small hitch in red silk.
    L = [.122,.131,.117,.128,.115,.124,.12,.13,.137][i]
    pivot = lash-high*L
    bind(k,lash,right,.034,.0042,4,silk)
    for s in (-1,1):
        q = right*.012*s
        k.tube(bend([lash+q-.047*ahead,lash+q-.04*high-.02*ahead,
                     lash-.05*high,pivot+q+ahead*.015,pivot-.003*ahead],24),.0048,silk,6,kind="rope")
    k.blob(lash-high*.047,(.033,.033,.055),brass,kind="metal")
    bind(k,lash-high*.078,high,.009,.0037,4,silk)
    k.done("Knot %d"%i)
    name = "strip%d"%i
    twist = -.033*i+.028*sin(i*3.17)
    w = .206/(cos(twist)-x/poleD*sin(twist))
    length = 1.6 + .02*cos(i*3.4)
    # Deckled edges and a shallow curl casting a thread of shadow along each lip.
    n,m = 101,23
    u,v = np.meshgrid(np.linspace(-1,1,m),np.linspace(0,1,n))
    X = u*w*.5+.037*v+.0027*k.r.normal(size=u.shape)*u**12
    Y = -.015*(1-u*u)+.012*sin(10*v+i)*(.35+u*u)+.013*u*v
    Z = .051-length*v + .0026*k.r.normal(size=v.shape)*(2*v-1)**18
    P = xyz(X,Y,Z)
    paper = cloth(name,P,v**1.3*(1-.76*v**3),washi[i],.019,.59,1.84,seed=i)
    # Keep the hardware with the sheet, not with the rope.
    wgt = Works(374+i)
    for y,z,dx in [(-.021,0,0),(-.027,.091-length,.037)]:
        ring(wgt,(dx,y,z),.017,.0048,brass,22,"metal",yaw=pi/2,tilt=pi/2)
        wgt.blob((dx,y,z),(.024,.033,.024),"#5b351f",kind="rope")
    p = np.array([.037,-.026,-length-.027])
    pendant(wgt,p,i)
    weight = wgt.done("Plummet %d"%i)
    pin = bpy.data.objects.new("Hinge %d"%i,None)
    S.collection.objects.link(pin)
    pin.location = pivot
    R = Matrix((right,ahead,high)).transposed() @ Matrix.Rotation(twist,3,"Z")
    pin.rotation_euler = R.to_euler()
    for ob in (paper,weight): ob.parent = pin
    # A wave travels along the braid. Zero the motion at the registration frame.
    for j,(speed,amp) in enumerate([(1.77,.014),(1.37,.008),(2.34,.042)]):
        phi = i*.52+j*.88
        d = pin.driver_add("delta_rotation_euler",j).driver
        d.expression = f"{amp}*(sin(frame/24*{speed}-{phi})-({sin(10*speed-phi)}))"
    corners[name] = [(pivot+np.array(R)@P[a,b]).round(5).tolist()
                     for a,b in ((0,0),(0,-1),(-1,-1),(-1,0))]
for i in range(9): wish(i)
