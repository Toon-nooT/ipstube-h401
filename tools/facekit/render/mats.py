"""Materials by name, for series.py. Each is: colours, how it shines, a pattern of those colours, and a relief."""
from fk3d import *


def h(s):
    s = s.lstrip('#')
    return tuple((int(s[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


# name: (colours, options). t = pattern: (kind, scale, extra), b = bump: (kind, scale, strength, depth)
M = {
    'gold': ('f5b942', dict(metal=1, rough=.18)), 'oldgold': ('8a5a1c d9a441', dict(metal=1, rough=.34, t=('noise', 6), b=('noise', 40, .25, .01))), 'rosegold': ('f0a890', dict(metal=1, rough=.2)),
    'silver': ('e8eaee', dict(metal=1, rough=.16)), 'chrome': ('ffffff', dict(metal=1, rough=.03)), 'blackchrome': ('30333a', dict(metal=1, rough=.08)), 'gunmetal': ('3b4048', dict(metal=1, rough=.38, b=('noise', 200, .1, .003))),
    'copper': ('d9713a', dict(metal=1, rough=.22)), 'verdigris': ('b5622f 3f8f7a 6cc0a4', dict(metal=.4, rough=.6, t=('noise', 4), b=('noise', 30, .4, .01))), 'bronze': ('6b4320 a87532', dict(metal=1, rough=.35, t=('noise', 5))),
    'rust': ('3a1a0e 7a3414 b8602a', dict(rough=.9, t=('noise', 7), b=('noise', 60, .6, .012))), 'steel': ('a9b0b8', dict(metal=1, rough=.3, aniso=.7)), 'iron': ('1c1d20', dict(metal=1, rough=.5, b=('noise', 30, .5, .012))),
    'obsidian': ('050508', dict(rough=.04, coat=1, b=('voronoi', 7, .35, .03))), 'onyx': ('030304', dict(rough=.1, coat=1)), 'marble': ('f2efe9 cfc9c2 4a4644', dict(rough=.12, coat=.6, t=('marble', 2.2))), 'blackmarble': ('08080a 16161a d8b36a', dict(rough=.08, coat=.8, t=('marble', 1.8))),
    'greenmarble': ('052a1e 0d5a3e d8e8c8', dict(rough=.08, coat=.8, t=('marble', 2.2))), 'granite': ('2a2a2e 6a6a70 b8b4ae', dict(rough=.4, t=('noise', 60))), 'concrete': ('6e6c68 8f8c86', dict(rough=.95, t=('noise', 5), b=('noise', 70, .5, .01))), 'sandstone': ('a8713c d9a868', dict(rough=.95, t=('strata', 9), b=('noise', 45, .6, .012))),
    'slate': ('1f242a 363d45', dict(rough=.7, t=('strata', 14), b=('noise', 18, .7, .02))), 'jade': ('0f7a4a 4fc48a', dict(rough=.12, coat=1, sss=.35, t=('noise', 2.5))), 'amber': ('ff8a10', dict(glass=.85, rough=.06, ior=1.54)), 'ruby': ('e0052a', dict(glass=.9, rough=.02, ior=1.76)), 'emerald': ('05c46a', dict(glass=.9, rough=.02, ior=1.58)),
    'sapphire': ('1238ff', dict(glass=.9, rough=.02, ior=1.77)), 'amethyst': ('a050ff', dict(glass=.9, rough=.03, ior=1.55)), 'ice': ('d8f2ff', dict(glass=.95, rough=.08, ior=1.31, b=('noise', 14, .35, .02))), 'clearglass': ('ffffff', dict(glass=1, rough=0, ior=1.5)), 'opal': ('ffd0e8 b8f0ff d8ffd8 fff0c0', dict(rough=.1, coat=1, sss=.3, t=('noise', 5))),
    'lava': ('050202 0a0303 ff5a08 ffd040', dict(rough=.9, t=('crackle', 6), glow=9, b=('noise', 24, .8, .03))), 'magma': ('ff3a02 ffb020', dict(rough=.6, t=('noise', 5), glow=6)), 'ember': ('140403 3a0a04 ff4a08', dict(rough=1, t=('noise', 11), glow=5, b=('noise', 50, .8, .02))), 'coal': ('0a0a0b 1b1b1e', dict(rough=.55, t=('noise', 9), b=('voronoi', 16, .8, .03))),
    'bone': ('e8dcc0 cbb489 a48a5e', dict(rough=.55, sss=.15, t=('noise', 7), b=('noise', 90, .35, .005))), 'oldbone': ('b8a47a 7a6138 4a3820', dict(rough=.8, t=('noise', 6), b=('noise', 60, .6, .008))), 'flesh': ('a83232 d86a5a f0b0a0', dict(rough=.28, coat=.8, sss=.35, t=('noise', 6), b=('noise', 26, .5, .015))), 'zombie': ('4a5a2a 7a8a4a 5a2a2a', dict(rough=.6, sss=.2, t=('noise', 7), b=('noise', 40, .7, .015))),
    'blood': ('7a0208', dict(rough=.06, coat=1, sss=.1)), 'slime': ('5af010', dict(glass=.45, rough=.05, coat=1, sss=.4)), 'poison': ('8a10e0', dict(glass=.4, rough=.05, coat=1, glowall=.25)), 'ectoplasm': ('a0ffe0', dict(glass=.6, rough=.15, glowall=.7)), 'web': ('d8dce4', dict(rough=.9)),
    'pumpkin': ('d9560a f08a1c', dict(rough=.42, coat=.4, sss=.15, t=('stripes', 3.2), b=('stripes', 3.2, .5, .03))), 'melonskin': ('0b4a18 2f9a38 8fd070', dict(rough=.25, coat=.7, t=('wobble', 3.2))), 'strawberry': ('d0101c', dict(rough=.25, coat=1, b=('spots', 20, .7, .02))), 'orangepeel': ('ff8a08', dict(rough=.4, coat=.5, b=('voronoi', 60, .4, .006))), 'lemonpeel': ('ffd818', dict(rough=.4, coat=.5, b=('voronoi', 60, .4, .006))), 'avocado': ('16240e 2a3d18', dict(rough=.6, t=('noise', 20), b=('voronoi', 40, .7, .01))),
    'chocolate': ('2c1208', dict(rough=.25, coat=.5)), 'milkchoc': ('5a2a12', dict(rough=.3, coat=.4)), 'whitechoc': ('f4e2bc', dict(rough=.3, coat=.4, sss=.3)), 'caramel': ('c0660c', dict(rough=.08, coat=1, glass=.3, sss=.3)), 'honey': ('f09a08', dict(glass=.8, rough=.03, ior=1.49)), 'cookie': ('a8642a d09a54', dict(rough=.9, t=('noise', 8), b=('noise', 45, .6, .014))), 'gingerbread': ('6a3413 8a4a1c', dict(rough=.85, t=('noise', 10), b=('noise', 60, .4, .008))),
    'cake': ('e8b860 f8dc98', dict(rough=1, t=('noise', 30), b=('voronoi', 45, 1, .015))), 'cream': ('fff4e0', dict(rough=.5, sss=.4)), 'pinkicing': ('ff7ab0', dict(rough=.18, coat=.8, sss=.3)), 'mint': ('7af0c8', dict(rough=.2, coat=.7, sss=.3)), 'jellyred': ('ff1030', dict(glass=.7, rough=.06, sss=.3, ior=1.38)), 'jellygreen': ('30f040', dict(glass=.7, rough=.06, ior=1.38)), 'jellyblue': ('1890ff', dict(glass=.7, rough=.06, ior=1.38)), 'cheese': ('f8b820', dict(rough=.45, sss=.3, b=('spots', 5, 1, .05))), 'bread': ('a8622a e0aa60', dict(rough=.85, t=('noise', 5), b=('noise', 35, .5, .012))),
    'candycane': ('f01020 ffffff', dict(rough=.12, coat=1, t=('diag', 5.5))), 'greencane': ('0a8a30 ffffff', dict(rough=.12, coat=1, t=('diag', 5.5))), 'rainbow': ('ff2030 ff9010 ffe020 20c040 2070ff 9030e0', dict(rough=.15, coat=1, t=('bands', 1))), 'pastelbow': ('ffb0c8 ffd8a8 fff4b0 b8f0c8 b0d8ff d8b8ff', dict(rough=.3, coat=.6, t=('bands', 1))),
    'oak': ('8a5a2c c08a4c', dict(rough=.45, coat=.2, t=('wood', 4), b=('wood', 4, .2, .005))), 'walnut': ('2a140a 5a3018', dict(rough=.35, coat=.4, t=('wood', 4))), 'birch': ('d8b888 f0dab0', dict(rough=.5, t=('wood', 5))), 'bark': ('2a1a10 5a3c26', dict(rough=1, t=('wood', 7), b=('wood', 7, 1, .05))), 'driftwood': ('6a6056 9a9084', dict(rough=.9, t=('wood', 6), b=('wood', 6, .6, .02))), 'bamboo': ('7a9a30 b8c860', dict(rough=.3, coat=.4, t=('strata', 6), b=('strata', 6, .4, .02))),
    'leather': ('4a1f0c 7a3a1a', dict(rough=.5, t=('noise', 5), b=('voronoi', 50, .5, .008))), 'blackleather': ('0c0b0c', dict(rough=.38, b=('voronoi', 50, .6, .008))), 'velvet': ('5a0418', dict(rough=1, sheen=1, tint='ff6080')), 'bluevelvet': ('06124a', dict(rough=1, sheen=1, tint='6080ff')), 'rubber': ('101114', dict(rough=.65)), 'carbon': ('08090b 2a2d33', dict(rough=.25, coat=1, t=('checker', 34))),
    'porcelain': ('f4f6f8', dict(rough=.08, coat=1, sss=.2)), 'delft': ('f4f6fa 1a3a9a', dict(rough=.08, coat=1, t=('noisecut', 7))), 'celadon': ('6aa890', dict(rough=.08, coat=1, b=('crackle', 9, .3, .003))), 'terracotta': ('8a3a18 b8582c', dict(rough=.9, t=('noise', 6), b=('noise', 60, .3, .006))), 'lacquer': ('9a0408', dict(rough=.05, coat=1)), 'blacklacquer': ('040405', dict(rough=.04, coat=1)), 'enamel': ('f8f8f4', dict(rough=.1, coat=1)),
    'plastic_red': ('e01020', dict(rough=.22, coat=.5)), 'plastic_blue': ('0a50e8', dict(rough=.22, coat=.5)), 'plastic_yellow': ('ffc408', dict(rough=.22, coat=.5)), 'plastic_green': ('08a838', dict(rough=.22, coat=.5)), 'plastic_white': ('f0f0f0', dict(rough=.25, coat=.5)), 'plastic_pink': ('ff4a9a', dict(rough=.22, coat=.5)), 'plastic_orange': ('ff6a08', dict(rough=.22, coat=.5)), 'plastic_purple': ('7a20e0', dict(rough=.22, coat=.5)), 'plastic_teal': ('08b8b0', dict(rough=.22, coat=.5)), 'plastic_black': ('0c0d10', dict(rough=.3, coat=.4)),
    'foilred': ('ff1028', dict(metal=1, rough=.12)), 'foilblue': ('1060ff', dict(metal=1, rough=.12)), 'foilgreen': ('08c050', dict(metal=1, rough=.12)), 'foilpink': ('ff50b0', dict(metal=1, rough=.12)), 'foilpurple': ('9030ff', dict(metal=1, rough=.12)), 'holo': ('ff60c0 60a0ff 60ffe0 fff080 ff60c0', dict(metal=1, rough=.12, t=('noise', 3))), 'pearl': ('f8e8f0 e0ecff', dict(rough=.12, coat=1, metal=.3, t=('noise', 3))),
    'snow': ('e8f2ff ffffff', dict(rough=.9, sss=.3, t=('noise', 8), b=('noise', 50, .4, .01))), 'sand': ('b8905a dcb880', dict(rough=1, t=('noise', 40), b=('noise', 150, .8, .008))), 'moss': ('1c3a0a 4a7a1c 8ab030', dict(rough=1, t=('noise', 14), b=('noise', 60, 1, .03))), 'soil': ('1a0f08 38210f', dict(rough=1, t=('noise', 14), b=('noise', 40, 1, .03))), 'water': ('0a4a6a', dict(glass=.6, rough=.03, ior=1.33, b=('noise', 6, .4, .02))), 'coral': ('ff5a4a ff9a7a', dict(rough=.6, sss=.3, t=('noise', 8), b=('voronoi', 22, 1, .02))), 'moon': ('4a4a4c 9a9894', dict(rough=1, t=('noise', 7), b=('spots', 6, .9, .04))), 'mars': ('5a2010 b0502a', dict(rough=1, t=('noise', 6), b=('noise', 22, .8, .03))),
    'tiger': ('f08a18 0a0604', dict(rough=.7, t=('tiger', 3.4))), 'zebra': ('f4f2ee 0a0a0a', dict(rough=.6, t=('tiger', 3))), 'leopard': ('d8a050 1a0c04', dict(rough=.7, t=('rings', 7))), 'giraffe': ('f0d8a0 a85a18', dict(rough=.7, t=('cells', 5))), 'cow': ('f4f4f0 0c0c0c', dict(rough=.7, t=('noisecut', 2.4))), 'snake': ('2a4a18 8aa040 d8d080', dict(rough=.3, coat=.5, t=('cells', 14), b=('voronoi', 14, .8, .02))), 'dragon': ('5a0408 c01810', dict(rough=.25, metal=.4, coat=.5, t=('cells', 11), b=('voronoi', 11, 1, .035))), 'fishscale': ('0890b0 60f0d8 f0d870', dict(rough=.12, metal=.6, coat=1, t=('cells', 13), b=('voronoi', 13, .8, .025))),
    'camo': ('2a3a1a 5a5a30 1a1a12 7a6a40', dict(rough=.8, t=('steps', 3.2))), 'brick': ('8a3018 6a2410 b0a898', dict(rough=.9, t=('brick', 5), b=('brick', 5, .8, .02))), 'checker': ('f0f0f0 0a0a0a', dict(rough=.2, coat=.7, t=('checker', 5))), 'terrazzo': ('ece6dc e0604a 2a6a7a e0b040 30303a', dict(rough=.2, coat=.6, t=('cells', 16))), 'tartan': ('a01018 0a3a20 f0d050', dict(rough=.9, t=('tartan', 3))), 'hazard': ('ffc808 0c0c0c', dict(rough=.4, t=('hazard', 3))), 'confetti': ('fff8f0 ff3060 20a0ff ffc020 30d060', dict(rough=.25, coat=.6, t=('cells', 12))), 'dots': ('d01030 ffffff', dict(rough=.2, coat=.7, t=('dots', 7))), 'dotsblue': ('0a3ab0 ffffff', dict(rough=.2, coat=.7, t=('dots', 7))), 'galaxy': ('04020c 2a0a5a c030a0 60a0ff', dict(rough=.1, coat=1, t=('noise', 3), glowall=.8)),
    'glow_red': ('ff1008', dict(glowall=1.6)), 'glow_orange': ('ff8a18', dict(glowall=1.6)), 'glow_yellow': ('ffc838', dict(glowall=1.6)), 'glow_green': ('20ff40', dict(glowall=1.28)), 'glow_cyan': ('10d8ff', dict(glowall=1.28)), 'glow_blue': ('1040ff', dict(glowall=1.92)), 'glow_pink': ('ff2090', dict(glowall=1.28)), 'glow_purple': ('8a20ff', dict(glowall=1.6)), 'glow_white': ('fff0d8', dict(glowall=1.28)),
    # Under and behind it: mostly dark
    'black': ('050506', dict(rough=.5)), 'night': ('060a18', dict(rough=.6)), 'plum': ('12061a', dict(rough=.6)), 'wine': ('1c0408', dict(rough=.55)), 'pine': ('04140c', dict(rough=.6)), 'mirror': ('0a0a0c', dict(rough=.06, coat=1)), 'cocoa': ('140a05', dict(rough=.7)), 'navy': ('040c24', dict(rough=.55)), 'teal': ('04201f', dict(rough=.6)), 'charcoal': ('141518', dict(rough=.75, b=('noise', 120, .3, .005))), 'darkwood': ('120804 2a1508', dict(rough=.5, t=('planks', 4), b=('wood', 4, .3, .006))), 'asphalt': ('0c0d0f 1e2024', dict(rough=.9, t=('noise', 80), b=('noise', 120, .8, .008))),
    'darkmoss': ('060c04 142408', dict(rough=1, t=('noise', 14), b=('noise', 50, 1, .03))), 'graveyard': ('0a0806 1c150e', dict(rough=1, t=('noise', 12), b=('noise', 34, 1, .04))), 'darkstone': ('0e0f12 26282e', dict(rough=.8, t=('cells', 5), b=('crackle', 5, 1, .03))), 'darkbrick': ('180a07 241009 0a0908', dict(rough=.9, t=('brick', 4), b=('brick', 4, .8, .02))), 'darktile': ('0a1418 0e1c22 030506', dict(rough=.15, coat=.6, t=('tiles', 5), b=('tiles', 5, .6, .01))), 'deepsea': ('010a1a 022038', dict(rough=.4, t=('noise', 3))), 'stage': ('1a0306', dict(rough=.9, b=('stripes', 9, 1, .08))), 'denim': ('0a1630 14264c', dict(rough=.95, t=('noise', 90), b=('diag', 60, .5, .004))),
    'cream_bg': ('d8c8a8', dict(rough=.8)), 'sky': ('2a78c8', dict(rough=.8)), 'mustard': ('c08a10', dict(rough=.7)), 'salmon': ('d0604a', dict(rough=.7)), 'aqua': ('0a8a90', dict(rough=.6)), 'grassgreen': ('0f4a10 2a7a20', dict(rough=1, t=('noise', 30), b=('noise', 90, 1, .02))), 'lightstone': ('8a8478 b0a898', dict(rough=.9, t=('noise', 10), b=('noise', 40, .5, .012))),
}


def pattern(t, n, l, kind, scale, colors, seed=0):
    """A node with a value from 0 to 1 for the ramp, and whether its colours have hard edges"""
    co, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    l.new(co.outputs['Object'], mp.inputs[0])
    mp.inputs['Location'].default_value = (seed * 1.7, seed * 0.9, seed * 0.4)
    v = mp.outputs[0]
    def m(op, a, b=0.0):
        k = n.new('ShaderNodeMath'); k.operation = op
        for i, q in enumerate((a, b)):
            if hasattr(q, 'links'): l.new(q, k.inputs[i])
            else: k.inputs[i].default_value = q
        return k.outputs[0]
    def noise_(s, detail=4, dist=0.0, vec=v):
        k = n.new('ShaderNodeTexNoise'); k.inputs['Scale'].default_value, k.inputs['Detail'].default_value, k.inputs['Distortion'].default_value = s, detail, dist
        l.new(vec, k.inputs['Vector']); return k.outputs[0]
    def wave(s, direction, dist=0.0, profile='SIN', detail=2.0):
        k = n.new('ShaderNodeTexWave'); k.bands_direction, k.wave_profile = direction, profile
        k.inputs['Scale'].default_value, k.inputs['Distortion'].default_value, k.inputs['Detail'].default_value = s, dist, detail
        l.new(v, k.inputs['Vector']); return k.outputs[1] if len(k.outputs) > 1 else k.outputs[0]
    def vor(s, feature='F1', out='Distance', rand=1.0):
        k = n.new('ShaderNodeTexVoronoi'); k.feature = feature
        k.inputs['Scale'].default_value, k.inputs['Randomness'].default_value = s, rand
        l.new(v, k.inputs['Vector']); return k.outputs[out]
    sp = n.new('ShaderNodeSeparateXYZ'); l.new(v, sp.inputs[0]); x, y, z = sp.outputs
    if kind == 'noise': return m('ADD', m('MULTIPLY', m('SUBTRACT', noise_(scale, 5), 0.5), 2.0), 0.5), False
    if kind == 'steps': return m('ADD', m('MULTIPLY', m('SUBTRACT', noise_(scale, 2), 0.5), 2.2), 0.5), True
    if kind == 'noisecut': return m('ADD', m('MULTIPLY', m('SUBTRACT', noise_(scale, 1.5, 0.6), 0.5), 2.2), 0.5), True
    if kind == 'marble': return m('POWER', wave(scale, 'DIAGONAL', 9, 'SIN', 5), 4.0 if len(colors) == 3 else 1.0), False
    if kind == 'strata': return wave(scale * 0.5, 'Y', 2.0, 'SIN', 3), False
    if kind == 'wood':
        mp.inputs['Scale'].default_value = (7, 0.6, 3); return noise_(scale * 0.6, 6, 0.8), False
    if kind == 'planks':
        mp.inputs['Scale'].default_value = (7, 0.6, 3); return m('MULTIPLY', noise_(scale * 0.6, 6, 0.8), m('GREATER_THAN', m('FRACT', m('MULTIPLY', x, 0.45)), 0.02)), False
    if kind == 'stripes': return wave(scale, 'X', 0.8), False
    if kind == 'wobble': return wave(scale, 'X', 5, 'SIN', 3), False
    if kind == 'diag': return m('GREATER_THAN', m('FRACT', m('MULTIPLY', m('ADD', x, m('MULTIPLY', y, 0.8)), scale)), 0.5), True
    if kind == 'hazard': return m('GREATER_THAN', m('FRACT', m('MULTIPLY', m('ADD', x, y), scale)), 0.5), True
    if kind == 'bands': return m('ADD', m('MULTIPLY', m('ADD', y, m('MULTIPLY', x, 0.25)), -0.5 * scale), 0.5), True
    if kind == 'tiger': return m('GREATER_THAN', wave(scale, 'Y', 5.5, 'SIN', 1.5), 0.62), True
    if kind == 'rings':
        a = vor(scale, 'F1', 'Distance'); b = noise_(scale * 2.2, 1)
        q = m('ABSOLUTE', m('SUBTRACT', a, 0.34)); return m('LESS_THAN', m('ADD', q, m('MULTIPLY', m('SUBTRACT', b, 0.5), 0.35)), 0.085), True
    if kind == 'cells':
        k = n.new('ShaderNodeSeparateColor'); l.new(vor(scale, 'F1', 'Color'), k.inputs[0])
        if len(colors) == 2: return m('GREATER_THAN', vor(scale, 'DISTANCE_TO_EDGE'), 0.07), True
        return k.outputs[0], True
    if kind == 'crackle': return m('SUBTRACT', 1.0, m('MINIMUM', m('MULTIPLY', vor(scale, 'DISTANCE_TO_EDGE'), 9.0), 1.0)), False
    if kind == 'spots': return m('GREATER_THAN', vor(scale), 0.35), True
    if kind == 'dots': return m('LESS_THAN', vor(scale, 'F1', 'Distance', 0.0), 0.47), True
    if kind == 'voronoi': return vor(scale), False
    if kind in ('brick', 'tiles'):
        k = n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value = scale
        for i in range(3): k.inputs[i + 1 if 'Vector' in k.inputs else i].default_value = [(0, 0, 0, 1), (.5, .5, .5, 1), (1, 1, 1, 1)][i]
        k.inputs['Mortar Size'].default_value = 0.025
        if kind == 'tiles': k.offset, k.inputs['Brick Width'].default_value, k.inputs['Row Height'].default_value = 0, 0.5, 0.5
        l.new(v, k.inputs['Vector']); return k.outputs[0], False
    if kind == 'checker':
        k = n.new('ShaderNodeTexChecker'); k.inputs['Scale'].default_value = scale; l.new(v, k.inputs['Vector']); return k.outputs[1], True
    if kind == 'tartan':
        s = lambda c, f, w: m('GREATER_THAN', m('FRACT', m('MULTIPLY', c, f)), w)
        return m('ADD', m('MULTIPLY', m('ADD', s(x, scale, 0.55), s(y, scale, 0.55)), 0.25), m('MULTIPLY', m('MAXIMUM', s(x, scale, 0.95), s(y, scale, 0.95)), 0.6)), True
    raise ValueError(kind)


def mat(name, seed=0, **more):
    colors, o = M[name]
    o = {**o, **more}
    cs = [h(c) for c in colors.split()]
    m = material(name, cs[0] if 't' not in o else cs[0], o.get('metal', 0), o.get('rough', .5), o.get('glass', 0), o.get('ior', 1.45), coat=o.get('coat', 0), sheen=o.get('sheen', 0), sheen_color=h(o.get('tint', 'ffffff')), aniso=o.get('aniso', 0))
    t, n, l, b = nodes(m)
    if o.get('sss'):
        b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Radius'].default_value, b.inputs['Subsurface Scale'].default_value = o['sss'], (1, .5, .3), 0.06
    if 't' in o:
        v, hard = pattern(t, n, l, o['t'][0], o['t'][1], cs, seed)
        r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        r.color_ramp.interpolation = 'CONSTANT' if hard else 'LINEAR'
        k = len(cs)
        e[0].position, e[0].color, e[1].position, e[1].color = 0, (*cs[0], 1), ((k - 1) / k if hard else 1), (*cs[-1], 1)
        for i in range(1, k - 1): e.new(i / k if hard else i / (k - 1)).color = (*cs[i], 1)
        l.new(v, r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
        if 'glow' in o:
            l.new(r.outputs[0], b.inputs['Emission Color'])
            k = n.new('ShaderNodeMath'); k.operation, k.inputs[1].default_value = 'MULTIPLY', o['glow']
            p = n.new('ShaderNodeMath'); p.operation, p.inputs[1].default_value = 'POWER', 3
            l.new(v, p.inputs[0]); l.new(p.outputs[0], k.inputs[0]); l.new(k.outputs[0], b.inputs['Emission Strength'])
        if 'glowall' in o: l.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = o['glowall']
    elif 'glowall' in o:
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*cs[0], 1), o['glowall']
    if 'b' in o:
        kind, scale, strength, depth = o['b']
        v, _ = pattern(t, n, l, kind, scale, [1, 2, 3], seed)
        p = n.new('ShaderNodeBump'); p.inputs['Strength'].default_value, p.inputs['Distance'].default_value = strength, depth
        l.new(v, p.inputs['Height']); l.new(p.outputs[0], b.inputs['Normal'])
    return m
