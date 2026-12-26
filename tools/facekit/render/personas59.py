"""In the manner of Saul Bass: shapes cut from paper by hand, two or three flat colours, nothing straight. Compositions of our own."""
from personas58 import *


# Each digit is one cut, on a box of 1 x 1.5: its outline, and then what is cut out of it
CUTS = {'0': [[(.10, 1.30), (.36, 1.50), (.72, 1.46), (.92, 1.22), (.95, .30), (.70, .02), (.30, 0), (.06, .26)], [(.38, 1.16), (.62, 1.14), (.64, .36), (.40, .34)]],
        '1': [[(.18, 1.14), (.50, 1.50), (.76, 1.48), (.73, 0), (.38, .03), (.41, .98), (.30, .88)]],
        '2': [[(.04, 1.14), (.14, 1.38), (.42, 1.50), (.76, 1.44), (.94, 1.20), (.90, .90), (.50, .35), (.94, .37), (.96, .02), (.02, 0), (.04, .30), (.56, .98), (.57, 1.12), (.46, 1.18), (.34, 1.04)]],
        '3': [[(.06, 1.46), (.92, 1.50), (.90, 1.18), (.68, .92), (.90, .74), (.96, .34), (.72, .04), (.34, 0), (.04, .20), (.22, .46), (.42, .32), (.60, .40), (.58, .60), (.30, .66), (.32, .90), (.50, 1.16), (.08, 1.14)]],
        '4': [[(.50, 1.50), (.84, 1.46), (.82, .64), (.98, .62), (.97, .34), (.82, .34), (.80, 0), (.48, .02), (.50, .36), (.02, .38), (.04, .66)], [(.52, 1.06), (.50, .66), (.31, .66)]],
        '5': [[(.12, 1.50), (.90, 1.46), (.88, 1.16), (.42, 1.18), (.41, .98), (.72, .96), (.95, .72), (.92, .26), (.66, .02), (.28, 0), (.04, .20), (.20, .46), (.40, .32), (.58, .40), (.60, .62), (.46, .70), (.10, .66)]],
        '6': [[(.62, 1.50), (.90, 1.40), (.80, 1.13), (.56, 1.20), (.42, .98), (.74, .96), (.95, .72), (.93, .24), (.68, 0), (.30, .02), (.06, .26), (.08, 1.00), (.26, 1.34)], [(.40, .68), (.60, .70), (.62, .34), (.42, .32)]],
        '7': [[(.04, 1.50), (.96, 1.46), (.94, 1.18), (.62, 0), (.26, .04), (.58, 1.14), (.06, 1.16)]],
        '8': [[(.30, 1.50), (.72, 1.48), (.92, 1.24), (.88, .92), (.76, .80), (.95, .60), (.92, .22), (.68, 0), (.30, .02), (.06, .24), (.05, .58), (.24, .78), (.10, .94), (.10, 1.26)], [(.40, 1.22), (.62, 1.20), (.60, .94), (.42, .92)], [(.38, .60), (.62, .62), (.64, .32), (.40, .30)]]}
CUTS['9'] = [[(1 - x, 1.5 - y) for x, y in L] for L in CUTS['6']]


def piece(P, z, m, r, much=.012):
    """A polygon with a cutter's corners, and the shadow of paper"""
    return poly([(x + r.gauss(0, much), y + r.gauss(0, much)) for x, y in P], z, m, .012, 0)


def cut_digit(name, z, m, r, w=1.00, h=1.62, at=(0, 0)):
    if name in ('am', 'pm'): num(name, 'archivoblack', m, w=.86 * w, h=.92 * h, at=(at[0], at[1], z), depth=.012, bevel=0); return
    if name == 'colon':
        for y in (.17, -.17): y *= h; piece([(at[0] - .15, at[1] + y - .14), (at[0] + .16, at[1] + y - .13), (at[0] + .14, at[1] + y + .15), (at[0] - .14, at[1] + y + .13)], z, m, r, .010)
        return
    if name not in CUTS: return
    q = bpy.data.curves.new('cut', 'CURVE'); q.dimensions, q.fill_mode, q.extrude = '2D', 'BOTH', .007
    for L in CUTS[name]:
        sp = q.splines.new('POLY'); sp.points.add(len(L) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, L): p.co = ((x - .5) * w + r.gauss(0, .005), (y / 1.5 - .5) * h + r.gauss(0, .005), 0, 1)
    o = link(bpy.data.objects.new('cut', q)); o.location = (at[0], at[1], z + .007); q.materials.append(m)


def sheet(q, r, z=-.40): rect(0, 0, 9, 9, z, bump(c(q, rough=.95), 70, .08, 4, .002)); front(2.4); daylight('ffffff', 'f4f8ff', much=310)
def pap(q): return bump(c(q, rough=.9), 80, .06, 3, .002)
def block(x0, y0, x1, y1, z, m, r, much=.030): return piece([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, m, r, much)


def lay_cut(name, o):
    """The digit on one torn slab, on a flat ground"""
    start(.03, samples=48); r = random.Random(name + 'slab'); bg, a, ink = of(name, o['prints']); sheet(bg, r); block(-.52, -.98, .54, 1.00, -.38, pap(a), r, .045); cut_digit(name, -.34, pap(ink), r)


def lay_slabs(name, o):
    """A stack of slabs that don't fit, and the digit cut through them"""
    start(.03, samples=48); r = random.Random(name + 'slabs'); bg, *Q, ink = of(name, o['prints']); sheet(bg, r); y = -1.12
    k = nr(name)
    while y < 1.10: h = r.uniform(.24, .46); s = r.uniform(-.10, .10); block(-.56 + s, y, .56 + s, min(y + h, 1.14), -.38 + (k % 2) * .004, pap(Q[k % len(Q)]), r, .026); y += h + .018; k += 1
    cut_digit(name, -.33, pap(ink), r)


def lay_rays(name, o):
    """Everything points at it"""
    start(.03, samples=48); r = random.Random(name + 'rays'); bg, a, ink = of(name, o['prints']); sheet(bg, r); m = pap(a); N = 13
    for k in range(N): t = math.tau * (k + r.uniform(-.2, .2)) / N; w = r.uniform(.05, .10); R0, R1 = r.uniform(.60, .72), 1.9; piece([(R0 * math.cos(t), R0 * 1.36 * math.sin(t)), (R1 * math.cos(t - w), R1 * math.sin(t - w)), (R1 * math.cos(t + w), R1 * math.sin(t + w))], -.38, m, r, .012)
    cut_digit(name, -.34, pap(ink), r)


def lay_town_cut(name, o):
    """A city in five cuts, and the digit is the tallest thing in it"""
    start(.03, samples=48); r = random.Random(name + 'town cut'); bg, sun_q, far, near, ink = of(name, o['prints']); sheet(bg, r); e = 1 if nr(name) % 2 else -1; N = 11; R = .36
    piece([(.24 * e + R * math.cos(math.tau * k / N), .62 + R * math.sin(math.tau * k / N)) for k in range(N)], -.39, pap(sun_q), r, .016)
    for q, z, lo, hi in ((far, -.38, -.50, .06), (near, -.36, -1.00, -.66)):
        x = -.80
        while x < .75: w = r.uniform(.14, .27); block(x, -1.5, x + w * .97, r.uniform(lo, hi), z, pap(q), r, .018); x += w
    for _ in range(16): x, y = r.uniform(-.6, .6), r.uniform(-1.15, -.98); block(x, y, x + .05, y + .07, -.34, pap(sun_q), r, .008)
    cut_digit(name, -.31, pap(ink), r, h=1.50, at=(0, .18))


def lay_hand(name, o):
    """A hand cut from paper holds it up"""
    start(.03, samples=48); r = random.Random(name + 'hand'); bg, a, ink = of(name, o['prints']); sheet(bg, r); e = 1 if nr(name) % 2 else -1; m = pap(a); P = lambda pts, z=-.36: piece([(x * e, y) for x, y in pts], z, m, r, .012)
    P([(-.16, -1.4), (.18, -1.4), (.16, -1.0), (.30, -.90), (.53, -.62), (.45, -.54), (.27, -.70), (.29, -.36), (.18, -.34), (.135, -.64), (.09, -.26), (-.02, -.25), (-.035, -.63), (-.11, -.30), (-.22, -.33), (-.165, -.66), (-.29, -.44), (-.38, -.50), (-.27, -.80), (-.20, -1.0)])
    cut_digit(name, -.31, pap(ink), r, w=.86, h=1.16, at=(0, .42))


def lay_eye_cut(name, o):
    """Somebody looks at you through the opening of a digit, or past it"""
    start(.03, samples=48); r = random.Random(name + 'eye'); bg, white, iris, ink = of(name, o['prints']); sheet(bg, r); e = 1 if nr(name) % 2 else -1
    for x, y, s in ((-.24 * e, .88, .27), (.30 * e, -.90, .31)):
        piece([(x + s * u, y + s * v) for u, v in ((-1.1, .02), (-.45, .46), (.30, .50), (1.1, .0), (.42, -.42), (-.40, -.44))], -.385, pap(white), r, .010); N = 9; piece([(x + .06 * e + s * .40 * math.cos(math.tau * k / N), y + s * .40 * math.sin(math.tau * k / N)) for k in range(N)], -.375, pap(iris), r, .008); piece([(x + .06 * e + s * .17 * math.cos(math.tau * k / 7), y + s * .17 * math.sin(math.tau * k / 7)) for k in range(7)], -.365, pap(ink), r, .005); piece([(x - s * 1.12, y + s * .16), (x - s * .4, y + s * .72), (x + s * .4, y + s * .74), (x + s * 1.14, y + s * .14), (x + s * .38, y + s * .56), (x - s * .4, y + s * .54)], -.36, pap(ink), r, .010)
    cut_digit(name, -.32, pap(ink), r, w=.92, h=1.20)


K_ = '181418'
big("Artists' manners", lay_cut, cutpaper_slab=dict(prints=(('e8502c', 'f4ead4', K_), ('f0b030', K_, 'f4ead4'), ('2c6c88', 'f0b030', K_), ('f4ead4', 'd83828', K_))))
big("Artists' manners", lay_slabs, cutpaper_stack=dict(prints=((K_, 'e8502c', 'f0a030', 'c83820', 'f8f0dc'), ('f4ead4', '3c94a0', 'e8a83c', 'e87858', K_), ('e8b840', 'd84828', K_, 'a82c24', 'f8f0dc'))))
big("Artists' manners", lay_rays, cutpaper_rays=dict(prints=(('d83424', K_, 'f8f0dc'), ('f0a828', 'e05028', K_), ('f4ead4', '3c7c8c', 'd83424'), (K_, 'e8a030', 'f8f0dc'))))
big("Artists' manners", lay_town_cut, cutpaper_town=dict(prints=(('f0a030', 'f8ecd0', 'c84828', K_, K_), ('3c7c94', 'f0c040', '1c4860', K_, 'f8f0dc'), ('d84430', 'f4c048', '8c2420', K_, 'f8f0dc'), ('f0e4c8', 'e05430', '88a498', '2c3c44', K_))))
big("Artists' manners", lay_hand, cutpaper_hand=dict(prints=(('e85030', K_, 'f8f0dc'), ('f4c040', '2c2430', 'd83828'), ('78a8a4', K_, 'f8f0dc'), ('f4ead4', 'e05030', K_))))
big("Artists' manners", lay_eye_cut, cutpaper_eyes=dict(prints=(('e04c2c', 'f8f0dc', 'f0b030', K_), ('e8b038', 'f8f0dc', '3c8490', K_), ('8cb0a4', 'f8f0dc', 'd84c2c', K_))))
