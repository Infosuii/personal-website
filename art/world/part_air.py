# Air, light and moving water. No scene changes until a maker is called.
_air_cache = {}

# A unit direction with an explicit fallback for vertical or coincident points.
def _air_unit(d, other=(1., 0., 0.)):
    d = np.asarray(d, float); n = np.linalg.norm(d, axis=-1, keepdims=True)
    return np.where(n > 1e-8, d / np.maximum(n, 1e-8), other)

# Local horizontal axes, first in the direction of travel.
def _air_axes(d):
    a = _air_unit((*d[:2], 0.)); return a, np.cross(UP, a)

# A column of a grid, for placing vectors along a scalar field.
def _air_col(k): return np.asarray(k)[..., None]

# One point attribute or a camera ray property in a paint shader.
def _air_a(t, name='a'): return attr(t, name, out='Fac')

# The visible surface, without the cost of testing a shadow ray against every veil.
def _air_eye(o, reflect=False):
    o.visible_diffuse = o.visible_shadow = o.visible_transmission = o.visible_volume_scatter = False
    o.visible_glossy = reflect
    return o

# A transparent edge. Use additive light for scattered light, extinction for vapour.
def _air_lace(t, color, a, power=1., add=False):
    clear = t.nodes.new('ShaderNodeBsdfTransparent').outputs[0]
    b = t.nodes.new('ShaderNodeAddShader' if add else 'ShaderNodeMixShader')
    if not add: put(t, b.inputs[0], a.sat())
    t.links.new(clear, b.inputs[-2]); t.links.new(emit(t, color, a * power if add else power), b.inputs[-1])
    return b.outputs[0]

# A soft painted layer in the local air colour, without putting opaque fog in its empty pixels.
def _air_fog(t, c, q):
    d = node(t, 'ShaderNodeCameraData', 'View Distance'); z = where_(t)[0].split()[2]
    m, falloff, base = q['mist'].split()
    tau = d * (q['haze'] + m * ((z - base).max(0.) * falloff * -.7).exp())
    return mix(t, (1. - (tau * -1.).exp()).min(.94), c, q['fog'])

# Several gridded surfaces kept in one object, with row/column coordinates per vertex.
def _air_skins(name, P, mat, uv=None, **fields):
    n, h, w = P.shape[:3]; f = grid(h, w)[None] + np.arange(n)[:, None, None] * (h * w)
    a = {k:np.broadcast_to(x, (n, h, w)).ravel() for k, x in fields.items()}
    return mesh(name, P.reshape(-1, 3), f.reshape(-1, 4), mat, True, None if uv is None else uv.reshape(-1, 2), a)

# Camera position in the local space of a moving sheet or particle field.
def _air_cam(g):
    n = g.n('GeometryNodeObjectInfo', transform_space='RELATIVE'); n.inputs['Object'].default_value = cam
    return E(g.t, n.outputs['Location'], True)

# Condensation atlas: intersect a view column with successive generations of lobes.
# RGB stores optical thickness, diffuse sky and low sun, not a picture of a cloud.
def _air_atlas():
    if 'atlas' in _air_cache: return _air_cache['atlas']
    r = np.random.default_rng(851); n = 288; buf = np.ones((2*n, 3*n, 4), 'f4')
    X, Z = np.meshgrid(*[np.linspace(-1, 1, n, dtype='f4')]*2)
    for j in range(6):
        s = 47*j; x = X + .17*fbm2(2.3*X, 2.3*Z, 6, s); z = Z + .18*fbm2(2.4*X, 2.4*Z, 6, s+7)
        d = np.zeros_like(x); a = np.zeros_like(x)
        lobes = [(-.33, -.17, .38), (.34, -.16, .33), (r.uniform(-.14, .14), r.uniform(-.04, .22), .48)]
        for level in range(4):
            next_ = []
            for u, v, R in lobes:
                k = max(0., 1. - level*.14); w = R*r.uniform(.82, 1.24)
                b = np.maximum(1. - ((z-v)/R)**2 - ((x-u)/w)**2, 0.)
                a += b**1.6 * k; d = np.maximum(d, R * np.sqrt(b) + b*r.uniform(-.08, .15))
                for th in r.uniform(-.8, 3.9, 3 if level < 2 else 2):
                    next_.append((u + w*.84*np.cos(th), v + R*.81*np.sin(th), R*r.uniform(.29, .57)))
            lobes = next_
        grain = fbm2(X*9, Z*9, 5, s+17); d = blur(d, 2) + grain*.034
        a = ss(.995, .76, np.maximum(abs(X), abs(Z))) * (1. - np.exp(-3.2*a))
        sky, sunlit = 0., 0.
        for p, w in ((3,.24), (8,.31), (17,.24), (36,.21)):
            left = np.roll(d, (-p//2, p), (0,1)); top = np.roll(d, -p, 0)
            sky += w * ss(-.26, .66, (d-top)*(n*.42/p) + .23*Z + .12)
            sunlit += w * ss(-.15, .85, (d-left)*(n*.5/p) + .17*Z + .14)
        b = buf[(j//3)*n:(j//3+1)*n, (j%3)*n:(j%3+1)*n]
        b[...,0] = a; b[...,1] = .66*sky + .34*ss(-.8,.65,Z); b[...,2] = .86*sunlit + .14*(1.-a)
    im = bpy.data.images.new('Air | six light columns', 3*n, 2*n, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(buf.ravel()); im.update(); im.pack()
    _air_cache['atlas'] = im; return im

# Seamless moving warp. One filtered lookup serves every transparent layer.
def _air_warp(t,p):
    if 'warp' not in _air_cache:
        n = 384; y,x = np.mgrid[:n,:n]/n; u,v = ss(0,1,x),ss(0,1,y)
        buf = np.ones((n,n,4),'f4')
        for i,f in enumerate((6.,6.,29.)):
            for a,b in ((0,0),(0,1),(1,0),(1,1)):
                k = (u if a else 1.-u)*(v if b else 1.-v)
                buf[...,i] += fbm2((x-a)*f,(y-b)*f,5,i*24+1,.58)*k*.68
        buf[...,:3] -= .5
        im = bpy.data.images.new('Air | silk', n,n,alpha=False,float_buffer=False)
        im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(buf.ravel()); im.update(); im.pack()
        _air_cache['warp'] = im
    tx = t.nodes.new('ShaderNodeTexImage'); tx.image = _air_cache['warp']; put(t,tx.inputs[0],p)
    return E(t,tx.outputs[0],True).split()

# Drift the extinction and lighting together in projection; keep the outer rim clear.
def _air_depth(t, T, rate):
    u, v, _ = node(t, 'ShaderNodeUVMap', 0, True).split(); ph = _air_a(t,'phase'); k = _air_a(t,'tile')
    p = vec(t, u*2.9 - T*rate + ph, v*2.7 - T*rate*.43, ph + T*rate*.55)
    wx,wy,grain = _air_warp(t,p*.17)
    x,y = (u+(wx-.5)*.11).sat(),(v+(wy-.5)*.11).sat()
    tx = t.nodes.new('ShaderNodeTexImage'); tx.image = _air_atlas()
    put(t, tx.inputs['Vector'], vec(t, (k/3.).fract() + x/3., (k.gt(2.5)+y)*.5, 0.))
    return (*E(t,tx.outputs[0],True).split(),grain)

# The top light, cool underside and apricot forward scatter of an individual heap.
def _air_cloudpaint(lit, dark, glow, rate):
    def make(t):
        q = now(t); a, sky, rim, grain = _air_depth(t, q['time'], rate); h = _air_a(t, 'heat')
        base = q['cloudDark'] if dark is None else C_(dark); light_ = q['cloudLit'] if lit is None else C_(lit)
        sunward = (node(t, 'ShaderNodeNewGeometry', 'Incoming', True).dot(q['sun'])*-1.).sat()**5.
        key = smooth(t,-.01,1.13,.28*sky + .31*rim + .91*h - .23 + (grain-.5)*.22)
        c = mix(t, key, base, light_) * (.79 + h*.21 + sky*.1)
        c = c + q['glow'] * (rim**2.7 * (.17 + sunward*.74) * glow * (h + .25))
        return _air_lace(t, _air_fog(t, c, q), (a + a*(1.-a)*(grain-.5)*1.6)*_air_a(t) * smooth(t, .15, 1.44, _air_a(t,'reach')))
    return make

# Convex half-shells. The projected ellipse flattens near the horizon; the camera
# may pass between heaps. Attenuate a shell before the eye gets to its centre.
def _air_heaps(name, C, R, heat, alpha, seed, lit=None, dark=None, glow=.55, rate=.064,
               drift=1., reflect=False, far=False, mat=None, spill=None):
    C, R = np.asarray(C, float), np.asarray(R, float); n = len(C)
    # A long grazing ray through multiple banks must not terminate against black.
    ASK['depth'] = max(ASK['depth'],44)
    if not n: return None
    r = np.random.default_rng(seed); m = 3 if far else 5
    x, z = np.meshgrid(*[np.linspace(-1, 1, m)]*2); u = np.broadcast_to(x, (n,m,m)); v = np.broadcast_to(z, u.shape)
    P = np.repeat(C, m*m, 0).reshape(n,m,m,3); q = (np.maximum(0., 1.-u*u-v*v))**.75
    if mat is None:
        k = ('cumulus', str(lit), str(dark), glow, rate)
        if k not in _air_cache: _air_cache[k] = bare('Air | pearl', _air_cloudpaint(lit,dark,glow,rate))
        mat = _air_cache[k]
    sunx = dial['sun'].inputs[0].default_value
    uv = np.stack([u * (-1 if sunx < 0 else 1), v], -1)*.5 + .5
    rep = lambda a: np.broadcast_to(a,(n,))[:,None,None]
    o = _air_skins(name, P, mat, uv, a=rep(alpha), heat=rep(heat), phase=rep(r.uniform(0.,45.,n)),
                   tile=rep(r.integers(0,6,n)), rad=rep(R[:,0]))
    V = np.stack([u*rep(R[:,0]), v*rep(R[:,1]), q*rep(np.minimum(R[:,0],R[:,1]))*.14], -1)
    tag(o,'wing', V.reshape(-1,3),'FLOAT_VECTOR')
    g = Geo(name); T, ph, b = g.T, g.at('phase'), g.at('rad')
    if spill is not None: _air_slide(o,g,C,spill,m)
    view = _air_cam(g)-g.pos
    ax = view.unit()._v('CROSS_PRODUCT', tuple(UP)).unit(); up = ax._v('CROSS_PRODUCT',view.unit())
    X, Z, depth = g.at('wing','FLOAT_VECTOR').split()
    side = ((T*.14+ph).sin()*.06 + (T*.251+ph*1.3).sin()*.017)*drift*b
    offset = vec(g.t,*WIND)*side + vec(g.t,0.,0.,(T*.22+ph).sin()*.027*drift*b)
    g.geo = g.n('GeometryNodeStoreNamedAttribute', {'Geometry':g.geo,'Name':'reach','Value':view.len()/b}, data_type='FLOAT').outputs[0]
    vz = view.unit().split()[2]
    g.move(offset=offset + ax*X + up*(Z*(1.+vz*vz*.85)) + view.unit()*depth)
    return _air_eye(g.on(o), reflect)

# Cloud deck underpainting. This closure works both inside material() and bare().
def cloud_(lit='#fff2df', dark='#8d95c0', glow=.25):
    def make(t):
        t['sunwash'] = (*C_(lit), *C_(dark), glow); q = now(t); p = where_(t)[0]
        w = p * _air_a(t, 'freq') - vec(t,*WIND)*q['time']*.034
        a = noise(t, w, 1.6, 5, .57); b = noise(t, w, 7.5, 4, .62)
        h, e = _air_a(t,'tall'), _air_a(t,'edge'); back = noise(t, w+q['sun']*.16,1.6,3,.57)
        k = smooth(t,.02,1.09,h*.84 + (a-back)*.41 + (a-.5)*.43 + (b-.5)*.38 + .02)
        c = mix(t, k, C_(dark), C_(lit)) * (.73 + k*.28 + (a-.5)*.26)
        c = c + q['glow'] * (k**4. * glow)
        view = node(t,'ShaderNodeNewGeometry','Incoming',True)
        face = view.dot(node(t,'ShaderNodeNewGeometry','Normal',True)).abs()
        alpha = smooth(t, .06, .88, e + (a-.5)*.9 + (b-.5)*.44) * _air_a(t,'veil') * (.18+.82*smooth(t, .03,.49,face))
        return _air_lace(t, _air_fog(t,c,q), alpha)
    return make

# Self-shadow in two bands, following the actual slope towards the current key.
def _air_exposure(L, h, high, size):
    d = np.array([v.default_value for v in dial['sun'].inputs]); d = _air_unit(d)
    k = .095 + .565*h
    for l, w in ((.12,.34), (.43,.25), (1.1,.21)):
        H = L.at(L.X + size*l*d[0], L.Y + size*l*d[1]); gap = (L.Z-H + l*size*max(.06,d[2]))/high
        k += w*(ss(-.5*l, .77*l, gap)-.48)
    return np.clip(k,0,1.)

# Advect small rolls through a static long-wave field. Leave holes fixed on the mountains.
def _air_roll(o, size, high, speed):
    if not speed: return o
    g = Geo(o.name); x = g.pos.dot(tuple(WIND)) * (9./size); T = g.T * speed
    y = g.pos.dot(tuple(np.cross(UP,WIND))) * (15./size)
    w = ((x-T*.26+(y*.3).sin()).sin() + (y+x*1.3-T*.65).sin()*.45)*g.at('edge')
    g.move(offset=vec(g.t,0.,0.,w*high*.054)); return g.on(o)

# A long valley inversion in box, with ragged windows around (x,y,r) islands.
def cloudsea(name, box, step, z, high, mat, holes=(), seed=0, size=240., far=False, speed=1., through=False):
    def height(X,Y):
        x, y = (X*.96+Y*.28)/size, (Y*.96-X*.28)/size
        b = fbm2(x*.48,y*1.23,4,seed); w = fbm2(x*.85,y*.9,3,seed+7)
        a = fbm2(x*1.35 + .6*b, y*1.76 + .6*w, 5, seed+13)
        return .075+.66*ss(-.63,.63,b) + .34*ss(-.53,.56,a) + w*.19 + .13*fbm2(x*4,y*4,3,seed+27)
    L = Land(box, step, height); h = np.clip(L.Z, -.16, 1.28); L.Z = z + high*h; e = np.ones_like(h)
    if len(holes):
        warp = fbm2(L.X/size*4, L.Y/size*4, 4, seed+37)
        for hx,hy,hr in holes:
            d = np.hypot(L.X-hx,L.Y-hy)/hr + warp*.42
            e = np.minimum(e,ss(.72,1.49,d)); L.Z -= .47*high*ss(2.15,.79,d)
    light_ = _air_exposure(L,h,high,size)
    floor = z + (blur(L.Z,max(1,int(size/step*.05))) - z)*.6 + high*.052
    P = np.stack([L.X,L.Y,floor],-1)
    o = skin(name,P,mat,{'tall':light_,'edge':e,'freq':np.full_like(e,3./size),'veil':np.ones_like(e)},True)
    _air_eye(_air_roll(o,size,high,speed),True)
    if through: _air_inside(name,L,e,z,high)
    if not far:
        floorpaint = bare(name+' | deep', lambda t: _air_lace(t,now(t)['cloudDark'],_air_a(t),.81))
        _air_eye(skin(name+' | blue floor', P - UP*high*.38, floorpaint, {'a':ss(0.,.7,e)}, True))
    pal = mat.node_tree.get('sunwash'); lit, dark, glow = (tuple(pal[:3]),tuple(pal[3:6]),float(pal[6])) if pal else (None,None,.35)
    r = np.random.default_rng(seed+19); area = (box[1]-box[0])*(box[3]-box[2])/size**2
    for i in range(1 if far else 2):
        n = int(np.clip(area*((2.7 if far else 4.25),6.5)[i],8,2000))
        x,y = r.uniform(*box[:2],n), r.uniform(*box[2:],n); rad = r.uniform(.29,.64,n) * (1. if not i else .43)
        height_ = rad * high * r.uniform(.47,.98,n); edges = L.sample(e,x,y)
        p = L.points(x,y); p[:,2] = z + (p[:,2]-z)*.73 + height_*r.uniform(-.08,.25,n) + i*high*.098
        R = np.column_stack([rad*size, height_]); heat = L.sample(light_,x,y)*.92 + .02 + i*.025
        alpha = edges**.75 * r.uniform(.63,.91,n) * (1. if not i else .72)
        _air_heaps(name+' | billows',p,R,heat,alpha,seed+i,lit,dark,glow*1.9,.052*speed,speed,False,far)
    for j,(hx,hy,hr) in enumerate(holes):
        a = np.linspace(0.,math.tau,19,endpoint=False)+r.normal(0,.05,19)
        x,y = hx+hr*np.cos(a)*1.22, hy+hr*np.sin(a)*1.22
        p = L.points(x,y) + UP*_air_col(r.uniform(.08,.39,len(x))*high)
        R = r.uniform(.41,1.,(len(x),2))*(hr*1.43,high*.21)
        _air_heaps(name+' | torn collar',p,R,L.sample(light_,x,y),.67,seed+63+j,lit,dark,glow,.16*speed,speed)
    return o,L

# One vertical cauliflower group, rooted at cloud base. A few anvils drift leeward.
def cumulus(name, at, width=320., height=260., seed=0, lit=None, dark=None, far=False, speed=1.):
    r = np.random.default_rng(seed); n = 9 if far else 23
    h = r.random(n)**1.65*.7; h[:4] = .02,.21,.44,.68; x = r.normal(0,.19,n)*(1.-h*.86); x[:4] = 0.
    rx = r.uniform(.16,.3,n)*(1.-h*.19); rx[:4] = .55,.46,.41,.32
    rz = r.uniform(.12,.28,n); rz[:4] = .23,.39,.42,.4
    p = np.column_stack([(x+h**2*.16)*width, r.normal(0,.1,n)*width, h*height]) + at
    heat = .09 + .88*np.clip(h*1.32-.52*x+.1,0,1)
    return _air_heaps(name,p,np.column_stack([width*rx, height*rz]),heat,.99,seed,lit,dark,.6,.021*speed,speed,True,far)

# A chain of unequal towers, high combed streaks, or a smooth lenticular cap.
def cloudbank(name, at, width=1800., height=320., kind='bank', seed=0, lit=None, dark=None, far=True, speed=1.):
    r = np.random.default_rng(seed); c = np.asarray(at,float)
    if kind=='bank':
        return [cumulus(name, c+(x*width,r.normal(0,height*.23),r.uniform(-.06,.04)*height),
                        width*r.uniform(.29,.49),height*r.uniform(.36,1.14),seed+i*7,lit,dark,far,speed)
                for i,x in enumerate(np.linspace(-.41,.39,7)+r.uniform(-.05,.05,7))]
    if kind=='lens': return _air_lens(name, c, width, height, lit, dark, speed)
    n = 15; p = c + r.normal(0,1,(n,3))*(width*.24,width*.04,height*.3)
    R = r.uniform(.24,.6,(n,2))*(width,height*.36)
    return _air_heaps(name,p,R,r.uniform(.42,.98,n),r.uniform(.21,.54,n),seed,lit,dark,.3,.025*speed,speed*.12,False,far)

# Tapered bowls over the summit, wind-smoothed leading edge and frayed lee side.
def _air_lens(name, c, w, h, lit, dark, speed):
    def make(t):
        q = now(t); p = (where_(t)[0]-tuple(c))*(1./w) - vec(t,*WIND)*q['time']*(.007*speed)
        g = noise(t,p*(3.,3.,33.),1.,5,.62); edge = (_air_a(t) + (g-.5)*.68).sat()
        k = (_air_a(t,'light') + (g-.5)*.36).sat()
        col = mix(t,k,C_(dark) if dark is not None else q['cloudDark'],C_(lit) if lit is not None else q['cloudLit'])
        return _air_lace(t,_air_fog(t,col,q), smooth(t,0.,.87,edge)*.68)
    m = bare(name,make); obs = []; a = np.linspace(0,math.tau,99)[None]; v = np.linspace(-1.,1.,24)[:,None]
    for i, (size_,z) in enumerate(((1.,0.),(.72,.37),(.49,.62))):
        rad = (1.-v**2)**.7 * size_*(.49+.025*np.sin(a*3+v*1.7+i))
        p = c + np.stack([w*(np.cos(a)*rad+.12*z),w*.65*np.sin(a)*rad,h*(z + .34*v*size_ - .44*rad**2)],-1)
        obs.append(_air_eye(skin(name,p,m,{'a':np.clip(1.32-rad*2.5/size_,.0,1.),'light':.52+.39*v-.29*np.cos(a)},True), True))
    return obs

# Bounded optical depth for a flying eye. Collapse the shell outside the slab.
def _air_inside(name, L, edge, z, high):
    h,w = edge.shape; im = bpy.data.images.new(name+' | density', w,h,alpha=False,float_buffer=False)
    im.colorspace_settings.name = 'Non-Color'; px = np.ones((h,w,4),'f4')
    px[...,0] = np.clip((L.Z-z)/high*.5+.19,0,1); px[...,1] = edge; im.pixels.foreach_set(px.ravel()); im.update(); im.pack()
    def make(t):
        q = now(t); eye = node(t,'ShaderNodeObjectInfo','Location',True)
        x,y,Z = eye.split(); tx = t.nodes.new('ShaderNodeTexImage'); tx.image = im
        put(t, tx.inputs[0], vec(t,(x-L.x0)/(L.x1-L.x0),(y-L.y0)/(L.y1-L.y0),0.))
        top,thick,_ = E(t,tx.outputs[0],True).split(); d = (Z-z)/high
        n = noise(t,(where_(t)[0]-eye)*.45 + eye*(.34/high) - vec(t,*WIND)*q['time']*.07,1.,5,.57)
        a = smooth(t,-.5,-.12,d)*smooth(t,-.45,.02,top*2.-.49-d+(n-.5)*.63)
        return _air_lace(t, mix(t,.18+n*.4,q['cloudDark'],q['cloudLit']), a*thick*.96)
    P = np.array([(-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,1),(-1,1,1),(1,1,1),(1,-1,1)])
    o = _air_eye(mesh(name+' | inside',P,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],bare(name,make)))
    c = o.constraints.new('COPY_LOCATION'); c.target = cam
    g = Geo(name); x,y,H = _air_cam_world(g).split(); mask = H.gt(z-.5*high)*(1.-H.gt(z+2*high))
    for v,a,b in ((x,L.x0,L.x1),(y,L.y0,L.y1)): mask = mask*v.gt(a)*(1.-v.gt(b))
    g.move(position=g.pos*mask); g.on(o)
    return o

# Camera position independent of an object's parent transform.
def _air_cam_world(g):
    n = g.n('GeometryNodeObjectInfo'); n.inputs['Object'].default_value = cam
    return E(g.t,n.outputs['Location'],True)

# Carry the billows over a ledge, through free fall and along the foot of the slope.
def _air_slide(o,g,C,spill,m):
    d,D,H,speed,phase = spill; tag(o,'start',np.repeat(phase,m*m))
    u = (g.at('start') + g.T*speed*.045).fract(); v = smooth(g.t,0.,.12,u)*smooth(g.t,1.,.74,u)
    g.geo = g.n('GeometryNodeStoreNamedAttribute',{'Geometry':g.geo,'Name':'a','Value':g.at('a')*v},data_type='FLOAT').outputs[0]
    g.move(offset=vec(g.t,*d)*((u*1.32-.29 + .041*(u*6.2).sin())*D) - vec(g.t,0.,0.,H*smooth(g.t,.19,.98,u)**1.58))

# The overflow of a cold lake of air. lip is the saddle, down the altitude of the lower valley.
def cloudfall(name, lip, down, width, out=(0,-1), seed=0, throw=None, strength=1., speed=1., lit=None, dark=None, far=False):
    d,s = _air_axes(out); H = lip[2]-down; D = H*.84 if throw is None else throw; r = np.random.default_rng(seed)
    v,u = np.meshgrid(np.linspace(0.,1.,75),np.linspace(-1,1,99),indexing='ij')
    q = fbm2(u*3.4,v*1.6,4,seed+3); roll = fbm2(2.*u,v*3.,3,seed+13)
    X = width*(.5*u*(1.+.2*v)+roll*.06)
    Y = D*(1.32*v-.29 + .041*np.sin(v*6.2)+q*.13)
    Z = -H*(ss(.19,.98,v)**1.58 - roll*.049 - q*.035)
    P = lip + s*_air_col(X)+d*_air_col(Y)+UP*_air_col(Z)
    def make(t):
        q = now(t); x,y,_ = node(t,'ShaderNodeUVMap',0,True).split()
        p = vec(t,x*8.,y*1.94-q['time']*speed*.12,q['time']*.037*speed)
        a,b,fine = _air_warp(t,p*(.13,.35,1.))
        n,g,_ = _air_warp(t,p*(.26,.81,1.) + vec(t,a-.5,b-.5,0.)*.24)
        n = n*.44 + a*.56; g = g*.68 + fine*.32
        c = mix(t, (n*.83 + g*.75 + .056 - y*.53 + _air_a(t,'fold')*.55).sat(),q['cloudDark'] if dark is None else C_(dark),q['cloudLit'] if lit is None else C_(lit))
        facing = node(t,'ShaderNodeNewGeometry','Normal',True).dot(node(t,'ShaderNodeNewGeometry','Incoming',True)).abs()
        a = smooth(t,.06,.54,facing)*.95*smooth(t,.15,.77,n*.47+g*.52+_air_a(t)*.52-.21)
        return _air_lace(t,_air_fog(t,c,q), a*_air_a(t))
    f = ss(1.,.63,abs(u))*ss(0.,.25,v)*ss(1.,.59,v)*strength
    o = mesh(name,P.reshape(-1,3),grid(*v.shape),bare(name+' | over the brink',make),True,np.stack([u,v],-1).reshape(-1,2),{'a':f.ravel(),'fold':q.ravel()})
    _air_eye(o,True)
    n = 16 if far else 44; x = r.uniform(-1,1,n); p = lip + _air_col(x*.5*width)*s + _air_col(r.normal(0,.067,n)*D+.12*D)*d + _air_col(r.normal(0,.055,n)*H)*UP
    R = r.uniform(.57,1.5,(n,2))*(width*.151,H*.193); phase = r.random(n)
    _air_heaps(name+' | roll',p,R,r.uniform(.39,.74,n),ss(1.,.69,abs(x))*.79*strength,seed+8,lit,dark,.52,.1*speed,.44*speed,False,far,spill=(d,D,H,speed,phase))
    if not far:
        p = lip + s*_air_col(r.uniform(-.5,.5,23)*width)+d*_air_col(r.normal(.11,.064,23)*D)+UP*_air_col(r.normal(-.07,.069,23)*H)
        _air_heaps(name+' | froth',p,r.uniform(.58,1.3,(23,2))*(width*.155,H*.21),r.uniform(.54,.83,23),.69*strength,seed+91,lit,dark,.65,.11*speed,speed)
        p = lip + s*_air_col(r.uniform(-.49,.49,22)*width)+d*_air_col(r.normal(1.08,.12,22)*D)-UP*_air_col(r.normal(.91,.073,22)*H)
        _air_heaps(name+' | lee',p,r.uniform(.52,1.32,(22,2))*(width*.19,H*.23),r.uniform(.2,.65,22),.72*strength,seed+93,lit,dark,.45,.14*speed,speed)
    return o

# Smooth ink path by arclength. Turn its last tangent into a tightening, lifted scroll.
def _air_scroll(P, width, curl, flip):
    p = bend_(P,201); l = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if curl:
        D = _air_unit(p[-1]-p[-4]); N = _air_unit(np.cross(D,UP)); B = _air_unit(np.cross(N,D)+N*.29)
        a = np.linspace(0.,math.tau*.91,105)[1:]; R = min(width*11.,l[-1]*.065)*curl
        q = D*np.sin(a[:,None]) + B*_air_col((1.-np.cos(a))*flip)
        p = np.r_[p, p[-1] + q*_air_col(R*(1.-a*.096)) + D*_air_col(R*a*.069)]
        l = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    u = np.linspace(0.,1.,276)
    return np.column_stack([np.interp(u*l[-1],l,x) for x in p.T])

# A gust painted along each 3D path, with a loaded middle and two splitting hairs.
def gusts(name, paths, width=.5, speed=.16, color='#ffffff', power=1.1, alpha=.55, window=.34, seed=0, curl=1.):
    r = np.random.default_rng(seed); P, U, phase, rate, A = [],[],[],[],[]
    for i,p in enumerate(paths):
        w = width*r.uniform(.88,1.32); b = _air_scroll(p,w,curl*r.uniform(.71,1.15),(-1.)**i)
        u = np.linspace(0.,1.,len(b)); t = _air_unit(np.gradient(b,axis=0)); N = _air_unit(np.cross(t,UP)); B = np.cross(N,t)
        ph = (seed*.131+i*.273)%1.; pace = .99+.12*math.sin(i*4.32+seed*.35); q = (u*10.+ph*9.)
        for k,s in enumerate((0.,-1.,1.)):
            C = b + (B*_air_col(1.48+.59*np.sin(q)) + N*_air_col(.32*np.sin(q*1.57)))*_air_col(w*s*(1.-u**4))
            a = w*(.89,.21,.12)[k]*(.85+.15*np.sin(q*1.28))
            P.append(np.repeat(C[:,None,:],2,1)); U.append(np.stack([np.repeat(u[:,None],2,1),np.tile([-1.,1.],(len(b),1))],-1))
            A.append(a[:,None]*[-1.,1.]); phase.append(ph+k*.014); rate.append(pace)
    if not P: return None
    def make(t):
        q = now(t); u,v,_ = node(t,'ShaderNodeUVMap',0,True).split()
        h = (q['time']*speed*_air_a(t,'rate') + _air_a(t,'phase')).fract()*(1.+window*1.05)
        x = (h-u)/window; mask = smooth(t,0.,.15,x)*smooth(t,1.,.3,x)*smooth(t,0.,.06,u)*smooth(t,1.,.944,u)
        fiber = noise(t,vec(t,u*7.,v*10.,_air_a(t,'phase')*4.),1.,3,.6)
        edge = v.abs()+(fiber-.5)*.45+(1.-mask)*.85
        return _air_lace(t,C_(color),smooth(t,1.,.21,edge)*mask**.55*alpha*1.25,power*1.65)
    P = np.array(P); o = _air_skins(name,P,bare(name,make),np.array(U),phase=np.array(phase)[:,None,None],rate=np.array(rate)[:,None,None],a=np.array(A))
    tag(o,'tangent',_air_unit(np.gradient(P,axis=1)).reshape(-1,3),'FLOAT_VECTOR')
    g = Geo(name); d = g.at('tangent','FLOAT_VECTOR'); n = d._v('CROSS_PRODUCT',_air_cam(g)-g.pos).unit()
    g.move(offset=n*g.at('a')); return _air_eye(g.on(o))

# Bands of low stratus, interrupted at each (x,y,r) window. No horizontal cut against a hillside.
def mistlayer(name, box, z, height=18., holes=(), seed=0, color=None, strength=.58, drift=.5, far=False):
    x0,x1,y0,y1 = box; w,h = x1-x0,y1-y0; r = np.random.default_rng(seed)
    n = int(np.clip(w*h/height**2*.12,7,41 if far else 124)); x,y = r.uniform(x0,x1,n),r.uniform(y0,y1,n)
    a = ss(0.,.14,np.minimum(x-x0,x1-x)/w)*ss(0.,.12,np.minimum(y-y0,y1-y)/h)
    for u,v,R in holes: a *= ss(.82,1.61,np.hypot(x-u,y-v)/R)
    C = np.stack([x,y,z+height*r.uniform(-.31,.98,n)],-1); R = r.uniform(.4,1.,(n,2))*(min(w*.34,height*4.7),height)
    def make(t):
        q = now(t); b,top,rim,g = _air_depth(t,q['time'],.112*drift)
        col = q['fog'] if color is None else vec(t,*C_(color))
        c = col * (.76+top*.3+rim*.21+(g-.5)*.17)
        return _air_lace(t,c,b*_air_a(t)*smooth(t,.25,1.24,_air_a(t,'reach')))
    return _air_heaps(name,C,R,.54,a*strength,seed,rate=.078*drift,drift=drift*.62,reflect=True,far=far,mat=bare(name,make))

# A sky plate follows translation only. Azimuth and altitude in degrees, angular radius in radians.
def _air_disc(name, sky_, radius, mat, extent):
    d = _air_unit([i.default_value for i in dial['sun'].inputs]) if sky_ is None else heading(*sky_)
    x = _air_unit(np.cross(d,UP)); Z = np.cross(x,d); a = np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*extent
    P = d + (x*a[:,:1] + Z*a[:,1:])*math.tan(radius)
    o = _air_eye(mesh(name,P*7800.,[(0,1,2,3)],mat,False,a),True)
    o.constraints.new('COPY_LOCATION').target = cam; return o

# A rose-gold solar disc with a brush fan of unequal lengths. Use a zero-strength world disc.
def sundisc(name, sky=None, radius=.023, color='#ffbf69', power=9., rays=1., seed=0):
    def make(t):
        p = node(t,'ShaderNodeUVMap',0,True); x,y,_ = p.split(); r = p.len(); a = y._m('ARCTAN2',x)
        n = noise(t,p,2.,4,.6); f = noise(t,p.unit()*12. + float(seed),1.,3,.58)
        long = ((a*6.+.81).sin()*.5+.5)**11. + .64*((a*16.-.34).sin()*.5+.5)**16.
        edge = (r - 1.).max(0.); brush = (long*.36 + f**4.) * (edge*-.63).exp() * (.51+n*.79)
        c = mix(t,.22 + y*.42 + n*.28, C_(color), (1.,.92,.67))
        mask = smooth(t,1.035,.96,r + (n-.5)*.024)
        return _air_lace(t,c,(mask*power + smooth(t,6.,2.,r)*(.9*(edge*-1.62).exp()+rays*brush*.67)),add=True)
    return _air_disc(name,sky,radius,bare(name,make),6.)

# A travelling capillary wave train in each cell. Both ends of its life are flat.
def _air_circles(t, P, T, scale):
    n = t.nodes.new('ShaderNodeTexVoronoi'); put(t,n.inputs['Vector'],P*(1.,1.,0.)); put(t,n.inputs['Scale'],scale)
    d = E(t,n.outputs['Distance']); ph = E(t,n.outputs['Color'],True).split()[0]
    k = (T*(1.12+.63*ph)+ph*43.).fract(); gap = k*.43-d
    a = smooth(t,.0,.042,k)*smooth(t,1.,.27,k)*smooth(t,.49,.23,d)
    return (gap*105.).sin() * smooth(t,-.027,.008,gap) * smooth(t,.19,.014,gap) * a

# Water in metres. Preserve the old foam attribute; 'still' is a moving surface, 'lake' a mirror.
def water(name, deep='#0b2a30', ripple=.5, size=1., flow=(0.,0.), rough=.05, foam='#cfe0dc', calm=0., glint=.5,
          kind='still', rainfall=0., far=False):
    d,S_ = _air_axes(flow); speed = math.hypot(*flow[:2]); size = max(.001,size)
    amp = ripple*{'lake':.111,'puddle':.04,'canal':.58,'sea':1.22}.get(kind,1.)
    def make(t):
        q = now(t); T = q['time']; p = where_(t)[0]; x = p.dot(tuple(d))/size; y = p.dot(tuple(S_))/size
        u = x - speed*T/size; a,b,c = _air_warp(t,vec(t,u*.029,y*.044+T*.009,0.))
        m,n,h = _air_warp(t,vec(t,u*.116+T*.014 + a*.069,y*.193 + T*.026 + b*.08,0.))
        gust = smooth(t,.21,.74,b); k = (.68-.47*calm + (.21+.42*calm)*gust)*amp*size
        distance = node(t,'ShaderNodeCameraData','View Distance')
        near = smooth(t,173.*size,18.*size,distance)
        height = ((a-.5)*.135 + (c-.5)*.017 + (m-.5)*.033 + (h-.5)*(.001+.0038*near))*k
        f = _air_a(t,'foam'); lines = val(t,0.)
        if kind=='river' or (speed and kind=='still'):
            g,w,_ = _air_warp(t,vec(t,u*.057+T*-.024,y*.54 + a*.29 + m*.06,0.))
            lines = smooth(t,.079,.007,(g-.5).abs())*smooth(t,.38,.78,w)*smooth(t,.22,.65,a)
            height = height + (g-.5)*.007*k
        if kind=='sea':
            f = f.max((_air_a(t,'air_cap')*(.91+1.12*(a-.37)+.68*(n-.48))).sat())
        if rainfall:
            rings = _air_circles(t,p,T,2.3)
            if not far: rings = rings + _air_circles(t,p+3.27,T*.91,3.63)*.78
            height += rings*.008*rainfall*near
        froth = smooth(t,.23,.85,f*.89 + (n-.5)*1.58 + (h-.5)*1.27) * smooth(t,.01,.21,f)
        color = mix(t,.27*(1.-b)+.18*m, C_(deep), tuple(v*2.05 for v in C_(deep)))
        color = mix(t,(lines*.19 + f*.13 + froth*.84).sat(),color,C_(foam))
        spec = glint*(1.-froth*.54); roughness = (rough + .017*n + froth*.59).min(.88)
        return pbr(t,color,roughness,height,coat=.07 if kind!='puddle' else .31,spec=spec)
    return material(name,make)

# Four dispersive swells steepen towards the crest. Move the water, not just its normal.
def _air_swell(o, direction, size, height, seed, far):
    r = np.random.default_rng(seed); yaw = yaw_to(_air_axes(direction)[0]); g = Geo(o.name); T = g.T
    off, lifted = vec(g.t,0.,0.,0.),0.
    for L,A,turn in ((23.,.63,-.11),(14.,.27,.37),(9.,.24,-.43),(5.1,.105,.72))[:3 if far else 4]:
        d = (math.cos(yaw+turn),math.sin(yaw+turn),0.); k = math.tau/(L*size)
        ph = g.pos.dot(d)*k + r.uniform(0.,math.tau) - T*math.sqrt(k*9.81)
        y = ph.sin(); lifted = lifted + (y+.18*y*y)*A
        off = off + vec(g.t,*d)*(ph+1.571).sin()*(A*.69*height)
    g.geo = g.n('GeometryNodeStoreNamedAttribute',{'Geometry':g.geo,'Name':'air_cap','Value':smooth(g.t,.587,1.255,lifted)},data_type='FLOAT').outputs[0]
    g.move(offset=off+vec(g.t,0.,0.,height*lifted)); return g.on(o)

# Foam on a very thin skin: grain at the leading edge, transparent pockets aft.
def _air_white(name, color, flow, speed=1., ring=False):
    def make(t):
        q = now(t); T = q['time']*speed; p = where_(t)[0] - vec(t,*flow)*T
        x,y,_ = node(t,'ShaderNodeUVMap',0,True).split()
        a,b,g = _air_warp(t,p*.21); f = _air_a(t)
        if ring:
            u = (x*4.59 - T*.41 + .41*(a-.5)).fract(); f = f * (.25 + .87*smooth(t,.18,.005,(u-.5).abs()))*(.4+b*.9+(g-.5)*.51)
        thread = smooth(t,.34,.67,b*.57 + g*.42 + f*.48 - .24)
        c = mix(t, (a*.6 + g*.47).sat(),tuple(v*.51 for v in C_(color)),C_(color))
        return _air_lace(t, c*(q['above']*.83+q['cloudLit']*.49), thread*f)
    return bare(name,make)

# A bow curl and paired tapering trains peel away from every stone downstream.
def _air_wakes(name, stones, z, d, s, flow, seed, color):
    r = np.random.default_rng(seed); P,A,U = [],[],[]
    u,v = np.meshgrid(np.linspace(0.,1.,65),np.linspace(-1.,1.,5),indexing='ij')
    for i,(x,y,R) in enumerate(stones):
        for sg in (-1.,1.):
            for j in range(3):
                a = np.minimum(u/.48,1.)*2.12; b = np.maximum(u-.48,0.)*1.92
                g = np.sin(u*19+i*3+j)*.088 + np.sin(u*34+sg)*.044 + .04*np.cos(11.*u+sg)
                w = (1.055+.21*j + g + v*.182/(1+j))
                X = -np.cos(a)*w + b*(2.8+j*.51); Y = np.sin(a)*w + .46*b**2 - .46*b + np.sin(b*6.+i)*b*.13
                P.append((x,y,z+.009) + (d*_air_col(X) + sg*s*_air_col(Y))*R)
                A.append((1.-v**2)*ss(1.,.36,u)*ss(-.015,.03,u)*r.uniform(.61,1.)/(1.+j*.36))
                U.append(np.stack([u,v],-1))
    return _air_eye(_air_skins(name,np.array(P),_air_white(name,color,(*flow[:2],0.)),np.array(U),a=np.array(A)))

# A channel, mirror, canal or open sea at altitude z. stones are existing waterline circles (x,y,r).
def watersheet(name, box, z=0., kind='river', step=None, stones=(), flow=None, swell=.77, seed=0, far=False, **finish_):
    if flow is None: flow = {'river':(.18,-1.15),'sea':tuple(WIND[:2]*.77),'canal':(.03,-.12)}.get(kind,(0.,0.))
    d,s = _air_axes(flow); dx,dy = box[1]-box[0],box[3]-box[2]
    if step is None: step = (.41 if kind=='sea' else .22 if len(stones) else max(dx,dy))*(2.4 if far else 1.)
    step = max(step,math.sqrt(dx*dy/(130000 if far else 540000)))
    x,y = np.meshgrid(np.linspace(*box[:2],max(2,1+int(dx/step))), np.linspace(*box[2:],max(2,1+int(dy/step))))
    foam = np.zeros_like(x)
    for a,b,R in stones:
        X = ((x-a)*d[0]+(y-b)*d[1])/R; Y = abs((x-a)*s[0]+(y-b)*s[1])/R
        e = np.exp(-((np.hypot(X,Y)-.97)/.33)**2)
        k = ss(.3,1.16,X)*ss(4.,.7,X)*np.exp(-((Y-.89+.16*(X-1.))/.48)**2)
        foam = np.maximum(foam,e+.68*k)
    mat = water(name,flow=flow,kind=kind,far=far,**finish_)
    o = skin(name,np.stack([x,y,np.full_like(x,z)],-1),mat,{'foam':foam},True)
    if kind=='sea': _air_swell(o,flow,finish_.get('size',1.),swell,seed,far)
    elif len(stones) and not far: _air_wakes(name+' | current',stones,z,d,s,flow,seed,finish_.get('foam','#cfe0dc')).parent = o
    return o

# Flaky slate at water level. Damp below the tide mark, moss high on horizontal ledges.
def _air_riverstone(name, level):
    def make(t):
        p,up = where_(t); z = p.split()[2]-level; a,b,g = _air_warp(t,p*.52)
        grit = noise(t,p,6.,4,.64); k = noise(t,p*(1.,1.,.23),1.36,5,.65)
        stain = smooth(t,.014,.091,(k-.42).abs()); dry = smooth(t,.0,.56,z + (grit-.5)*.23)
        green = smooth(t,.62,.94,up+.39*(a-.48)+.67*(grit-.48))*dry
        c = mix(t,(k+b*.32-.22).sat(),(.002,.005,.009),(.055,.071,.069))*(.4+stain*.49)*(.58+grit*.91)
        tide = smooth(t,.042,.0,(z-.25+(k-.5)*.21).abs())
        c = mix(t,green,c,mix(t,g,(.024,.044,.007),(.21,.23,.03)))*(.6+dry*.36+tide*.35)
        return pbr(t,c,.225+dry*.21+green*.33,.023*k+.009*grit-.003*(1.-stain)+green*.016,spec=.26)
    return material(name,make)

# Wet basalt: flaked crowns on jointed, leaning blocks. Radii xyz are half extents.
def _air_basalt(name, C, R, mat, seed, yaw=0., far=False):
    C,R = np.asarray(C,float).reshape(-1,3),np.asarray(R,float).reshape(-1,3); n = len(C)
    r = np.random.default_rng(seed); m,l = (9,17) if far else (18,33)
    a,b = np.meshgrid(np.linspace(0,math.tau,l),np.linspace(-math.pi/2,math.pi/2,m))
    wave = lambda x: np.sign(x)*np.abs(x)**.57
    X,Y,Z = wave(np.cos(a)*np.cos(b)),wave(np.sin(a)*np.cos(b)),wave(np.sin(b))
    X[[0,-1]] = Y[[0,-1]] = 0.
    t = r.uniform(0.,11.,(n,1,1)); U = X + .075*t*Z; V = Y+t
    v = fbm3(U*1.8,V*1.9,Z*.91,3,seed); joint = fbm3(U*4.7,V*4.7,Z*1.6,3,seed+6)
    k = 1.+v*.32+joint*.118-Z*.13; y = Y*k + r.normal(0,.14,(n,1,1))*Z; x = X*k + r.normal(0,.14,(n,1,1))*Z
    cap = np.minimum(1.,np.minimum(R[:,0],R[:,1])/R[:,2])[:,None,None]
    h = Z + (v*.106 + joint*.09 + X*r.normal(0,.155,(n,1,1)))*cap
    a = np.broadcast_to(yaw,(n,))[:,None,None]; x = x*R[:,0,None,None]; y = y*R[:,1,None,None]
    P = np.stack([x*np.cos(a)-y*np.sin(a),y*np.cos(a)+x*np.sin(a),h*R[:,2,None,None]],-1) + C[:,None,None,:]
    return _air_skins(name,P[:,:,::-1],mat,cav=np.clip(.53+v*.42+joint*.33,.12,1.)[:,:,::-1])

# Source-water crossing a broken sill. v is elapsed flight time, so the stream stretches as it falls.
def _air_leap(u,v,lip,D,X,H,width,reach,seed,layer):
    cross = fbm2(u*3.3,0.*v+seed*.13,3,seed+9); thin = fbm2(9.*u,v*.55,3,seed+5)
    k = np.maximum(0.,v); rate = 1.+.29*cross + .105*thin + layer*.046
    p = u+.016*np.sin(8.*u+seed) + .032*thin
    notch = ss(.186,.054,abs(p-.092)); struck = ss(.499,.61,v)*notch
    spread = ss(.43,1.,v)*(.53+.81*layer)
    x = width*(p*(1.+.19*spread) + .018*k*np.sin(k*14.+u*11.+seed) + .074*struck*np.tanh((p-.092)*41.))
    y = reach*(v*rate + cross*.13 + .106*struck + .046*spread*thin)
    z = -H*k**2 + width*(.024*cross + thin*.009 + .01*layer) + .087*struck*reach
    c = fbm2(u*3.25 + layer*1.05, v*.61, 3, seed+7)
    bands = (.46+.54*ss(-.32,.37,c)) * (.52+.48*ss(-.41,.12,thin))
    groove = ss(.038,.085,abs(p+.27+cross*.13))*ss(.011,.039,abs(p-.343))
    fade = (1.-.35*k)*bands*(1.-.97*notch*ss(.52,.598,v)*ss(.904,.64,v))
    fade *= 1.-.93*(1.-groove)*ss(-.16,.24,v)
    return lip + X*_air_col(x) + D*_air_col(y) + UP*_air_col(z), fade

# Sheets of pearly aerated water: bands break up and catch more light below the lip.
def _air_silk(name, H, width, strength, strand):
    def make(t):
        q = now(t); u,v,_ = node(t,'ShaderNodeUVMap',0,True).split(); run = v - q['time']*math.sqrt(4.905/H)
        p = vec(t,u*width*.37,run*H**.5*.39,0.)
        a,b,g = _air_warp(t,p); x,y,w = _air_warp(t,p*(4.,2.6,1.)+vec(t,a,b,0.)*.17)
        k = a*.46 + g*.24 + y*.3; f = _air_a(t); white = smooth(t,.21,.79,k + v*.09 + (f-.41)*.41)
        hue = mix(t, white, (.024,.115,.146),(.87,.97,1.)) * (.71+.34*b+.2*w)
        if strand: alpha = smooth(t,.19,.73,k*.66 + f*.45 + w*.14)*f
        else: alpha = smooth(t,.28,.76,f*.57 + k*.71 - v*.07) * smooth(t,0.,.34,f)
        col = hue*(q['above']*.41 + q['cloudLit']*.51)
        return _air_lace(t,_air_fog(t,col,q),alpha*strength)
    return bare(name,make)

# Small oscillations advance with the falling water, not at constant speed down the cliff.
def _air_flume(o,uv,H,w,d,s):
    tag(o,'run',uv[:,1]); tag(o,'across',uv[:,0]); g = Geo(o.name)
    x,v = g.at('across'),g.at('run'); L = v-g.T*math.sqrt(4.905/H)
    k = smooth(g.t,-.05,.64,v)*min(.32,w*.017)
    off = vec(g.t,*s)*((L*18.+x*26.).sin()*.67 + (x*91.-L*33.).sin()*.35)
    g.move(offset=(off + vec(g.t,*d)*(L*26.+x*15.).sin()*.63)*k); g.on(o)
    return o

# Beads flying free on both sides of the main drop, stretched along their fall.
def _air_freerun(name, lip, d, s, H, w, D, seed):
    n = int(np.clip(46.*H,870,5300)); r = np.random.default_rng(seed); u = r.uniform(-.54,.54,n)
    base = lip+_air_col(w*u)*s; o = dots(name,base)
    tag(o,'phase',r.random(n)); tag(o,'drift',r.normal(0.,.048*w,n)); tag(o,'speed',r.normal(1.13,.13,n))
    tag(o,'droplet',r.uniform(.0007,.0065,n)*min(w*.12,1.12)); g = Geo(name)
    k = (g.at('phase')+g.T*math.sqrt(4.905/H)).fract(); k2 = k*k
    a = g.at('droplet')*smooth(g.t,.09,.47,k)*smooth(g.t,1.,.92,k)
    g.move(offset=vec(g.t,*d)*(k*D*g.at('speed')) + vec(g.t,*s)*g.at('drift')*k2 - vec(g.t,0.,0.,k2*H))
    g.dress(_air_drop(),val(g.t,0.),vec(g.t,0.,0.,0.),vec(g.t,a,a,a*(1.+k*4.)))
    return _air_eye(g.on(o))

# One wrinkled skirt of water, with smaller free strands standing in front of it.
def _air_curtain(name, lip, H, width, d, s, reach, seed, layers, strength, far):
    r = np.random.default_rng(seed); n = 66 if far else int(np.clip(H*3.1,123,358))
    m = 63 if far else int(np.clip(width*14,131,323)); v,u = np.meshgrid(np.linspace(-.28,1.015,n),np.linspace(-.5,.5,m),indexing='ij')
    P,f = _air_leap(u,v,lip,d,s,H,width,reach,seed,0.)
    f = np.maximum(f,.88*ss(.14,-.09,v))*ss(.51,.369,abs(u))*ss(1.012,.89,v)
    uv = np.stack([u,v],-1).reshape(-1,2)
    o = mesh(name,P.reshape(-1,3),grid(n,m),_air_silk(name,H,width,strength,False),True,uv,{'a':f.ravel()})
    _air_eye(o,True)
    if not far: _air_flume(o,uv,H,width,d,s)
    if layers>1:
        n_ = (6 if far else 17)*(layers-1); v,u = np.meshgrid(np.linspace(-.075,1.009,n),np.linspace(-1.,1.,5),indexing='ij')
        center = r.uniform(-.503,.503,(n_,1,1)); w = r.uniform(.004,.054,(n_,1,1)); layer = r.uniform(.34,2.5,(n_,1,1))
        x = center + w*u*(1.+.23*np.sin(v*24+center*91.)) + .014*np.sin(v*6.+center*35.)
        P,f = _air_leap(x,v,lip,d,s,H,width,reach,seed,layer)
        v = np.broadcast_to(v,x.shape); A = ss(0.,.36,f)*(.33+f*.7)*(1.-u**2)*ss(-.06,.16,v)*ss(1.,.87,v)
        O = _air_skins(name+' | lace',P,_air_silk(name+' | lace',H,width,strength,True),np.stack([x+layer*3.,v],-1),a=A)
        _air_eye(O,True).parent = o
        if not far: _air_flume(O,np.stack([x,v],-1).reshape(-1,2),H,width,d,s)
    return o

# Sills under the approach, wet side cheeks and a shelf splitting one tongue of the fall.
def _air_sill(name, lip, H, w, d, s, D, seed, far):
    r = np.random.default_rng(seed); angle = yaw_to(s); C,R = [],[]
    def block(x,y,top,rx,ry,h):
        C.append(lip + s*x + d*y + UP*(top-h)); R.append((rx,ry,h))
    for x in np.linspace(-.64,.64,12):
        cap_ = (.073 if abs(x)>.49 else -.087)*w
        block(x*w,-D*.52,cap_ + .035*w*r.normal(),w*.14,D*.54,H*.58)
    for x in (-.39,.083,.31): block(x*w,-.068*D,w*r.uniform(.02,.071),w*.057,.149*D,w*.19)
    for i in range(21):
        j = (-1)**i; x = r.uniform(.56,.87)*w; top = -H*r.uniform(.01,.91)
        block(j*x,r.uniform(.01,.39)*D,top,w*r.uniform(.066,.21),D*.51,(H+top)*.61)
    block(.09*w,.31*D,-H*.315,w*.098,.39*D,H*.41)
    block(.154*w,.24*D,-H*.39,w*.157,.47*D,H*.36)
    block(.094*w,.614*D,-H*.285,w*.119,.196*D,H*.041)
    mat = _air_riverstone(name+' | basalt',lip[2]-H)
    return _air_basalt(name,C,R,mat,seed,angle,far)

# Reusable splinters of air and water, oriented along local z.
def _air_drop(color='#d0f1ff', power=1.):
    k = ('drops',str(color),power)
    if k not in _air_cache:
        c = collection('Air | drops'); m = bare('Air | drops',lambda t: emit(t,now(t)['cloudLit']*C_(color),power))
        a = np.arange(4)*math.pi*.5; v = np.vstack([np.column_stack([np.cos(a),np.sin(a),a*0]),(0,0,1.9),(0,0,-1.)])
        f = [(j,(j+1)%4,4) for j in range(4)] + [((j+1)%4,j,5) for j in range(4)]
        _air_eye(mesh('Bead',v,f,m,where=c)); _air_cache[k] = c
    return _air_cache[k]

# Water drops leave the surface in arcs and vanish at the second contact.
def _air_spray(name, at, travel, up, radii, seed=0, color='#d0f1ff', power=1.):
    n = len(at); r = np.random.default_rng(seed); o = dots(name, at)
    tag(o,'arc',travel,'FLOAT_VECTOR'); tag(o,'loft',up); tag(o,'phase',r.random(n)); tag(o,'r',radii)
    g = Geo(name); h = g.at('loft'); v = g.at('arc','FLOAT_VECTOR'); u = (g.T*(1.226/h.max(.005)**.5) + g.at('phase')).fract()
    size = g.at('r') * smooth(g.t,0.,.063,u) * smooth(g.t,1.,.78,u)
    g.move(offset=v*u + vec(g.t,0.,0.,4.*u*(1.-u)*h))
    g.dress(_air_drop(color,power),val(g.t,0.),vec(g.t,0.,0.,0.),vec(g.t,size,size,size*(1.+(u-.5).abs()*1.4)))
    return _air_eye(g.on(o))

# A local pool just under the shared waterline, foam circulating on top and breaking at the edge.
def _air_pool(name, c, w, d, s, seed, pool, far):
    R = .59*w; a,u = np.meshgrid(np.linspace(0.,math.tau,211),np.linspace(.001,1.,45))
    x,y = u*np.cos(a), u*np.sin(a); v = fbm2(x*2.7,y*2.7,4,seed+25)
    P = c + (s*_air_col(x) + d*_air_col(y*.56)) * _air_col(R*(1.55+.29*v))
    if pool:
        F = ss(.89,.27,u+.19*v); skin(name+' | plunge',P-UP*.028,water(name+' | plunge','#0a3b42',.49,.62,tuple(d[:2]*.67)),{'foam':F},True)
    f = np.clip(ss(1.,.49,u+.34*v)+ss(.71,.15,u)*.7,0,1)
    P[...,2] += .014 + f**3*(.044 + .078*v)
    o = mesh(name,P.reshape(-1,3),grid(*x.shape)[:,::-1],_air_white(name,'#d9fcfc',(.0,.0,.0),ring=True),True,np.stack([u,a],-1).reshape(-1,2),{'a':f.ravel()})
    return _air_eye(o)

# Breaking fans at the line of impact. Droplets are born inside the crests.
def _air_rebound(name,c,w,d,s,L,seed):
    r = np.random.default_rng(seed); n = 47
    v,u = np.meshgrid(np.linspace(0.,1.,21),np.linspace(-1,1,5),indexing='ij')
    R = lambda a,b: r.uniform(a,b,(n,1,1))
    x = R(-.48,.48)*w + L*(R(-.97,.97)*v + R(.025,.23)*(1.+v)*u)
    y = L*(R(-.22,.26) + v*R(.57,2.03))
    z = L*(4.*v*(1.-v)*R(.136,.92))
    P = c + s*_air_col(x) + d*_air_col(y) + UP*_air_col(z)
    uv = np.stack([np.broadcast_to(u,x.shape)*.07+R(0.,3.),np.broadcast_to(v,x.shape)],-1)
    A = R(.41,.93)*(1.-u**2)*ss(1.,.08,v)
    return _air_eye(_air_skins(name,P,_air_silk(name,L,L,1.,True),uv,a=A))

# Impact plumes form on the splitter as well as the pool; surround each with real drops.
def _air_impact(name,c,w,d,s,H,seed,far):
    r = np.random.default_rng(seed); L = float(min(w*.19,H*.12)); n = 11 if far else 27
    C = c + _air_col(r.uniform(-.51,.51,n)*w)*s + _air_col(r.uniform(-.42,.71,n)*L)*d + _air_col(r.uniform(.06,.52,n)*L)*UP
    R = r.uniform(.48,1.26,(n,2))*(L*1.34,L*.81)
    mist = _air_heaps(name+' | burst',C,R,r.uniform(.34,.91,n),r.uniform(.14,.37,n),seed,rate=.67,drift=1.94,far=far)
    if not far:
        n = 3100; a = r.uniform(0.,math.tau,n); x = r.uniform(-.47,.47,n); h = (.04 + r.random(n)**2)*L
        B = c+_air_col(x*w)*s + _air_col(r.normal(.01,.27,n)*L)*d
        travel = (d*_air_col(np.cos(a)+.47) + s*_air_col(np.sin(a)))*_air_col(r.uniform(.32,2.8,n)*h)
        _air_spray(name+' | spray',B,travel,h,r.uniform(.0011,.0057,n)*L,seed).parent = mist
        _air_rebound(name+' | spindles',c,w,d,s,L,seed).parent = mist
    return mist

# Cascade from lip (centre of the sill) down to an absolute water level. Travel along out.
def fall(name, lip, down, width, out=(0,-1), seed=0, throw=6., layers=3, strength=1., rock_=True, pool=True, far=False):
    lip = np.asarray(lip,float); H = lip[2]-down; d,s = _air_axes(out); c = lip + throw*d - H*UP
    o = _air_curtain(name,lip,H,width,d,s,throw,seed,layers,strength,far)
    if rock_: _air_sill(name+' | ledges',lip,H,width,d,s,throw,seed+1,far).parent = o
    _air_pool(name+' | churn',c,width,d,s,seed,pool,far).parent = o
    _air_impact(name,c,width,d,s,H,seed+2,far).parent = o
    if not far:
        _air_freerun(name+' | rain',lip,d,s,H,width,throw,seed+62).parent = o
    r = np.random.default_rng(seed+16); n = 6 if far else 14; k = r.uniform(.15,1.,n); h = min(H*.27,width*1.22)
    p = c + _air_col(r.uniform(-.57,.57,n)*width)*s + _air_col(k*h)*(.89*UP+.44*WIND+.54*d)
    _air_heaps(name+' | drift',p,r.uniform(.24,.68,(n,2))*h,.69,(1.-k*.71)*.28,seed+61,rate=.22,drift=2.7,far=far).parent = o
    if rock_:
        hit = lip + d*(throw*.624)+s*(width*.09)-UP*(H*.285)
        spill = hit + d*(throw*.107) - s*(width*.015)
        _air_curtain(name+' | split',spill,H*.715,width*.221,d,s,throw*.44,seed+34,2,strength*.85,far).parent = o
        _air_impact(name+' | break',hit,.19*width,d,s,H*.19,seed+4,far).parent = o
    return o

# Sun gaps elongated along down. Rays turn about their axis to survive a fly-by.
def shafts(name, spots, down, length, width, color='#ffe9b8', power=.22, eye=(0,0,0), seed=0):
    r = np.random.default_rng(seed); d = _air_unit(down); P,U,A,W_ = [],[],[],[]
    u,v = np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,19))
    for j,at in enumerate(spots):
        n = _air_unit(np.cross(d,np.subtract(eye,at))); L = length*r.uniform(.83,1.16); w = width*r.uniform(.57,1.3)
        for i in range(3):
            C = np.asarray(at) + (r.uniform(-.64,.64)*w*n if i else 0.)
            P.append(C+d*_air_col(v*L)); W_.append(u*w*(.48,.075,.031)[i]*(1.+.71*v))
            U.append(np.stack([u,v],-1)); A.append((1.-u*u)**1.25*ss(0.,.08,v)*ss(1.,.46,v)*r.uniform(.43,1.)*(1.,.61,.38)[i])
    if not P: return None
    def make(t):
        T = now(t)['time']; u,v,_ = node(t,'ShaderNodeUVMap',0,True).split()
        a,b,_ = _air_warp(t,vec(t,u*.45 + .019*T,v*.66 - .047*T,0.))
        p = where_(t)[0]; k = noise(t,p*.129 - vec(t,*WIND)*T*.12,1.,3,.58)
        return _air_lace(t,C_(color),_air_a(t)*(.43 + a*.52+b*.28)*(.46+k*1.02),power,True)
    o = _air_skins(name,np.array(P),bare(name,make),np.array(U),a=np.array(A),turn=np.array(W_))
    g = Geo(name); side = (_air_cam(g)-g.pos)._v('CROSS_PRODUCT',tuple(d)).unit(); g.move(offset=side*g.at('turn'))
    return _air_eye(g.on(o))

# One paper-thin thing carried on the wind. Cross ribs and backlighting catch its changing angle.
def _air_blade(kind):
    key = ('flight',kind)
    if key in _air_cache: return _air_cache[key]
    def make(t):
        u,v,_ = node(t,'ShaderNodeUVMap',0,True).split(); tint = inst(t,'tip')
        if kind=='leaf': rib = .14*(u*21.).sin().abs() + .37*smooth(t,.063,.013,u.abs())
        else: rib = .15*smooth(t,.94,.98,(u*18.).sin())
        c = tint*(.51 + .53*v + rib); return surface(t,c,.52,through=.53,thin=(1.39,1.47,1.42),emit=c*.15)
    mat = material('Air | '+kind,make); col = collection('Air | '+kind)
    r = np.random.default_rng(117)
    for j in range(3):
        u,v = np.meshgrid(np.linspace(-1.,1.,17),np.linspace(.004,1.,10))
        if kind=='petal':
            X = u*np.sin(v*1.99)**.62*.417*(1.-.13*v**5)
            Y = v*(1.-.21*abs(u)**3-.14*ss(.24,0.,abs(u))*v**1.5)
        else:
            a = u*1.09; k = (.84+.08*np.cos(a*5.)+.07*np.cos(a*13.)-.18*ss(.26,0.,abs(u)))
            X = np.sin(a)*k*v*(.16+.84*ss(.15,.37,v)); Y = np.cos(a)*k*v
        Z = (.29*u*u+.06*np.cos(u*14.))*v + v*v*r.uniform(-.44,.31)
        points = np.stack([X,Y-.41,Z],-1) * (.046 if kind=='petal' else .112)
        mesh(kind,points.reshape(-1,3),grid(*u.shape)[:,::-1],mat,True,np.stack([u,v],-1).reshape(-1,2),where=col)
    if kind=='leaf':
        for j in range(2):
            v = LV.copy(); v[:,2] += v[:,0]**2*r.uniform(-.18,.31)
            mesh('Red maple',v*.092,LF,mat,False,v[:,:2],where=col)
    _air_cache[key] = col; return col

# Particle seeds live in world space, with a gentle fade at all six faces before wrapping.
def _air_field(name,n,col,at,box,velocity,tints,size,seed,flutter=.5,spin=1.,floor=None,near=(.31,.87),rain_=False):
    if n<=0: return None
    r = np.random.default_rng(seed); L = np.asarray(box,float); A = r.uniform(-.5,.5,(n,3))*L
    o = dots(name,A); tag(o,'birth',A,'FLOAT_VECTOR'); tag(o,'phase',r.uniform(0.,math.tau,n)); tag(o,'size',r.uniform(*size,n))
    tag(o,'slow',r.uniform(.78,1.21,n)); tag(o,'pick',r.integers(0,len(col.objects),n),'INT')
    tag(o,'turn',r.uniform(-1.,1.,(n,3)),'FLOAT_VECTOR'); colors = [C_(c) for c in tints]
    tag(o,'tip',np.array(colors)[r.integers(0,len(colors),n)],'FLOAT_COLOR')
    g = Geo(name); T,ph = g.T,g.at('phase'); eye = _air_cam(g); c = eye if at is None else vec(g.t,*at)
    base = g.at('birth','FLOAT_VECTOR') + vec(g.t,*velocity)*(T*g.at('slow'))
    if at is None: base -= c
    rotor = T*1.47 + ph; bend_ = (rotor*.73+ph).sin()
    if flutter:
        gust = (T*1.49 + base.dot(tuple(WIND))*.173).sin(); k = (T*.53+ph*.21).sin()
        base += (vec(g.t,*WIND)*(gust*1.7+k) + vec(g.t,rotor.sin(),bend_,(T*1.79+ph).sin()*.78+gust*.62))*flutter
    u = ((base*tuple(1./L)+.5)._v('FRACTION')-.5); P = c + u*tuple(L)
    x,y,z = [v.abs() for v in u.split()]; d = (P-eye).len()
    k = smooth(g.t,.5,.415,x.max(y).max(z))*smooth(g.t,*near,d)*g.at('size')
    if floor is not None: k = k*smooth(g.t,floor,floor+(.44 if rain_ else .15),P.split()[2])
    if rain_:
        rot = vec(g.t,*Vector(velocity).to_track_quat('-Z','Y').to_euler())
    else:
        rot = g.at('turn','FLOAT_VECTOR')*(ph + T*spin) + vec(g.t,bend_,(T+ph).sin(),0.)
    g.move(position=P); g.dress(col,g.at('pick','INT'),rot,k); return g.on(o)

# Cherry petals shed in small rising eddies, at a tree or following the eye.
def petals(name, at=None, n=570, box=(21,16,14), tints=('#ffb2bd','#fff1e5','#f86a92'), size=(.71,1.48), seed=0, floor=None):
    return _air_field(name,n,_air_blade('petal'),at,box,WIND*1.29-UP*.53,tints,size,seed,.46,2.9,floor)

# Turning ginkgo fans and seven-point maples, in a fixed grove or following the eye.
def leaves(name, at=None, n=270, box=(32,26,19), tints=('#ffad17','#ba2514','#ef5331'), size=(.72,1.32), seed=0, floor=None):
    return _air_field(name,n,_air_blade('leaf'),at,box,WIND*2.1-UP*.95,tints,size,seed,.72,2.3,floor)

# Tiny motes concentrated in a shaft; their glints are brief even when the air is still.
def pollen(name, at=None, n=940, box=(14.,9.,12.), color='#ffe193', size=(.0017,.009), seed=0):
    key = ('pollen',str(color))
    if key not in _air_cache:
        def make(t):
            flash = (now(t)['time']*2.+rnd(t)*13.).sin()*.5+.5
            return emit(t,inst(t,'tip'),.5+flash**3.*4.5)
        v,f = ball_(4,5); c = collection('Air | pollen')
        _air_eye(mesh('Anther',v*2.,f[:,::-1],bare(name,make),where=c)); _air_cache[key] = c
    return _air_field(name,n,_air_cache[key],at,box,WIND*.22-UP*.12,(color,),size,seed,.13,0.)

# A soft corona is a separate object so the sphere of light can live inside a paper shade.
def _air_halo(name, at, radius, color, power):
    def make(t):
        r = node(t,'ShaderNodeUVMap',0,True).len()
        return _air_lace(t,C_(color),smooth(t,1.,.04,r)**3. + .76*(r*-9.).exp(),power,True)
    uv = np.array([(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)])
    o = mesh(name,np.column_stack([uv,np.zeros(4)])*radius,[(0,1,2,3)],bare(name,make),False,uv)
    o.location = at; c = o.constraints.new('DAMPED_TRACK'); c.target = cam; c.track_axis = 'TRACK_Z'
    return _air_eye(o)

# Scatter along a truncated cone, fading both ends. watts adds a matching practical spotlight.
def cone_of_light(name, at, to, r0, r1, color, power, watts=0.):
    a,b = np.asarray(at,float),np.asarray(to,float); d = _air_unit(b-a); L = np.linalg.norm(b-a)
    s = _air_unit(np.cross(d,UP)); z = np.cross(s,d); m = 39
    v,u = np.meshgrid(np.linspace(0.,1.,17),np.linspace(0.,math.tau,m),indexing='ij'); R = r0+v*(r1-r0)
    P = a + _air_col(v)*(b-a) + (s*_air_col(np.cos(u)) + z*_air_col(np.sin(u)))*_air_col(R)
    def make(t):
        p = where_(t)[0]; q = now(t); view = node(t,'ShaderNodeNewGeometry','Incoming',True)
        dot = node(t,'ShaderNodeNewGeometry','Normal',True).dot(view).abs()
        beam = smooth(t, .03,.93,dot)**1.25
        n = noise(t,(p-vec(t,*WIND)*q['time']*.42)*(.69/max(.18,r1)),1.,4,.62)
        return _air_lace(t,C_(color),_air_a(t)*beam*(.38+n*1.36),power*.63,True)
    if watts:
        spot(name+' | source',at,to,watts,color,max(.027,r0),math.degrees(math.atan2(r1,L))*2.1)
    return _air_eye(skin(name,P,bare(name,make),{'a':ss(0.,.042,v)*(1.-v)**1.54}))

# Warm pool from a lantern or window. The glow follows the point light, not the eye.
def lightpool(name, at, power=37., color='#ff9239', r=.22, halo=1.1, strength=.22):
    o = glowball(name,at,power,color,r)
    if halo:
        h = _air_halo(name+' | corona',(0.,0.,0.),halo,color,strength); h.parent = o
    return o

# Mottled moon with a thin iridescent rim. It can be off axis from the lighting key.
def moon(name, sky=None, radius=.027, color='#ffe6bc', power=2.7, ring=.37, phase=1.):
    def make(t):
        p = node(t,'ShaderNodeUVMap',0,True); x,y,_ = p.split(); r = p.len()
        n = noise(t,p+5.,1.8,6,.65); grain = noise(t,p,14.,4,.64)
        maria = smooth(t,.45,.56,n*.81 + grain*.22); holes = cellular(t,p,8.)
        rock_ = (.84 + grain*.26 - maria*.32 - smooth(t,.17,.1,holes)*.17)
        lit = smooth(t,-.025,.018,x-(1.-2.*phase)*(1.-y*y).max(0.)**.5)
        disc = smooth(t,1.019,.971,r); glow = (r*-1.59).exp()*.8*power
        tint = vec(t,*C_(color))*rock_*(lit*power+.14)
        aura = mix(t,smooth(t,1.14,2.1,r),C_(color),(.24,.47,.87))
        arc = smooth(t,.21,.013,(r-1.44+(grain-.5)*.046).abs())*.47
        return _air_lace(t,tint*disc+aura*(glow+(arc+smooth(t,3.7,.9,r)*.13)*ring),smooth(t,5.,3.7,r),add=True)
    return _air_disc(name,sky,radius,bare(name,make),5.)

# Pinpricks and a leaning stream of much finer stars. The sphere translates without parallax.
def starfield(name, n=8400, power=1.7, seed=0, band=.44):
    r = np.random.default_rng(seed); v = ball(n,r); m = int(np.clip(band,0.,1.)*n); N = _air_unit((.59,-.53,.62))
    v[:m] -= N*_air_col(v[:m]@N - r.normal(0.,.094,m)); d = _air_unit(v); d[:,2] = abs(d[:,2])
    x = _air_unit(np.cross(d,UP)); y = np.cross(x,d); k = r.random(n); a = np.array([(-1,-1),(1,-1),(1,1),(-1,1)])
    size = .0007 + k**7*.00145 + k**43*.0033; size[:m] *= .65
    V = d[:,None,:] + size[:,None,None]*(x[:,None,:]*a[None,:,:1]+y[:,None,:]*a[None,:,1:])
    def make(t):
        p = node(t,'ShaderNodeUVMap',0,True); x,y,_ = p.split(); k = _air_a(t)
        c = mix(t,_air_a(t,'shade'),(.44,.72,1.),(1.,.72,.42)); ph = _air_a(t,'phase')
        flash = .81+.19*(now(t)['time']*(1.5+k*2.8)+ph).sin()
        core = (p.len()*-5.9).exp(); rays = (x.abs().min(y.abs())*-31.).exp()*smooth(t,1.,.02,p.len())
        return _air_lace(t,c,(core*3.+rays*k**13.)*flash*k,power,True)
    f = np.arange(n*4).reshape(-1,4); phase = np.repeat(r.random(n)*15.,4)
    o = mesh(name,V.reshape(-1,3)*9170.,f,bare(name,make),False,np.tile(a,(n,1)),
             {'a':np.repeat((.24+.76*k)*ss(.019,.21,d[:,2]),4),'phase':phase,'shade':np.repeat(r.random(n)**1.8,4)})
    o.constraints.new('COPY_LOCATION').target = cam; return _air_eye(o,True)

# Four sides of fibrous dyed paper. The mon is a flower with a cut centre or a pair of wave combs.
def _air_washi(t):
    q = now(t); u,v,k = attr(t,'loc',out='Vector').split(); light_ = attr(t,'light','INSTANCER','Fac')
    g = _air_a(t,'glow'); ph = attr(t,'phase','INSTANCER','Fac'); pigment = inst(t,'tip'); core = inst(t,'root')
    x = u-.5; y = (v-.56)*1.23; r = (x*x+y*y)**.5; a = y._m('ARCTAN2',x)
    paper = smooth(t,.1,.89,g); flame = smooth(t,1.56,2.7,g)
    grain,m,f = _air_warp(t,vec(t,u*1.5,v*1.31,0.)); fibre = .72 + f*.41 + m*.16
    flower = smooth(t,.151,.132,r - .053*(a*5.+.44).sin())*smooth(t,.045,.053,r)
    crest = flower.max(smooth(t,.013,.005,(r-.237).abs()))
    wave = ((v*6.31+(x*7.).sin()*.33).fract()-.5).abs()
    comb = smooth(t,.09,.025,wave)*smooth(t,.47,.21,v)
    ink = crest*(1.-k.gt(1.5)) + comb*k.gt(.5)
    rim = smooth(t,.02,.045,u.min(1.-u))*smooth(t,.01,.082,v.min(1.-v))
    hot = (1.-((v-.44).abs()*1.51+x*x*1.52)).sat()**1.31
    c = mix(t,hot,pigment,core); flicker = .91+.055*(q['time']*5.5+ph).sin()+.045*(q['time']*9.+ph*3.).sin()
    lamp = c*(light_*flicker*fibre*rim*(.34+hot*1.5)*(1.-.95*ink.sat()))
    lamp = mix(t,flame,lamp,core*light_*flicker*2.8)
    ground = attr(t,'tint'); color = mix(t,paper,ground*(.64+.58*f),pigment*.58)
    return surface(t,color,.57,spec=.25,emit=mix(t,paper,ground*pigment*(.24*light_),lamp))

# A little cedar raft, pegged into a slatted frame. The bottoms of its floats straddle zero.
def _air_floatbase(k,w,far):
    if far:
        k.box((0,0,.006),(w,w,.058),'#68351d'); return
    for j in (-1.,0.,1.):
        k.box((0,j*w*.318,.004),(w*.99,w*.309,.051),'#854220')
    for s in (-1.,1.):
        k.box((s*w*.397,0,.035),(.031,w*.967,.019),'#ba7745')
        for y in (-w*.346,w*.346):
            k.box((s*w*.397,y,.046),(.036,.022,.007),'#4b2418')
            k.blob((s*w*.397,y,.052),(.009,.009,.009),'#da9543',kind='metal')
    k.turned([(.0,.031),(.062,.031),(.081,.055),(.07,.054),(.0,.041)],(0,0,0),'#bf6b30',14)
    k.turned([(.047,.04),(.041,.123),(.0,.12)],(0,0,0),'#ffe397',12)
    k.pole((0,0,.12),(.003,0,.138),.0025,'#301514')
    loft(k,[((0.,0.,.133),.006,.005),((.002,0.,.146),.012,.009),((-.008,0.,.18),.001,.001)],'#ffffae',8,'paper',glow=3.)

# A folded shade, dark uprights, lacquer rim, inner shade bead and tiny pegs.
def _air_lantern(k,j,far):
    sides = (4,6,4)[j]; h = (.347,.32,.401)[j]; w = (.352,.344,.334)[j]
    rad = (.156,.143,.15)[j]; a = np.arange(sides)/sides*math.tau + math.pi/sides
    posts = np.column_stack([np.cos(a)*rad,np.sin(a)*rad,a*0]); _air_floatbase(k,w,far)
    for i in range(sides):
        A,B = posts[i],posts[(i+1)%sides]; d = _air_unit((A+B)*.5)
        u,v = np.meshgrid(np.linspace(0.,1.,2 if far else 7),np.linspace(0.,1.,2 if far else 8))
        P = A + (B-A)*_air_col(u) + UP*_air_col(.039+v*h) + d*_air_col(.0036*np.sin(u*math.pi)*np.sin(v*math.pi))
        loc = np.stack([u,v,u*0.+j],-1); k._add(P.reshape(1,-1,3),grid(*u.shape)[:,::-1],'#f4c691',1.,False,loc.reshape(1,-1,3),kind='paper')
    for z in (.042,h+.036):
        k.beam(posts+UP*z,np.roll(posts,1,axis=0)+UP*z,.011,.012,'#481e18',kind='lacquer')
    if not far:
        k.beam(posts+UP*.028,posts+UP*(h+.046),.008,.009,'#4e291b')
        k.beam(posts+UP*(h+.042),np.roll(posts,1,axis=0)+UP*(h+.042),.013,.004,'#da8133')
        k.box(posts+UP*(h+.046),(.012,.012,.006),'#bc7341')

# Instanced underglow, broken by tiny moving wavelets and stretched along the reflected sightline.
def _air_wash(t):
    p = node(t,'ShaderNodeUVMap',0,True); r = p.len(); q = now(t); pos = where_(t)[0]
    ph = attr(t,'phase','INSTANCER','Fac'); view = node(t,'ShaderNodeNewGeometry','Incoming',True)
    a,b,c = _air_warp(t,pos*(.7,1.8,1.)+vec(t,.044,-.058,0.)*q['time'])
    along = p.dot((view*(1.,1.,0.)).unit()); cross = (r*r-along*along).max(0.)**.5
    shimmer = smooth(t,.47,.016,cross+(a-.5)*.19)*smooth(t,.02,.63,along)*smooth(t,.42,.89,c*.65+b*.58)
    edge = smooth(t,1.,.32,r); w = ((r*-.7-.19).exp()*smooth(t,.78,.09,r)**2.*(.28+a)+shimmer*.78)*edge
    flicker = .9+.1*(ph+q['time']*5.5).sin()
    return _air_lace(t,inst(t,'tip'),w*attr(t,'light','INSTANCER','Fac')*flicker,.25,True)

# One shared pattern set and one light-footprint card, regardless of the number of lamps.
def _air_lampkit(far):
    if ('lamps',far) not in _air_cache:
        col = collection('Air | paper flotilla'); mat = material('Air | floating washi',_air_washi)
        for j in range(3):
            k = Works(j); _air_lantern(k,j,far); k.done('Tide light '+str(j),col,mat)
        _air_cache['lamps',far] = col
    if 'wash' not in _air_cache:
        w = collection('Air | contact'); uv = np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]])
        _air_eye(mesh('Aureole',np.column_stack([uv,np.full(4,.004)]),[(0,1,2,3)],bare('Water fire',_air_wash),False,uv,where=w))
        _air_cache['wash'] = w
    return _air_cache['lamps',far],_air_cache['wash']

# Carry a few real lights with the lead boats. The other lamps need no sampled light sources.
def _air_follow_lamp(name,p,d,ph,size,color,power):
    o = glowball(name,np.asarray(p)+UP*.174*size,power*size**2,color,.139*size)
    for j,v in enumerate(d[:2]):
        a = o.driver_add('location',j).driver
        a.expression = f'{float(p[j])}+{float(v)}*sin(frame/24*.41+{float(ph)})'
    return o

# Thousands of folded paper lights. Each input point is a waterline, each glow shares its motion.
def floatlamps(name, points, size=1., color=('#ff6928','#ff993e','#fb5221'), core='#ffda89', power=6.5,
               drift=(.155,.061), seed=0, lights=0, far=False):
    p = np.asarray(points,float); n = len(p)
    if not n: return None
    if p.shape[1]==2: p = np.column_stack([p,np.zeros(n)])
    col,wash = _air_lampkit(far); r = np.random.default_rng(seed); o = dots(name,p)
    palette = (color,) if isinstance(color,str) or np.isscalar(color[0]) and not isinstance(color[0],str) else color
    colors = np.array([C_(c) for c in palette])[r.integers(0,len(palette),n)]
    ph = r.uniform(0.,math.tau,n); sizes = r.uniform(.89,1.11,n)*size; power_ = r.uniform(.62,1.18,n)*power
    tag(o,'yaw',r.uniform(0.,math.tau,n)); tag(o,'size',sizes); tag(o,'pick',r.integers(0,3,n),'INT')
    tag(o,'phase',ph); tag(o,'light',power_); tag(o,'tip',colors,'FLOAT_COLOR'); tag(o,'root',np.broadcast_to(C_(core),(n,3)),'FLOAT_COLOR')
    g = Geo(name); T,ph_,size_ = g.T,g.at('phase'),g.at('size'); f = (T*.41+ph_).sin()
    g.move(offset=vec(g.t,drift[0],drift[1],0.)*f); points_ = g.geo
    g.dress(wash,val(g.t,0.),vec(g.t,0.,0.,0.),size_); foot = g.geo; g.geo = points_
    g.move(offset=vec(g.t,0.,0.,(T*2.+ph_).sin()*.0064*size_))
    rot = vec(g.t,(T*1.68+ph_).sin()*.036,(T*1.45+ph_*1.68).sin()*.044,g.at('yaw')+f*.17)
    g.dress(col,g.at('pick','INT'),rot,size_); both = g.n('GeometryNodeJoinGeometry')
    for part in (foot,g.geo): g.t.links.new(part,both.inputs[0])
    g.geo = both.outputs[0]
    for i in range(min(n,int(lights))): _air_follow_lamp(name+' | candle',p[i],drift,ph[i],sizes[i],colors[i],power_[i]*1.54).parent = o
    return g.on(o)
