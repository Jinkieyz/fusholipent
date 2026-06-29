"""Formler - 39 naturmonster fran PENTAD, portade for headless anvandning."""
import math
import random


class Perlin:
    def __init__(self, seed=0):
        rng = random.Random(seed)
        self.p = list(range(256))
        rng.shuffle(self.p)
        self.p *= 2

    def _f(self, t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    def _g(self, h, x, y, z):
        u = x if h < 8 else y
        v = y if h < 4 else (x if h in (12, 14) else z)
        return (u if not h & 1 else -u) + (v if not h & 2 else -v)

    def n(self, x, y, z):
        X, Y, Z = int(x) & 255, int(y) & 255, int(z) & 255
        x -= int(x); y -= int(y); z -= int(z)
        u, v, w = self._f(x), self._f(y), self._f(z)
        A = self.p[X] + Y; B = self.p[X + 1] + Y
        def L(a, b, t): return a + t * (b - a)
        return L(L(L(self._g(self.p[self.p[A] + Z], x, y, z),
                     self._g(self.p[self.p[B] + Z], x - 1, y, z), u),
                   L(self._g(self.p[self.p[A + 1] + Z], x, y - 1, z),
                     self._g(self.p[self.p[B + 1] + Z], x - 1, y - 1, z), u), v),
                 L(L(self._g(self.p[self.p[A] + Z + 1], x, y, z - 1),
                     self._g(self.p[self.p[B] + Z + 1], x - 1, y, z - 1), u),
                   L(self._g(self.p[self.p[A + 1] + Z + 1], x, y - 1, z - 1),
                     self._g(self.p[self.p[B + 1] + Z + 1], x - 1, y - 1, z - 1), u), v), w)


pn = Perlin(42)


def sph(t, p, r=1):
    return (r * math.sin(p) * math.cos(t),
            r * math.sin(p) * math.sin(t),
            r * math.cos(p))


def sgn(x, e):
    return math.copysign(abs(x) ** e, x) if x else 0


F = {}

def reg(name, cat, params):
    def d(f): F[name] = (f, params, cat); return f
    return d


@reg("gielis", "super", {"m":(1,8,4), "n1":(0.1,2,1), "n2":(0.5,2,1), "n3":(0.5,2,1)})
def _(u,v,p): t,ph=u*6.28,v*3.14; m,n1,n2,n3=p["m"],p["n1"],p["n2"],p["n3"]; r=abs(abs(math.cos(m*t/4))**n2+abs(math.sin(m*t/4))**n3)**(-1/n1) if n1 else 1; return sph(t,ph,r)

@reg("supertorus", "super", {"R":(1,3,2), "r":(0.3,1,0.5), "n":(1,4,2)})
def _(u,v,p): t,ph=u*6.28,v*6.28; R,r,n=p["R"],p["r"],p["n"]; x=(R+r*math.cos(ph))*math.cos(t); y=(R+r*math.cos(ph))*math.sin(t); z=r*math.sin(ph)*abs(math.sin(n*t))**0.5; return(x,y,z)

@reg("rose", "super", {"k":(2,7,3), "a":(0.5,2,1)})
def _(u,v,p): t,ph=u*6.28,v*3.14; r=p["a"]*math.cos(p["k"]*t); return sph(t,ph,abs(r)+0.3)

@reg("superquadric", "super", {"e1":(0.1,2,0.5), "e2":(0.1,2,0.5)})
def _(u,v,p): t,ph=u*6.28,v*3.14; e1,e2=p["e1"],p["e2"]; x=sgn(math.cos(ph),e1)*sgn(math.cos(t),e2); y=sgn(math.cos(ph),e1)*sgn(math.sin(t),e2); z=sgn(math.sin(ph),e1); return(x,y,z)

@reg("golden", "spiral", {"turns":(2,6,3), "growth":(0.1,0.3,0.2)})
def _(u,v,p): t=u*p["turns"]*6.28; r=math.exp(p["growth"]*t)*0.1; ph=v*3.14; return sph(t,ph,r)

@reg("seashell", "spiral", {"turns":(2,5,3), "h":(1,3,2), "r":(0.2,0.5,0.3)})
def _(u,v,p): t=u*p["turns"]*6.28; ph=v*6.28; R=math.exp(0.15*t); x=R*math.cos(t)+p["r"]*math.cos(t)*math.cos(ph); y=R*math.sin(t)+p["r"]*math.sin(t)*math.cos(ph); z=t*p["h"]/(2*3.14)+p["r"]*math.sin(ph); return(x*0.3,y*0.3,z*0.3)

@reg("ripple", "wave", {"freq":(2,8,4), "amp":(0.1,0.4,0.2), "decay":(0.5,2,1)})
def _(u,v,p): t,ph=u*6.28,v*3.14; r=math.sin(ph); d=p["amp"]*math.sin(p["freq"]*r*3.14)*math.exp(-p["decay"]*r); return sph(t,ph,1+d)

@reg("standing", "wave", {"m":(2,6,3), "n":(2,6,3), "amp":(0.1,0.3,0.2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; d=p["amp"]*math.sin(p["m"]*t)*math.sin(p["n"]*ph); return sph(t,ph,1+d)

@reg("gray_scott", "react", {"f":(0.02,0.06,0.04), "k":(0.05,0.07,0.06), "scale":(1,3,2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; x,y=t/(2*3.14)*10,ph/3.14*10; val=math.sin(x*p["scale"])*math.cos(y*p["scale"])*math.exp(-p["f"]*10)*(1+math.sin(p["k"]*100*x*y)*0.3); return sph(t,ph,1+val*0.2)

@reg("turing_spots", "react", {"size":(0.3,1,0.5), "contrast":(0.5,2,1)})
def _(u,v,p): t,ph=u*6.28,v*3.14; n=pn.n(t*p["size"]*3,ph*p["size"]*3,0)*p["contrast"]; return sph(t,ph,1+max(0,n)*0.3)

@reg("turing_stripes", "react", {"freq":(3,8,5), "amp":(0.1,0.3,0.2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; d=p["amp"]*math.sin(p["freq"]*t+pn.n(t*2,ph*2,0)); return sph(t,ph,1+d)

@reg("voronoi", "tess", {"cells":(3,8,5), "depth":(0.1,0.3,0.2)})
def _(u,v,p):
    t,ph=u*6.28,v*3.14; n=int(p["cells"]); md=99
    for i in range(n):
        for j in range(n): ct,cp=i*6.28/n,j*3.14/n; d=(t-ct)**2+(ph-cp)**2; md=min(md,d)
    return sph(t,ph,1-math.sqrt(md)*p["depth"])

@reg("gyroid", "tess", {"scale":(1,4,2), "thick":(0.1,0.3,0.2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; s=p["scale"]; x,y,z=math.sin(ph)*math.cos(t)*s,math.sin(ph)*math.sin(t)*s,math.cos(ph)*s; g=math.sin(x)*math.cos(y)+math.sin(y)*math.cos(z)+math.sin(z)*math.cos(x); return sph(t,ph,1+g*p["thick"])

@reg("islamic", "tess", {"rays":(6,12,8), "depth":(0.1,0.3,0.2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; n=int(p["rays"]); star=abs(math.cos(n*t/2))*abs(math.sin(n*ph/2)); return sph(t,ph,1+star*p["depth"])

@reg("blob", "organic", {"freq":(2,6,3), "amp":(0.1,0.4,0.2)})
def _(u,v,p): t,ph=u*6.28,v*3.14; n=pn.n(t*p["freq"],ph*p["freq"],0)*p["amp"]; return sph(t,ph,1+n)

@reg("egg", "organic", {"pointy":(1.2,2,1.5)})
def _(u,v,p): t,ph=u*6.28,v*3.14; r=1-0.3*abs(math.cos(ph))**p["pointy"]; return sph(t,ph,r)

@reg("petal", "organic", {"lobes":(3,7,5), "curve":(0.3,0.8,0.5)})
def _(u,v,p): t,ph=u*6.28,v*3.14; r=(0.5+0.5*math.cos(p["lobes"]*t))*abs(math.sin(ph))**p["curve"]; return sph(t,ph,max(0.1,r))

@reg("mandelbulb", "fractal", {"power":(2,8,8), "iter":(3,8,5)})
def _(u,v,p):
    t,ph=u*6.28,v*3.14; x,y,z=math.sin(ph)*math.cos(t),math.sin(ph)*math.sin(t),math.cos(ph); n=int(p["power"]); ox,oy,oz=x,y,z
    for _ in range(int(p["iter"])):
        rr=math.sqrt(x*x+y*y+z*z); th=math.atan2(math.sqrt(x*x+y*y),z); phi=math.atan2(y,x)
        x,y,z=rr**n*math.sin(th*n)*math.cos(phi*n)+ox,rr**n*math.sin(th*n)*math.sin(phi*n)+oy,rr**n*math.cos(th*n)+oz
        if rr>2: break
    return(x*0.3,y*0.3,z*0.3)

@reg("julia_q", "fractal", {"cr":(-0.5,0.5,0.1), "ci":(-0.5,0.5,0.3), "iter":(3,8,5)})
def _(u,v,p):
    t,ph=u*6.28,v*3.14; x,y=math.sin(ph)*math.cos(t),math.sin(ph)*math.sin(t); z=math.cos(ph)
    for _ in range(int(p["iter"])): x,y,z=x*x-y*y+p["cr"],2*x*y+p["ci"],z*0.9
    return(x*0.5,y*0.5,z*0.5)

@reg("klein", "topo", {"s":(0.3,0.6,0.5)})
def _(u,v,p): uu,vv=u*6.28,v*6.28; s=p["s"]; x=(2+math.cos(vv/2)*math.sin(uu)-math.sin(vv/2)*math.sin(2*uu))*math.cos(vv); y=(2+math.cos(vv/2)*math.sin(uu)-math.sin(vv/2)*math.sin(2*uu))*math.sin(vv); z=math.sin(vv/2)*math.sin(uu)+math.cos(vv/2)*math.sin(2*uu); return(x*s,y*s,z*s)

@reg("enneper", "topo", {"s":(0.3,0.6,0.4)})
def _(u,v,p): uu,vv=(u-0.5)*3,(v-0.5)*3; s=p["s"]; x=uu-uu**3/3+uu*vv**2; y=vv-vv**3/3+vv*uu**2; z=uu**2-vv**2; return(x*s,y*s,z*s)

@reg("coral", "growth", {"branch":(0.6,0.9,0.75), "angle":(20,40,30)})
def _(u,v,p):
    t=u*6.28; h=v*3; a=p["angle"]*0.0174; x,y=math.cos(t),math.sin(t); r=1
    for i in range(int(h*3)): r*=p["branch"]; x+=math.cos(t+a*i)*r*0.3; y+=math.sin(t+a*i)*r*0.3
    return(x*0.5,y*0.5,h)

@reg("dla", "growth", {"density":(0.3,0.7,0.5), "branch":(0.5,0.9,0.7)})
def _(u,v,p): t,ph=u*6.28,v*3.14; n=pn.n(t*5,ph*5,p["density"]*10)*p["branch"]; r=1+abs(n); return sph(t,ph,r)

@reg("urchin", "growth", {"spines":(8,20,12), "length":(0.3,0.8,0.5)})
def _(u,v,p):
    t,ph=u*6.28,v*3.14; n=int(p["spines"]); spike=0
    for i in range(n):
        for j in range(n//2): st,sp=i*6.28/n,j*3.14/(n//2); d=math.sqrt((t-st)**2+(ph-sp)**2); spike=max(spike,math.exp(-d*10)*p["length"])
    return sph(t,ph,1+spike)

@reg("perlin", "noise", {"scale":(1,5,2), "amp":(0.1,0.5,0.3)})
def _(u,v,p): t,ph=u*6.28,v*3.14; n=pn.n(t*p["scale"],ph*p["scale"],0)*p["amp"]; return sph(t,ph,1+n)


BLENDS = ["ADD", "MUL", "DISP", "MAX"]


def rnd_p(name):
    _, params, _ = F[name]
    return {k: random.uniform(v[0], v[1]) for k, v in params.items()}


def random_pentad_dna(layers=4):
    names = list(F.keys())
    patterns = []
    for i in range(layers):
        name = random.choice(names)
        patterns.append({
            "name": name,
            "params": rnd_p(name),
            "weight": 1.0 if i == 0 else random.uniform(0.15, 0.45),
            "blend": "ADD" if i == 0 else random.choice(BLENDS)
        })
    return patterns


def evaluate_pentad(patterns, u, v):
    x, y, z = 0, 0, 0
    for p in patterns:
        func, _, _ = F[p["name"]]
        try:
            px, py, pz = func(u, v, p["params"])
        except:
            px, py, pz = 0, 0, 0
        w = p["weight"]
        if p["blend"] == "ADD":
            x, y, z = x + px*w, y + py*w, z + pz*w
        elif p["blend"] == "MUL":
            x, y, z = x * (1 + px*w*0.5), y * (1 + py*w*0.5), z * (1 + pz*w*0.5)
        elif p["blend"] == "DISP":
            d = (px + py + pz) / 3 * w
            x, y, z = x + d, y + d, z + d
        elif p["blend"] == "MAX":
            x, y, z = max(x, px*w), max(y, py*w), max(z, pz*w)
    return (x, y, z)
