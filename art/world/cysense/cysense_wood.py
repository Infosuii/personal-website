# Standing cedars set back from the centre of the dive. A few great ones frame the wreck.
def plantation():
    r = np.random.default_rng(243)
    trees = [(-7.24,-5.46,1.02), (-6.04,5.71,1.06), (-10.3,10.6,1.19),
             (-1.46,24.2,.78),(-16.75,14.21,1.09),(-4.02,37.,1.14),(-6.75,52.,.94)]
    for side in (-1,1):
        p = -126.
        while p< -18.:
            d=side*r.uniform(7.87,8.62)*(1.+ss(-68,-88,p)*.24)
            trees.append((rx(p)+d,p,r.uniform(.82,1.26)))
            p += r.uniform(7.09,11.32)
    trees.append((rx(-22.)+7.66,-22.,1.02))
    X,Y,U = np.array(trees).T; A = bank.points(X,Y,-.42)
    # Sink the near roots into the torn bank. Keep the outer row out of the beck.
    A[:,2] = np.maximum(A[:,2],rz(Y)-.3)
    lower = Y > -73
    for name,j,gap,spread in [("Trunks in cloud",~lower,.49,5.31),("Cedar gates",lower,.38,8.94)]:
        # An occasional last tier is jittered above the tip in the original sugi maker.
        with np.errstate(invalid="ignore"):
            obj=sugi(name,A[j],U[j],2,crown=gap,tip="#426241",root="#101c19",each=35 if QUICK else 66,spread=spread)
        if obj and obj.data.attributes.get("size"):
            for a in obj.data.attributes["size"].data:
                if not math.isfinite(a.value): a.value=1.
    # Broken-aged rows on the slope, crowded where they catch the light.
    x,y = np.meshgrid(np.arange(-44.,-.4,6.87), np.arange(-128.,87.,7.21))
    x+=r.uniform(-2.2,2.2,x.shape); y+=r.uniform(-1.9,1.9,y.shape)
    ok=(x<rx(y)-11.57)&(abs(y-.31*x-1.66)>5.6)
    P = bank.points(x[ok],y[ok],-1.23)
    stand("Behind the aisle",P,trunks,size=r.uniform(.49,1.29,len(P)))
    high=P[P[:,0]<rx(P[:,1])-18.]
    stand("Canopy beyond",high+UP*16.83,greenfirs,size=r.uniform(1.45,2.42,len(high)),tip=C_("#2e513c"),root=C_("#0b1c19"))
    # The same wind tugs at lower, living sprays. Start every one inside a bole.
    P=[]; R=[]; scale=[]
    for p in A:
        for i in range(r.integers(8,16)):
            z=r.uniform(6.7,31.)
            yaw=r.uniform(-math.pi,math.pi) if p[1]>-70. else r.choice((.21,2.96))+r.uniform(-.45,.45)
            length=r.uniform(3.1,7.4) * (1. if p[1]>-70. else .63)
            P.append(p + UP*z); R.append((r.uniform(-.42,.42), r.uniform(-.19,.32),yaw)); scale.append(length)
    for q,a,l in [(6.48,.24,4.11),(6.37,-.03,3.46),(5.85,-.32,2.79),(5.98,.75,3.26)]:
        P.append(pt(-7.24,-5.46,q)); R.append((.04,.062,a)); scale.append(l*1.18)
    plant("Eaves of green",P,boughs,np.array(R),np.array(scale),.074,.016,
          tip=np.tile(C_("#45633d"),(len(P),1)),root=np.tile(C_("#16261d"),(len(P),1)))

def outskirts():
    # A dark skirt under the big trees; saplings come and go in stands along the verge.
    r = np.random.default_rng(25)
    x,y = scatter(1300,(-48.,16.,-129.,90.),
                  lambda x,y:(abs(x-rx(y))>7.4)*(x<edge(y)-1.1)*((y<-19.)|(y>9.)|(x< -13.)),26)
    stand("Understorey",bank.points(x,y,-.52),greenfirs,size=r.uniform(.27,.96,len(x)),
          tip=C_("#445a2a"),root=C_("#17231a"))
    x,y = scatter(470,(-28.,17.,-119.,98.),
                  lambda x,y:(abs(x-rx(y))>7.75)*(x<edge(y)-2.)*((y<-20.)|(y>11.)|(x< -16.)),55)
    stand("Young hardwoods",bank.points(x,y,-.43),groves, size=r.uniform(.32,.92,len(x)),
          tip=C_("#616829"),root=C_("#172619"))
    for side in (-1,1):
        y=r.uniform(-113.,35.,491)
        d=rx(y)+side*r.uniform(5.24,8.5,len(y))
        ok=((y < -18.) | (y > 8.) | ((y > -7.8)&(side < 0))) & (d<edge(y)+.34)
        P=bank.points(d[ok],y[ok],-.17)
        grow("Undergrowth",P,bushes,["#627833","#485932","#435b28"],size=(.52,1.78),seed=26+side)
    # Tiny clearings open the crown. Silver air but no sun disk in the storm.
    veils("Fog well behind the fall",[((-8,16,15),29,47,.57),((-3,33,22),36,62,.8),((1,64,14),83,69,.9)],
          bare("A cold break",veil_("#537779","#8eb4a9",.31,1.1)),(0,-12))
    veils("Tatter in the trees",[((-6,-58,6),27,14,.45),((18,-38,11),21,17,.54),
          ((-13,-22,9),22,11,.46),((-3,-73,17),16,21,.52),((12,-89,27),26,23,.46)],
          bare("Understory rain",veil_("#476067","#778e90",.33,1.44)),(0,-95))
    shafts("Cut by rain",[(1.,7.,19.),(6.,4.,16.),(-3.,-2.,14.),(1.,6.,18.6)],
           (-.61,-.05,-1.),23.,2.2,"#ade5da",.18,(0,-12,8),26)

plantation()
outskirts()
said("The avenue")
