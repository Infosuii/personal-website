# The south wall of the store of books has been slid away for the airing.
library = np.array([-45.,130.,10.8])
inkwood, hinoki, goldtrim = "#432416", "#a86a33", "#ba8636"

# A thread-bound volume. The line of stitching runs beside the folded edge.
def volumes():
    c = collection("Stitched volumes")
    for i,t in enumerate(["#194354","#69271f","#264040","#847045","#1d3f67","#526045"]):
        k = Works(31+i)
        k.box((0,0,.038),(.46,.301,.061),"#eacb90",kind="paper")
        k.box([(0,0,z) for z in (.005,.071)],(.477,.31,.01),t,kind="cloth")
        k.box((.144,.053,.079),(.063,.159,.004),cream,kind="paper")
        for x in (-.181,-.057,.057,.181):
            k.path([(x,-.108,.075),(x,-.156,.077),(x,-.157,.002),(x,-.12,.005)],.0045,cream,4,kind="rope")
        k.pole((-.183,-.107,.075),(.183,-.107,.075),.0038,cream,m=4,kind="rope")
        k.done("Bound in indigo %d"%i,c)
    return c
bindings = volumes()

# Two hanging scrolls touch the air. Ink mountains recede into raw silk.
def ink_(t):
    u,v,_ = node(t,"ShaderNodeUVMap",0,True).split()
    p = vec(t,u,v*2.6,0.)
    deck = noise(t,p,21.,5,.72)
    c = mix(t,deck,C_("#723c23"),C_("#b08138"))
    a = smooth(t,.09,.095,u.min(1.-u))*smooth(t,.14,.146,v.min(1.-v))
    d = ((u-.64)**2+((v-.74)*2.6)**2)**.5
    paper = mix(t,smooth(t,.105,.109,d),C_(carmine),C_("#f0e7c6"))
    for j,tone in enumerate(["#879995","#4d6b65","#1a3332"]):
        h = noise(t,vec(t,u*1.8,.0,float(j)*7.),1.,5,.68)*.56+.31-j*.112
        paper = mix(t,smooth(t,.0,.031,h-v+(deck-.5)*.03),paper,C_(tone))
    dye = mix(t,a,c,paper)*(.82+deck*.35)
    return surface(t,dye,.8,deck,.18,.0009,.16,.25,dye*.19)

def archive():
    k = Works(77)
    # Plinth and cedar veranda. Long sills sit on dressed granite blocks.
    x = np.arange(-9,10,3.)
    for y in (-6.44,-4.35,0,4.35,6.44):
        A = xyz(x,y,0)
        k.box(A,(.86,.78,.65),"#7a7c6b",kind="stone")
        k.box(A+UP*.62,(.45,.39,.82),inkwood,kind="wood")
        k.beam((-10.4,y,.98),(10.4,y,.98),.38,.46,inkwood)
    for q in np.linspace(-10.32,10.32,21):
        k.beam((q,-7.,1.06),(q,7.,1.06),.168,.26,hinoki)
    Y = np.linspace(-6.84,6.84,52)
    k.beam(xyz(-10.45,Y,1.24),xyz(10.45,Y,1.24),.255,.101,"#965e33")
    stairs(k,[(0,-9.52,.02),(0,-6.9,1.3)],4.6,hinoki)
    for s in (-1,1):
        for y in (-6.51,6.51):
            x_ = s*np.linspace(2.64,10.13,6)
            A = xyz(x_,y,1.16)
            k.box(A+UP*.54,(.116,.116,1.08),inkwood)
            k.beam(A[0]+UP*.96,A[-1]+UP*.96,.116,.14,RED)
            k.beam(A[0]+UP*.68,A[-1]+UP*.68,.064,.087,inkwood)
            k.blob(A+UP*1.11,(.156,.156,.19),goldtrim,kind="metal")
    # Columns carry three courses of short bracket arms and the roof plate.
    for y in (-4.35,4.35):
        A = xyz(x,y,1.28)
        k.pole(A,A+4.68*UP,.205,inkwood,.179,14)
        k.box(A+4.5*UP,(.48,.56,.42),RED)
        for j in range(3):
            h = 5.91+j*.24
            k.box(xyz(x,y,h),(.27,1.3+.53*j,.23),hinoki)
            k.box(xyz(x,y+np.sign(y)*(.55+.22*j),h+.12),(.96+j*.38,.3,.19),inkwood)
        k.beam((-10,y,5.24),(10,y,5.24),.36,.44,inkwood)
        k.beam((-10.64,y*1.24,6.42),(10.64,y*1.24,6.42),.4,.43,inkwood)
    for s in (-1,1):
        X = np.linspace(-10.83,10.83,56)
        k.beam(xyz(X,s*3.7,7.61),xyz(X,s*7.56,6.25+.26*(X/11)**4),.135,.16,inkwood)
        k.box(xyz(X,s*7.55,6.25+.26*(X/11)**4),(.12,.11,.14),cream,kind="plaster")
    # Shoji in rebate, a deep open bay and a row of smoked transoms.
    for a,b in [((-9,4.35,0),(9,4.35,0)),((-9,-4.35,0),(-9,4.35,0)),
                ((9,-4.35,0),(9,4.35,0)),((-9,-4.35,0),(-6,-4.35,0)),
                ((3,-4.35,0),(9,-4.35,0))]:
        A,B = np.array(a),np.array(b)
        L = np.linalg.norm(B-A)
        d = (B-A)/L
        k.beam(A+1.78*UP,B+1.78*UP,.156,1.,inkwood)
        k.beam(A+3.65*UP,B+3.65*UP,.064,2.8,"#ffbb63",1.43,kind="paper")
        for z in [2.27,2.98,3.72,4.44,5.04]:
            k.beam(A+z*UP,B+z*UP,.11,.071,inkwood)
        U = np.linspace(0,L,round(L/.23)+1)
        C = A+d*U[:,None]
        k.beam(C+UP*2.21,C+5.13*UP,.115,.044,inkwood)
    k.box((0,0,5.39),(18.24,9.12,.39),inkwood)
    for s in (-1,1):
        k.box((s*9,0,6.),(.46,11.65,1.44),inkwood)
    # An alcove, book racks, a low desk and unpacked piles on the porch.
    books, turns = [], []
    def stack(p,n,angle=0.):
        for j in range(n):
            books.append(p+np.array([*k.r.normal(0,.015,2),.081*j]))
            turns.append(angle+k.r.normal(0,.086))
    for x in (-6.,-1.5,3.,7.):
        for xx in (-1.6,0,1.6): k.box((x+xx,3.,3.1),(.091,.74,3.62),OLD)
        for z in np.arange(1.45,4.86,.55):
            k.box((x,3.,z),(3.32,.73,.082),hinoki)
            for t in (-1.13,-.5,.51,1.1):
                stack(np.array([x+t,2.89,z+.044]),k.r.integers(2,7))
    for x in (-7.4,-3.65,4.45,7.44):
        for y in (-5.83,-5.14):
            k.box((x,y,1.62),(2.16,.81,.09),hinoki)
            k.box([(x+a,y+b,1.43) for a in (-.93,.93) for b in (-.22,.22)],(.09,.09,.38),OLD)
            for t in (-.77,-.18,.43):
                stack(np.array([x+t,y,1.67]),k.r.integers(2,9))
    stand("The airing",np.array(books)+library,bindings,yaw=turns)
    for layer in range(4):
        for j in range(6-layer):
            a = np.array([1.55+k.r.uniform(-.07,.07),-5.82+.195*j+.097*layer,1.385+.168*layer])
            k.pole(a,a+right*.87,.095,"#f2d499",m=12,kind="paper")
            for d in (.08,.72): ring(k,a+right*d,.096,.012,silk_book,16,"rope",tilt=pi/2)
    for q,p in [("table",(-1,-3.76,1.29)), ("cushion",(-1,-2.84,1.29)), ("chest",(-2.1,-5.1,1.29)),
                ("andon",(1.9,-6.4,1.29)),("andon",(-2,-6.4,1.29)), ("brazier",(-3.6,-3.,1.29))]:
        add(k,q,p)
    # Wrapped maps, two tall paintings and weighted rollers.
    pigment = material("Ink on silk",ink_)
    for i,x in enumerate((-6.95,6.92)):
        y = -6.69
        h = 4.65
        k.pole((x,y,5.9),(x,y,h),.013,ROPE)
        k.path([(x-.5,y,h-.33),(x,y,h),(x+.5,y,h-.33)],.014,ROPE)
        for z in (h-.32,h-2.73): k.pole((x-.63,y,z),(x+.63,y,z),.055,OLD,m=10)
        u,v = np.meshgrid(np.linspace(-.5,.5,15),np.linspace(0,1,35))
        cloth("Mountain scroll",library+xyz(x+u,y-.054*sin(v*pi),h-.32-2.41*v),
              sin(v*pi),pigment,.092,1.34,2.7,seed=i)
    for x in (-8.87,-4.4,-1.66,1.66,4.4,8.87):
        k.path([(x,-6.31,6.62),(x,-6.31,5.59)],.022,IRON)
        add(k,"lamp_plain",(x,-6.31,5.59),0.,1.64)
        glowball("Library lamp",library+(x,-6.31,5),94,"#ff9843",.39)
    k.done("The store of books",at=library)
    b = Build()
    b.roof((0,0,6.38),18.,10.45,7.42,2.36,5.82,STRAW,.75,.27,.78,5)
    b.done("Reed thatch | the long roof").location = library
    spot("In the stacks", library+(-1,1,4.7),library+(0,-5,1.3),450,"#ffb15e",6.,tall=1.7)
    spot("Paper light", library+(-5,-9,6),library+(-4,-5,1.3),650,"#ffe3b1",8.,tall=1.75)
silk_book = "#ab2410"
archive()
