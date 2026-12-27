"""Large things in the dark, and a few more worlds (see personas34.py and personas35.py)"""
from personas36 import *

T = 'with'

# ---- Solveig Aune, lights shop windows after closing time, Bodo ----
big('Animals', lay_on,
    on_owl=dict(on='owl', size=1.56, y=.04, at=(0, -.30), box=(.56, .72), ink=('ffd860',), edge='301808', bg='0a0c1c', font='griffy', light=200),
    on_turtle=dict(on='turtle', size=1.70, at=(0, .14), box=(.52, .66), ink=('f8ffe0',), edge='0c3818', bg='06181c', font='baloo2', light=210))
big('Space', lay_on,
    on_saucer=dict(on='flying_saucer', size=1.74, y=-.10, at=(0, .42), box=(.56, .70), ink=('a0ff70',), edge='103018', bg='080618', font='orbitron', light=210))
big('Music scenes', lay_on,
    on_drum=dict(on='drum', size=1.66, at=(0, -.10), box=(.56, .66), ink=('ffffff',), edge='301018', bg='14080c', font='shrikhand', light=220),
    on_radio=dict(on='radio', size=1.70, at=(.02, -.16), box=(.50, .60), ink=('ffd060',), edge='381c08', bg='100c0a', font='fascinate', light=220))
big('Games of thought', lay_on,
    on_puzzle=dict(on='puzzle_piece', size=1.60, at=(-.03, -.08), box=(.54, .74), ink=('ffffff',), edge='0c3c14', bg='081410', font='sigmarone', light=220))
big('Horror', lay_on,
    on_pumpkin=dict(on='jack-o-lantern', size=1.60, y=.34, at=(0, -.62), box=(.62, .66), ink=('ffb020',), edge='301000', bg='0c0814', font='eater', light=190),
    on_gravestone=dict(on='headstone', size=1.70, at=(0, .02), box=(.50, .70), ink=('b8ff80',), edge='142010', bg='0a0c14', font='nosifer', light=200))
big('Everyday life', lay_on,
    on_lamp=dict(on='light_bulb', size=1.76, at=(0, .28), box=(.54, .72), ink=('7a3800',), edge='fff4c0', bg='0c0a12', font='pacifico', light=210),
    on_camera=dict(on='camera', size=1.60, at=(0, -.06), box=(.46, .56), ink=('ffffff',), edge='101418', bg='0c0e14', font='passionone', light=230))

# ---- Mateus Oliveira, has a night kiosk and names every neon tube, Porto ----
big('Food', lay_with,
    midnight_snack=dict(**{T: ('hamburger', 'hot_dog', 'taco', 'pizza', 'sushi', 'french_fries', 'burrito', 'popcorn', 'doughnut', 'pretzel', 'steaming_bowl')}, ink=('ffb030', 'ff5870', '58e0c8', 'f880d8', 'a0e850'), place='under', bg='100c18', font='londrinasolid'),
    ice_parlour=dict(**{T: ('soft_ice_cream', 'ice_cream', 'shaved_ice', 'cupcake', 'shortcake', 'custard', 'cookie', 'cherries')}, ink=('ffb8d8', 'b8f0e0', 'fff0b0', 'd0c0ff'), edge='583048', place='corner', bg=('301838', '603058'), font='sniglet'))
big('Animals', lay_with,
    deep_friends=dict(**{T: ('octopus', 'jellyfish', 'squid', 'blowfish', 'spouting_whale', 'shark', 'lobster', 'crab', 'seal', 'tropical_fish')}, ink=('60f0ff', 'ff90c8', 'ffe070', '90ffb0', 'c0a0ff'), place='top', bg=('021018', '043048'), font='rubikbubbles'),
    night_garden=dict(**{T: ('butterfly', 'snail', 'hedgehog', 'frog', 'bat', 'owl', 'beetle', 'raccoon', 'fox', 'mouse')}, ink=('c8ff90', 'ffd888', 'b8e8ff', 'ffb8e0'), place='under', bg=('04100c', '0c2c20'), font='emilyscandy'))
big('Sport', lay_with,
    trophy_night=dict(**{T: ('trophy', 'sports_medal', '1st_place_medal', '2nd_place_medal', '3rd_place_medal')}, ink=('ffd040',), edge='402000', place='under', bg='0c0a10', font='seymourone'))
big('Travel', lay_with,
    night_flights=dict(**{T: ('airplane', 'helicopter', 'rocket', 'airplane_departure', 'parachute', 'small_airplane')}, ink=('ffffff', 'ffe080', '90d8ff'), edge='182850', place='top', bg=('0c1028', '203060'), font='michroma'))

# ---- Aino Lahti, builds dioramas that are only lit by a torch, Oulu ----
big('Nature', lay_world,
    northern_cabin=dict(ink=('d8fff0',), edge='083838', font='uncialantiqua', bg=('30c890', '104858', '060c20'), hills=((-.56, '98b8d8', -.10, 71, .08), (-.86, 'd8e8f8', .10, 72, .05)), things=(('evergreen_tree', -.46, -.46, .02, .52), ('evergreen_tree', .48, -.54, .0, .40), (('fox', 'deer', 'owl', 'polar_bear', 'raccoon', 'rabbit'), .16, -.76, .26, .50)), specks=('ffffff', 36, .008, 1.5), sun=('c0ffe8', '6090ff')),
    mushroom_glade=dict(ink=('ffe8b0',), edge='3c1838', font='hennypenny', bg=('385878', '1c2850', '0c1024'), hills=((-.60, '1c3830', -.10, 73, .10), (-.88, '285040', .10, 74, .06)), things=(('mushroom', -.38, -.64, .12, .66), ('mushroom', .46, -.74, .04, .40), (('snail', 'frog', 'hedgehog', 'butterfly', 'mouse', 'lady_beetle'), .14, -.84, .30, .38)), specks=('c8ff90', 34, .011, 2.2), sun=('ffe0b0', '5080ff')))
big('Film poster genres', lay_world,
    monster_city=dict(ink=('ff6848',), edge='200810', font='bangers', bg=('c04838', '502048', '100818'), hills=((-.80, '201828', .06, 75, .02),), things=((('t-rex', 'octopus', 'gorilla', 'dragon', 'flying_saucer', 'robot'), .24, -.58, .24, .80),), specks=('ffb060', 26, .010, 1.8), sun=('ffb090', '6050ff')))
big('Space', lay_world,
    moon_base=dict(ink=('e0ecff',), edge='303858', font='audiowide', bg=('283058', '0c1028', '020308'), hills=((-.58, '8088a0', -.10, 76, .06), (-.86, 'a8b0c4', .10, 77, .05)), things=(('satellite_antenna', -.42, -.56, .06, .50), (('astronaut', 'robot', 'rocket', 'alien', 'dog_face', 'telescope'), .28, -.74, .22, .58), ('globe_showing_europe-africa', .40, .90, -.8, .36)), specks=('ffffff', 60, .008, 1.5), sun=('f0f4ff', '5068c0')))
big('Winter festivities', lay_world,
    christmas_night=dict(ink=('ffd870',), edge='481018', font='sonsieone', bg=('283868', '141c44', '080a20'), hills=((-.58, 'a8bce0', -.10, 78, .08), (-.86, 'e8f0ff', .10, 79, .05)), things=(('christmas_tree', -.40, -.52, .06, .70), (('snowman', 'deer', 'santa_claus', 'wrapped_gift', 'penguin', 'polar_bear', 'mrs_claus'), .26, -.74, .24, .56), ('glowing_star', .44, .92, -.7, .28)), specks=('ffffff', 50, .010, 1.0), sun=('fff0d0', '7090ff')))
