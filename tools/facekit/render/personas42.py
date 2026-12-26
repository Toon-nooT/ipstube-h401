"""Things that fly around a digit in a ring, and a digit on a dark stage (see personas34.py)"""
from personas41 import *


def lay_orbit(name, o):
    """A tilted ring of things around the digit: half of it passes before it, half behind"""
    start(.05, samples=56); ground(o); y = o.get('y', .02); tilt = o.get('tilt', .22); turn = nr(name) * .37; sign = len(name) > 1; low = -.06 if not sign else -.80      # Below a colon, not before it
    if sign: tilt *= .4
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.13, .92, 1.62 if not sign else 1.24, at=(0, y if not sign else y + .24), depth=.26, wide=.032); T_ = [thing('e:' + w) for w in o['round']]; n = o.get('n', 7); s = o.get('size', .27)
    at = lambda t: Vector((.49 * math.cos(t), y + low + .17 * math.sin(t) + math.cos(t) * tilt, -math.sin(t) * .62 + .02))
    if 'track' in o:
        for a, b in ((0, 60), (60, 120)): tube([at(2 * math.pi * k / 120) for k in range(a, b + 1)], .010, c(o['track'], rough=.4, emit=hexcolor(o['track']), strength=.5) if isinstance(o['track'], str) else o['track'])
    for i in range(n):
        t = 2 * math.pi * i / n + turn; p = at(t); near = (p.z + .6) / 1.24; q = put(T_[i % len(T_)], p, s * (.72 + .42 * near), (0, 0, o.get('lean', .0) * math.cos(t))); q.scale = (q.scale.x, q.scale.y, q.scale.z * .7)
    if 'specks' in o:
        q_, n_, b, glow = o['specks']; r = random.Random(name + o['font'])
        for _ in range(n_): ball((r.uniform(-.66, .66), r.uniform(-1.1, 1.1), -1.0), b * r.uniform(.6, 1.4), lamp(q_, glow), sub=2)
    daylight(much=o.get('light', 240))


def lay_stage(name, o):
    """In a spotlight, on boards, with whoever performs tonight"""
    start(.05, samples=64); rect(0, 0, 9, 9, -1.3, c(o.get('bg', '08060c'), rough=1)); hue = of(name, o['beam'])
    m = c(o['curtain'], rough=.75)
    for s in (-1, 1):
        for k in range(4): x = s * (.80 - k * .085); tube([Vector((x + s * .015 * math.sin(j * .9 + k), 1.25 - j * .30, -.72 + .03 * (k % 2))) for j in range(8)], .055, m)
    for k in range(9): ball(((k - 4) * .165, 1.06 - .05 * (k % 2), -.62), .135, m, (1, .85, .6), 4)
    for R, much in ((.50, .050), (.42, .060), (.33, .080)):       # The beam: ever narrower, so that it's brightest in the middle
        sheet([(-.06, 1.30), (.06, 1.30), (R, -.80), (-R, -.80)], -.86 + R * .1, see_through(hue, much), .002)
    disc(0, 0, .001, -2, m); floor = ball((0, -.90, -.60), .62, bump(c(o.get('boards', '5a3418'), rough=.5, coat=.3), 22, .25, 3, .005, stretch=(1, 9, 1)), (1.25, .20, .5), 5); ball((0, -.835, -.36), .42, see_through(hue, .16), (1.1, .12, .1), 4)
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.32, 1.0, 1.36, at=(0, .10), depth=.26, wide=.032); w = of(name, o['by']); side = 1 if nr(name) % 2 else -1; stand(w, .27 * side, -.74, .16, o.get('size', .60), -.06 * side)
    light('SPOT', (0, 2.2, 2.2), (0, -.1, -.3), o.get('light', 420), hexcolor(hue), .10, spot=44, blend=.5); daylight(much=70)


# ---- Celeste Marchetti, hung mobiles above cradles and then above clocks, Bologna ----
big('Space', lay_orbit,
    round_planets=dict(round=('ringed_planet', 'full_moon', 'globe_showing_europe-africa', 'comet', 'sun', 'rocket', 'flying_saucer', 'new_moon'), track='405090', ink=('ffe060',), edge='30205c', bg='04040e', font='audiowide', specks=('ffffff', 40, .007, 1.5)))
big('Animals', lay_orbit,
    round_fish=dict(round=('tropical_fish', 'blowfish', 'fish', 'turtle', 'shrimp', 'octopus'), ink=('ffb048',), edge='5c2808', bg='021020', font='chango', specks=('90e0ff', 20, .010, .7)),
    round_butterflies=dict(round=('butterfly', 'lady_beetle', 'butterfly', 'honeybee'), ink=('f8f0d8',), edge='305020', bg='060e08', font='yesevaone', lean=.5),
    round_birds=dict(round=('parrot', 'dove', 'owl', 'bird', 'eagle', 'flamingo'), ink=('60c8ff',), edge='103050', bg='060a14', font='rammettoone'))
big('Food', lay_orbit,
    round_sweets=dict(round=('lollipop', 'candy', 'doughnut', 'cupcake', 'cookie', 'chocolate_bar'), ink=('ff88b8', '70d8f0'), edge='4c1838', bg='0e080e', font='sniglet'),
    round_fruit=dict(round=('strawberry', 'lemon', 'grapes', 'red_apple', 'pineapple', 'watermelon'), ink=('a8e858',), edge='1c4010', bg='080c08', font='bubblegumsans'))
big('Horror', lay_orbit,
    round_spooks=dict(round=('bat', 'ghost', 'spider', 'skull'), ink=('ff8420',), edge='381000', bg='08060e', font='creepster', lean=.3))
big('Feasts and special days', lay_orbit,
    round_love=dict(round=('red_heart', 'pink_heart', 'rose', 'love_letter', 'two_hearts'), ink=('ffffff',), edge='a01840', bg='0e0408', font='lobster'))

# ---- Aurelio Banfi, works the lights in a theatre with one spot, Trieste ----
big('Music scenes', lay_stage,
    stage_band=dict(by=('guitar', 'drum', 'saxophone', 'trumpet', 'violin', 'microphone', 'accordion', 'banjo'), beam=('fff0c0', 'ffc0e0', 'b0e0ff'), curtain='781020', ink=('ffe068',), edge='401008', font='limelight'),
    stage_rock=dict(by=('guitar', 'high_voltage', 'microphone', 'loudspeaker', 'fire'), beam=('ff70c0', '70b0ff', '90ff90'), curtain='202030', boards='282838', ink=('ffffff',), edge='601060', font='metalmania'))
big('Children', lay_stage,
    stage_circus=dict(by=('elephant', 'lion', 'circus_tent', 'clown_face', 'horse', 'teddy_bear'), beam=('fff0b0', 'ffd0a0'), curtain='c02020', ink=('ffd030', '50c0ff'), edge='401010', font='rye'),
    stage_magic=dict(by=('rabbit', 'top_hat', 'magic_wand', 'dove', 'crystal_ball', 'black_cat'), beam=('d0b0ff', 'b0d0ff'), curtain='381868', boards='302040', ink=('f0d8ff',), edge='401878', font='hennypenny'))
big('Animals', lay_stage,
    stage_stars=dict(by=('penguin', 'flamingo', 'peacock', 'owl', 'frog', 'monkey', 'swan', 'rooster'), beam=('fff0d0', 'c0f0ff', 'ffd0f0'), curtain='106048', ink=('fff0c8',), edge='083828', font='fascinate'))
big('Winter festivities', lay_stage,
    stage_xmas=dict(by=('christmas_tree', 'snowman', 'santa_claus', 'deer', 'wrapped_gift', 'penguin', 'bell'), beam=('fff0c0', 'd0e8ff'), curtain='a01424', ink=('ffffff', 'ffe078'), edge='103c20', font='sonsieone'))
