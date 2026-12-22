"""Shader nodes written as sums, so a sky reads like a formula and not like wiring."""
import bpy

class E:
    def __init__(s, t, k, vec=False): s.t, s.k, s.vec = t, k, vec
    def _m(s, op, *a):
        n = s.t.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((s,) + a): put(s.t, n.inputs[i], x)
        return E(s.t, n.outputs[0])
    def _v(s, op, *a):
        n = s.t.nodes.new("ShaderNodeVectorMath"); n.operation = op
        i = 0
        for x in (s,) + a:
            if op == "SCALE" and i == 1: put(s.t, n.inputs["Scale"], x)
            else: put(s.t, n.inputs[i], x if isinstance(x, (E, tuple)) else (x,) * 3)
            i += 1
        one = op in ("DOT_PRODUCT", "LENGTH", "DISTANCE")
        return E(s.t, n.outputs["Value" if one else "Vector"], not one)
    def __add__(s, o): return s._v("ADD", o) if s.vec else s._m("ADD", o)
    __radd__ = __add__
    def __sub__(s, o): return s._v("SUBTRACT", o) if s.vec else s._m("SUBTRACT", o)
    def __rsub__(s, o): return (s * -1.) + o
    def __mul__(s, o):
        if isinstance(o, E) and o.vec and not s.vec: return o._v("SCALE", s)
        if s.vec: return s._v("MULTIPLY", o) if (isinstance(o, E) and o.vec) or isinstance(o, tuple) else s._v("SCALE", o)
        return s._m("MULTIPLY", o)
    __rmul__ = __mul__
    def __truediv__(s, o): return s._m("DIVIDE", o)
    def __rtruediv__(s, o): return val(s.t, o)._m("DIVIDE", s)
    def __pow__(s, o): return s._m("POWER", o)
    def sin(s): return s._m("SINE")
    def exp(s): return s._m("EXPONENT")
    def abs(s): return s._m("ABSOLUTE")
    def fract(s): return s._m("FRACT")
    def max(s, o): return s._m("MAXIMUM", o)
    def min(s, o): return s._m("MINIMUM", o)
    def sat(s): n = s._m("ADD", 0.); n.k.node.use_clamp = True; return n
    def gt(s, o): return s._m("GREATER_THAN", o)
    def dot(s, o): return s._v("DOT_PRODUCT", o)
    def len(s): return s._v("LENGTH")
    def unit(s): return s._v("NORMALIZE")
    def split(s):
        n = s.t.nodes.new("ShaderNodeSeparateXYZ"); s.t.links.new(s.k, n.inputs[0]); return [E(s.t, o) for o in n.outputs]

def val(t, x): n = t.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = x; return E(t, n.outputs[0])
def put(t, sock, x):
    if isinstance(x, E): t.links.new(x.k, sock)
    elif sock.type == "RGBA" and isinstance(x, tuple) and len(x) == 3: sock.default_value = (*x, 1)
    elif sock.type in ("VECTOR", "RGBA") and not isinstance(x, tuple): sock.default_value = (x, x, x) if sock.type == "VECTOR" else (x, x, x, 1)
    else: sock.default_value = x
def vec(t, x, y, z):
    n = t.nodes.new("ShaderNodeCombineXYZ")
    for s, v in zip(n.inputs, (x, y, z)): put(t, s, v)
    return E(t, n.outputs[0], True)
def mix(t, f, a, b):
    n = t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.clamp_factor = True
    put(t, n.inputs[0], f)
    for i, x in ((6, a), (7, b)): put(t, n.inputs[i], x)
    return E(t, n.outputs[2], True)
def smooth(t, a, b, x):
    n = t.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
    for i, v in enumerate((x, a, b, 0., 1.)): put(t, n.inputs[i], v)
    return E(t, n.outputs[0])
def noise(t, p, scale=1., detail=3., rough=.55, out=0):
    n = t.nodes.new("ShaderNodeTexNoise"); put(t, n.inputs["Vector"], p); put(t, n.inputs["Scale"], scale)
    n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    return E(t, n.outputs[out], out == 1)
def attr(t, name, kind="GEOMETRY", out="Color"):
    n = t.nodes.new("ShaderNodeAttribute"); n.attribute_name = name; n.attribute_type = kind
    return E(t, n.outputs[out], out in ("Color", "Vector"))
def node(t, kind, out, vector=False, **kw):
    n = t.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return E(t, n.outputs[out], vector)
def group(t, tree, *args):
    n = t.nodes.new("ShaderNodeGroup"); n.node_tree = tree
    for s, v in zip(n.inputs, args): put(t, s, v)
    return n
