"""Bookcases of real books: all kinds of colours, and where the digit is they just happen to be warmer, or older, or greener"""
from personas52 import *


def lay_library(name, o):
    start(.05, samples=72); front(2.4); r = random.Random(name + o['wood'] + 'lib'); wood = bump(c(o['wood'], rough=.55, coat=.15), 14, .18, 5, .003, (1, 9, 1)); rect(0, 0, 9, 9, -.42, bump(c(o['back'], rough=.9), 30, .1, 3, .002)); N = 9; H = 2.36 / N
    B = DOTS.get(name, '').split(); B = ['0'] * ((N - len(B)) // 2) + B + ['0'] * ((N - len(B)) // 2)
    def t(x, y):
        j = int((1.18 - y) / H); row = B[j] if 0 <= j < len(B) else '0'; w = 1.24 / max(len(row), 3) if len(row) > 1 else 1; i = int((x + w * len(row) / 2 - (w / 2 if name == 'colon' else 0)) // w); return 0 <= i < len(row) and row[i] == '1'
    for j in range(N + 1): rect(0, 1.18 - j * H, 1.5, .026, .0, wood, .44)
    for j in range(N):
        y0 = 1.18 - (j + 1) * H + .013; x = -.70; lean = 0
        while x < .70:
            w = r.choice((.034, .042, .048, .056, .064, .078)) * r.uniform(.9, 1.1); h = min(H - .034, r.uniform(.150, .240)); mid = x + w / 2; on = sum(t(mid + a * w * .3, y0 + H * b) for a in (-1, 1) for b in (.15, .32, .5, .68)) >= 4
            if not on and r.random() < o.get('odd', .035):          # Something else on the shelf, never in the digit
                s = r.uniform(.12, .155)
                if not any(t(x + k * .03, y0 + H * b) for k in range(6) for b in (.2, .6)): q = put(thing('e:' + r.choice(o['who'])), (x + s / 2, y0 + s * .47, .08), s); q.scale = (q.scale.x, q.scale.y, q.scale.z * .5); x += s + .008; continue
            q = r.choice(o['hot'] if on else o['rest']); f = r.uniform(.82, 1.14); q = tint(q, f); z = r.uniform(-.05, .04); m = c(q, rough=r.uniform(.35, .75), coat=r.choice((0, .3))); a = 0
            if lean: a = lean; lean = 0
            elif r.random() < .06 and not on: a = -r.uniform(.08, .16); x += .022
            rect(x + w / 2, y0 + h / 2, w * .95, h, z, m, .28, a, bevel=min(.008, w * .16)); k = r.random(); ink = r.choice(('f0d890', 'f8f0dc', 'e8e0d0')) if sum(int(q[i:i + 2], 16) for i in (0, 2, 4)) < 430 else r.choice(('503020', '282430', '802820')); im = c(ink, rough=.4); up = lambda v: (x + w / 2 - math.sin(a) * h * (v - .5), y0 + h * v)
            if k < .34:
                for v in (.10, .16, .84, .90): u = up(v); rect(u[0], u[1], w * .82, .0055, z + .004, im, .004, a)
                u = up(.55); rect(u[0], u[1], w * .30, h * .34, z + .004, im, .004, a)
            elif k < .62: u = up(.62); rect(u[0], u[1], w * .34, h * r.uniform(.30, .50), z + .004, im, .004, a); u = up(.12); rect(u[0], u[1], w * .44, w * .36, z + .004, im, .004, a)
            elif k < .82:
                u = up(r.choice((.30, .70))); rect(u[0], u[1], w * .94, h * .22, z + .004, c(tint(q, .62), rough=.5), .004, a)
                for v in (.68, .73): rect(u[0], u[1] + (v - .705) * h, w * .6, .005, z + .008, im, .004, a)
            else: u = up(.5); rect(u[0], u[1], w * .20, h * .56, z + .004, im, .004, a)
            x += w + (.022 if a else .0015)
    light('AREA', (-1.2, 2.2, 3.4), (0, 0, 0), 120, hexcolor('fff0d8'), 1.6, 1.6); surroundings('fff4e4 e8dccc 807060', .55, 2)


REST = ('3c5878', '587898', '2c4458', '486858', '34504c', '78909c', '5c6470', '88988c', 'a8b0a8', '44406c', '283040', '6c8478', 'b8bcb4', '506c88')
big('Everyday life', lay_library,
    old_library=dict(wood='6c4020', back='241408', hot=('a83828', 'c05030', '882c28', 'c87038', 'b84848', 'd08848', '983c20', 'a84c58', 'c86048', '7c2820'), rest=REST, who=('potted_plant', 'globe_showing_europe-africa', 'hourglass_done', 'cat', 'candle')),
    summer_books=dict(wood='f0ece4', back='d8d0c4', hot=('2c88a0', '3870b0', '48a0b8', '285890', '58b0a8', '3890c8', '2c6c80', '6898c8'), rest=('e8b070', 'f0d8b0', 'd89070', 'f4e8d4', 'e0a098', 'c8a078', 'f0c890', 'b88868', 'e8c8b8', 'd8b890', 'f8f0e4', 'c87860'), who=('potted_plant', 'camera', 'teddy_bear', 'cactus', 'alarm_clock', 'cat'), odd=.045))
