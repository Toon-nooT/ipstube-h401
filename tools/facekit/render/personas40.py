"""Someone large carries the digit, or it hangs from something in the air (see personas34.py)"""
from personas39 import *


def lay_carry(name, o):
    """Large, seen from the side, with the digit standing on its back"""
    start(.05, samples=52); ground(o); w = of(name, o['by']); back = 0
    if isinstance(w, tuple): w, back = w          # How far its back is below its highest point
    q = put(thing('e:' + w), (0, 0, -.45), o.get('size', 1.12)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .6); bpy.context.view_layer.update()
    B = [q.matrix_world @ Vector(v) for v in q.bound_box]; low, high = min(v.y for v in B), max(v.y for v in B); q.location.y += -1.02 - low; top = high - 1.02 - low - back
    h = min(1.02 - top, 1.40); y = top + h / 2 - .02
    outlined(name, o['font'], of(name, o['ink']), o.get('edge'), -.20, 1.0, h, at=(0, y), depth=.24, wide=.032)
    if 'land' in o: hill(-.75, -1.00, c(o['land'], rough=.9), 3, .015)
    daylight(much=o.get('light', 240))


def lay_hang(name, o):
    """Something in the air, and the digit on ropes below it"""
    start(.05, samples=52); ground(o); w = of(name, o['by']); r = random.Random(name + w); lean = (.07 if nr(name) % 2 else -.07) * o.get('swing', 1)
    q = put(thing('e:' + w), (0, .74, -.25), o.get('size', .74), (0, 0, -lean)); q.scale = (q.scale.x, q.scale.y, q.scale.z * .6); rope = c(o.get('rope', 'c8b890'), rough=.8); y, h = -.34, 1.16
    a = num(name, o['font'], ink(of(name, o['ink'])), depth=.24, bevel=.025, at=(0, y, -.15), w=.98, h=h); b = num(name, o['font'], c(o['edge'], rough=.5, coat=.4), depth=.17, bevel=.018, offset=.032, at=(0, y, -.162), w=.98, h=h)
    if a:
        V = [v.co for v in a.data.vertices]; high = max(v.y for v in V); X = [v.x for v in V if v.y > high - .08]; mid, half = (min(X) + max(X)) / 2, (max(X) - min(X)) / 2
        for k in ((-1, 1) if half > .12 else (0,)): p = Vector((mid + k * (half - .05), y + high, -.10)); tube([Vector((k * .10, .46, -.30)), (Vector((k * .10, .46, -.30)) + p) / 2, p], .013, rope); ball(p, .032, rope, sub=3)
        for k in (a, b): k.rotation_euler = (0, 0, lean * .5)
    if 'specks' in o:
        q_, n, s, glow = o['specks']
        for _ in range(n): ball((r.uniform(-.66, .66), r.uniform(-1.1, 1.1), -1.0), s * r.uniform(.6, 1.4), lamp(q_, glow), sub=2)
    daylight(much=o.get('light', 240))


# ---- Baptiste Garnier, drove a travelling circus for thirty years, Arles ----
big('Animals', lay_carry,
    ride_safari=dict(by=('elephant', ('camel', .12), ('zebra', .22), 'rhinoceros', 'hippopotamus'), ink=('ffc848',), edge='5c2408', bg='0c0806', font='rammettoone', land='38240e'),
    ride_farm=dict(by=(('rooster', .16), 'pig', ('cow', .10), 'ewe', ('horse', .30), 'duck'), ink=('ff7060',), edge='4c1010', bg='080c08', font='bubblegumsans', land='1e3c14'),
    ride_slow=dict(by=('turtle', 'snail', 'hedgehog', 'beaver'), ink=('a8f068',), edge='1c4414', bg='060c0a', font='chango', land='16301c'),
    ride_sea=dict(by=('spouting_whale', 'turtle', 'shark', 'blowfish', 'dolphin', 'crab'), ink=('90ecff',), edge='083c5c', bg='020a16', font='baloo2'))
big('Travel', lay_carry,
    haul_road=dict(by=('delivery_truck', 'bus', 'taxi', 'articulated_lorry', 'pickup_truck', 'minibus'), ink=('ffe048',), edge='403008', bg='0a0a10', font='passionone', land='1c1c26'),
    haul_rescue=dict(by=('fire_engine', 'ambulance', 'police_car', 'helicopter'), ink=('ffffff',), edge='a01420', bg='0a080e', font='SairaStencilOne', land='1c1c26'),
    haul_rails=dict(by=('locomotive', 'railway_car', 'tram_car', 'high-speed_train', 'bullet_train'), ink=('f0b860',), edge='4c200c', bg='0c0a0a', font='rye', land='241c18'))
big('Food', lay_carry,
    cake_candle=dict(by=('birthday_cake', 'cupcake', 'pancakes', 'shortcake', 'custard', 'pie', 'moon_cake'), size=1.0, ink=('ff90b8', '80d8ff', 'ffe070'), edge='5c1c40', bg='100a10', font='sniglet'))

# ---- Freya Lindqvist, repairs kites and parachutes, Gotland ----
big('Travel', lay_hang,
    drop_sky=dict(by=('parachute', 'helicopter', 'airplane'), ink=('ffe060',), edge='1c3060', bg=('0a1430', '1c3868'), font='chango', specks=('ffffff', 24, .007, 1.2)))
big('Horror', lay_hang,
    drop_web=dict(by=('spider', 'bat', 'skull', 'ghost', 'black_cat'), ink=('b8ff60',), edge='1c3808', bg='08060e', font='creepster', rope='e8e8f0'))
big('Space', lay_hang,
    drop_orbit=dict(by=('flying_saucer', 'satellite', 'rocket', 'astronaut', 'full_moon'), ink=('80f0ff',), edge='103858', bg='04040e', font='audiowide', rope='90a8c0', specks=('ffffff', 40, .007, 1.5)))
big('Feasts and special days', lay_hang,
    drop_party=dict(by=('confetti_ball', 'wrapped_gift', 'mirror_ball', 'red_paper_lantern', 'party_popper'), ink=('ff70b0', 'ffd850', '70e0ff', 'a0f070'), edge='301848', bg='0c0814', font='bubblegumsans', rope='ffe8a0'))
