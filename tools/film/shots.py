"""Blender shots for the film of Security. Run: see bl.py."""
from bl import *
def dominoes():
    new(bg="#1C0C12", strength=.6); box((0, 0, -.05), (40, 40, .1), mat("#4A1A28", .4), bevel=0); N = 26; cr, gd = mat("#F3E4DA", .35, coat=.6), mat("#C9A24A", .25, 1.); P = []
    for i in range(N):
        a = i / N; x, y = -5.2 + 10.4 * a, 1.35 * math.sin(a * 5.2); dx, dy = 10.4 / N, 1.35 * 5.2 / N * math.cos(a * 5.2); yaw = math.atan2(dy, dx); e = bpy.data.objects.new("e", None); bpy.context.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, yaw); q = bpy.data.objects.new("q", None); bpy.context.collection.objects.link(q); q.parent = e; q.location = (.06, 0, 0)
        for o in (box((-.06, 0, .5), (.12, .62, 1.), cr if i < N - 1 else mat("#B0214B", .35, coat=.6), bevel=.03), box((-.121, 0, .5), (.004, .46, .02), gd, bevel=0)): o.parent = q
        P.append(q)
    area((-4, -5, 6), (0, 0, 0), 3, 620, "#FFE9DC"); area((5, 3, 4), (0, 0, 0), 2, 260, "#FF9DB4"); c = Cam(38, 2.4)
    def up(t):
        f = -1.5 + t * 1.25 * (N + 2)
        for i, q in enumerate(P): s = max(0, min(1, (f - i) / 3.2)); q.rotation_euler = (0, rad(82 if i == N - 1 else 66) * s * s, 0)
        x = -5.2 + 10.4 * min(1, max(0, f / N)); c.at((x * .55 - 3. + 1.8 * t, -5.2, 2.3), (x * .8, 0, .35), (x * .9, 1.35 * math.sin((x + 5.2) / 10.4 * 5.2), .5))
    return up
def vault():
    new(bg="#160B10", strength=.5); st, dk, gd = mat("#B9BDC6", .24, 1.), mat("#54585F", .32, .9), mat("#D9A93E", .22, 1.); wall = mat("#5B1A2C", .55)
    for x, z, w, h in ((-4.6, 0, 5.2, 10), (4.6, 0, 5.2, 10), (0, 3.9, 4., 2.4), (0, -3.9, 4., 2.4)): box((x, .5, z), (w, 1., h), wall, bevel=0)
    ring((0, 0, 0), 2.32, .3, dk, (pi / 2, 0, 0)); ball((0, 3.4, 0), 1.2, mat("#FFCB66", emit=20.)); box((0, 6, 0), (9, .1, 9), mat("#FFB84D", .6, emit=1.2), bevel=0)
    for i in range(24): R = random.Random(i); [box((R.uniform(-1.5, 1.5), 2.4 + R.random(), -1.9 + k * .16), (.6, .3, .14), gd, (0, 0, R.uniform(-.2, .2)), .02) for k in range(R.randint(1, 6))]
    h = bpy.data.objects.new("hinge", None); bpy.context.collection.objects.link(h); h.location = (-2.35, -.35, 0); D = [cyl((2.35, 0, 0), 2.2, .55, st, (pi / 2, 0, 0), 96, .06), cyl((2.35, -.3, 0), 1.75, .1, dk, (pi / 2, 0, 0), 96, .03), ring((2.35, -.36, 0), 1.95, .035, gd, (pi / 2, 0, 0))]
    for i in range(16): a = i / 16 * 2 * pi; D.append(cyl((2.35 + 1.97 * math.cos(a), -.33, 1.97 * math.sin(a)), .075, .12, dk, (pi / 2, 0, 0), 16, .01))
    for i in range(12): a = i / 12 * 2 * pi; D.append(cyl((2.35 + 2.22 * math.cos(a), .06, 2.22 * math.sin(a)), .11, .34, st, (0, pi / 2 - a, 0), 20, .02))
    wh = bpy.data.objects.new("wheel", None); bpy.context.collection.objects.link(wh); wh.location = (2.35, -.75, 0); K = [ring((0, 0, 0), .82, .06, gd, (pi / 2, 0, 0)), cyl((0, .1, 0), .2, .5, gd, (pi / 2, 0, 0), 32, .02)] + [cyl((0, 0, 0), .045, 1.7, gd, (0, i * pi / 3, 0), 16) for i in range(3)]
    for o in K: o.parent = wh
    for o in D + [wh]: o.parent = h
    area((-4, -6, 5), (0, 0, 0), 3, 700, "#FFE9DC"); area((5, -4, -1), (0, 0, 0), 2, 240, "#FF9DB4"); c = Cam(42, 4)
    def up(t): wh.rotation_euler = (0, 5.2 * ease(t / .5), 0); h.rotation_euler = (0, 0, -rad(74) * ease((t - .4) / .6)); c.at((2.6 - 1.6 * t, -9. + 1.6 * t, .9 - .5 * t), (0, 0, 0), (0, -.6, 0))
    return up
def keys():
    new(bg="#1A0D13", strength=.55); br = [mat(k, .25, 1.) for k in ("#B8924A", "#9C7B3C", "#C7A766", "#8F9298")]; hot = mat("#FF4F6D", .3, emit=2.6); wall = mat("#6B2238", .7); box((0, .6, 0), (16, .1, 9), wall, bevel=0); R = random.Random(8); P = []
    def key(m, e, z):
        for o in [ring((0, 0, -.3), .2, .05, m, (pi / 2, 0, 0), 48), box((0, 0, -.88), (.075, .07, .8), m, bevel=.02)] + [box((.1, 0, -1.02 - i * .13), (.17 - .05 * (i % 2), .06, .07), m, bevel=.01) for i in range(3)]: o.parent = e
    for r in range(3):
        box((0, .45, 1.95 - r * 1.62), (12, .2, .1), mat("#2E1019", .5), bevel=.02)
        for i in range(13):
            e = bpy.data.objects.new("k", None); bpy.context.collection.objects.link(e); e.location = ((i - 6) * .8, .28, 1.9 - r * 1.62); h = r == 1 and i == 7; key(br[R.randrange(4)], e, 0); P.append((e, R.uniform(0, 6), h))
            if h: g = bpy.data.objects.new("k2", None); bpy.context.collection.objects.link(g); g.location = e.location; key(hot, g, 0); P.append((g, 0, True)); H = (e, g)
    area((-4, -5, 5), (0, 0, 0), 2.5, 520, "#FFE3D2"); area((4, -4, 0), (0, 0, 0), 2, 160, "#FFB3C4"); L = area((.8, -1.2, .1), (.8, .5, -.4), .5, 0, "#FF4F6D"); c = Cam(48, 2.)
    def up(t):
        for e, p, h in P: e.rotation_euler = (0, .035 * math.sin(t * 5 + p) + (.42 * math.sin(t * 17) * math.exp(-(t - .4) * 3.2) if h and t > .4 else 0), 0)
        on = t > .42 and (int(t * 16) % 2 == 0 or t > .58); H[0].hide_render = on; H[1].hide_render = not on
        for o in H[0].children: o.hide_render = on
        for o in H[1].children: o.hide_render = not on
        L.data.energy = 60 if on else 0; c.at((-2.4 + 2.8 * ease(t), -6.2 + 2. * ease(t), .5), (-.4 + 1.1 * ease(t), .3, -.2))
    return up
def crates():
    """a wall of crates; one is different"""
    new(bg="#1A0D13", strength=.55); R = random.Random(2); w = [mat(k, .7) for k in ("#B78A5A", "#A67B4C", "#C39866")]; d = mat("#7A5530", .75); bad = mat("#B0214B", .45); box((0, 0, -.05), (30, 30, .1), mat("#43202B", .5), bevel=0); B = None
    for r in range(4):
        for i in range(9 - (r % 2)):
            x, z = (i - 4 + .5 * (r % 2)) * 1.12, .55 + r * 1.12; hot = r == 1 and i == 4; g = bpy.data.objects.new("c", None); bpy.context.collection.objects.link(g); g.location = (x, 0, z); g.rotation_euler = (0, 0, R.uniform(-.04, .04)); m = R.choice(w)
            for o in [box((0, 0, 0), (1.02, 1.02, 1.02), m, bevel=.02)] + [box((0, -.525, s * .42), (1.08, .06, .15), d, bevel=.01) for s in (-1, 1)] + [box((s * .42, -.53, 0), (.15, .06, 1.08), d, bevel=.01) for s in (-1, 1)]: o.parent = g
            if hot: B = (g, x, z)
    k = [box((B[1], -.62, B[2]), (.52, .04, .52), bad, bevel=.02), text((B[1], -.655, B[2]), "!", .42, mat("#FFF4EC", .4, emit=.6), ext=.01)]; sp_ = spot((B[1] - 1, -5, 4.6), (B[1], -.5, B[2]), 0, 24, "#FFD8DF", .1); area((-5, -6, 6), (0, 0, 1), 3, 560, "#FFE3D2"); area((6, -3, 3), (0, 0, 1), 2, 190, "#FF9DB4"); c = Cam(38, 3.5)
    def up(t):
        s = ease((t - .45) / .2)
        for o in k: o.scale = (max(.001, s),) * 3
        sp_.data.energy = 1500 * s; e = ease(t); c.at((-3.6 + 3.4 * e, -8.6 + 3.9 * e, 3.1 - 1.1 * e), (-.8 + .9 * e, 0, 2.1 - .3 * e), (B[1], -.6, B[2]))
    return up
def seal():
    new(bg="#1E0F15", strength=.55); pa = mat("#F4E9D8", .7); wax = mat("#9E1B3C", .28, coat=1.); gd = mat("#D2A447", .22, 1.); box((0, 0, -.05), (20, 20, .1), mat("#54202F", .45), bevel=0); box((0, 0, .02), (4.4, 3., .035), pa, bevel=.005)
    for i in range(9): box((-.3 - .2 * (i % 3 == 2), 1.05 - i * .2, .04), (3.1 - .5 * (i % 3 == 2) * 2, .035, .004), mat("#8A7663", .8), bevel=0)
    S = [cyl((1.35, -.95, .06), .46, .07, wax, v=64, bevel=.03)] + [ball((1.35 + .42 * math.cos(a), -.95 + .42 * math.sin(a), .04), .13, wax, 24) for a in (i / 17 * 2 * pi + .12 * (i % 3) for i in range(17))]; mk = [ring((1.35, -.95, .1), .27, .022, wax), box((1.35, -.95, .1), (.05, .34, .03), wax, bevel=.01), box((1.35, -.95, .1), (.26, .05, .03), wax, bevel=.01)]
    st = bpy.data.objects.new("st", None); bpy.context.collection.objects.link(st)
    for o in (cyl((0, 0, .12), .34, .24, gd, v=64, bevel=.02), cyl((0, 0, .75), .13, 1.1, mat("#3A1420", .3, coat=1.), v=32, bevel=.03), ball((0, 0, 1.4), .24, mat("#3A1420", .3, coat=1.))): o.parent = st
    area((-4, -3, 5), (0, 0, 0), 2, 420, "#FFE9DC"); area((4, 3, 3), (0, 0, 0), 1.5, 170, "#FFB3C4"); c = Cam(50, 2.)
    def up(t):
        d = ease(t / .4); u = ease((t - .52) / .4); st.location = (1.35 + 1.4 * u, -.95 + .5 * u, 2.6 * (1 - d) + .08 + 1.9 * u); st.rotation_euler = (0, .4 * u, 0); on = t > .3
        for o in S: o.scale = tuple(v * (1 if o.data.name.startswith("Cyl") else 1) for v in o.scale); o.hide_render = not on
        for o in mk: o.hide_render = t < .5
        c.at((-1.1 + 1.4 * t, -5.1 + .5 * t, 2.9 - .4 * t), (.75, -.55, .25), (1.35, -1., .1))
    return up
SHOTS = dict(dominoes=dominoes, vault=vault, keys=keys, crates=crates, seal=seal)
if __name__ == "__main__": main(SHOTS)
