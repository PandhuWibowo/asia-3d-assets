"""The faces of the characters. Every one is an invented person: mixed from the nine heads and then shaped by hand, so that no two characters look alike and none looks like somebody who exists.
FACES[name] = (group, shares of the heads, gentle pushes as in person.Face, how much of an expression rests in the face)."""
from person import DATA, Face
WIDE = lambda k: (.050, .592, .034, .030, (k, 0, 0))            # the wings of the nose, k millimetres to each side
TIP = lambda front, up=0.: (0, .600, .034, .034, (0, front, up))
BRIDGE = lambda front: (0, .675, .034, .055, (0, front, 0))
JAW = lambda out, down=0.: (.265, .345, .075, .075, (out, 0, -down))
CHIN = lambda front, down=0.: (0, .285, .075, .055, (0, front, -down))
CHEEK = lambda out, front=0.: (.225, .52, .080, .080, (out, front, 0))
BONE = lambda out, front=0.: (.250, .630, .070, .055, (out, front, 0))
BROW = lambda front: (.110, .793, .100, .024, (0, front, 0))
LIPS = lambda front: (0, .430, .078, .048, (0, front, 0))
BAGS = lambda k: (.150, .672, .055, .018, (0, k, -.4 * k))
CORNER = lambda up: (.112, .442, .032, .032, (0, 0, up))
FACES = {
    "civil_servant_man": ("m", dict(man_01=.75, man_02=.15, man_03=.25, man_05=-.15), (WIDE(.8), JAW(-1.6), CHIN(.8), BONE(1.2, .5), LIPS(.2), CORNER(.9)), {"smile": .24}),
    "police_officer": ("m", dict(man_01=.85, man_04=-.35, man_03=.50), (WIDE(1.2), JAW(3.0), CHIN(2.0, .8), BROW(1.4), CHEEK(-1.4, -.8), TIP(-1.0)), {"smile": .06}),
    "tax_officer": ("m", dict(man_02=.75, man_04=.45, man_03=-.20), (CHEEK(3.2, 1.6), JAW(2.0, 1.4), BAGS(.8), WIDE(.8), CORNER(1.0), CHIN(-.6)), {"smile": .22}),
    "soldier": ("m", dict(man_01=1.55, man_02=-.35, man_04=-.20), (JAW(2.4), CHEEK(-2.2, -1.4), CHIN(1.8), BONE(1.4), WIDE(1.0), LIPS(.5)), None),
    "doctor": ("f", dict(woman_03=.55, woman_02=.45), (JAW(-1.0), CHIN(.4, .8), BRIDGE(.4), CHEEK(-.6, -.2), CORNER(.8)), {"smile": .20}),
    "pilot": ("m", dict(man_03=.95, man_01=.35, man_05=-.30), (JAW(1.4), BRIDGE(.8), CHIN(2.0, .8), CORNER(1.0), CHEEK(-1.0, -.6)), {"smile": .24}),
    "farmer": ("m", dict(man_04=.80, man_01=.75, man_05=-.55), (CHEEK(-3.0, -2.6), BONE(2.0, 1.0), WIDE(2.0), BAGS(1.2), JAW(-1.2), LIPS(.5)), {"smile": .22}),
    "shopkeeper": ("f", dict(woman_04=.55, woman_01=.75, woman_03=-.30), (CHEEK(2.4, 1.4), JAW(2.2, .8), WIDE(1.4), LIPS(.4), CORNER(1.0)), {"smile": .30}),
    "ojol_rider": ("m", dict(man_01=1.25, man_05=-.35, man_02=.10), (JAW(-3.0), CHIN(-1.2, -.6), WIDE(1.6), LIPS(1.2), CORNER(1.0), BRIDGE(-.8)), {"smile": .28}),
    "villager_man": ("m", dict(man_04=.70, man_01=.20, man_05=.10), (CHEEK(-2.0, -1.8), BONE(1.6, 1.0), WIDE(1.6), BAGS(.8), CORNER(1.0), CHIN(.8)), {"smile": .26}),
    "melayu_man": ("m", dict(man_01=.45, man_03=.45, man_02=.35, man_04=-.25), (JAW(.8), CHIN(1.4, 1.4), CHEEK(1.2, .8), CORNER(.9)), {"smile": .20}),
    "minang_man": ("m", dict(man_03=.60, man_04=.35, man_01=.05), (JAW(2.0), BONE(1.6, .8), BROW(1.2), CHIN(1.0), BRIDGE(.6)), {"smile": .12}),
    "javanese_man": ("m", dict(man_01=.70, man_02=.75, man_03=-.45), (JAW(-2.4), CHIN(.2, 1.2), BRIDGE(-.8), BONE(1.0, .6), CORNER(1.0), LIPS(.4)), {"smile": .20}),
    "balinese_man": ("m", dict(man_01=.95, man_03=.50, man_02=-.45), (JAW(1.0), CHEEK(-1.8, -1.0), LIPS(1.2), WIDE(1.2), BONE(1.6), BROW(.8)), {"smile": .22}),
    "batak_toba_man": ("m", dict(man_01=.75, man_03=.35, man_04=.15, man_02=-.25), (JAW(5.0), CHIN(2.0, -.8), BONE(3.0, 1.2), WIDE(2.2), BROW(1.8), TIP(-.6)), {"smile": .10}),
    "simalungun_man": ("m", dict(man_04=.95, man_01=.25, man_02=-.20), (JAW(3.4), BONE(2.2, 1.0), WIDE(1.6), BAGS(.6), LIPS(.5), BRIDGE(-.8)), {"smile": .18}),
    "civil_servant_woman": ("f", dict(woman_01=.55, woman_04=.20, woman_03=.25), (JAW(.8), CHEEK(1.0, .8), WIDE(.4), CORNER(.8)), {"smile": .24}),
    "villager_woman": ("f", dict(woman_01=.40, woman_04=.60), (CHEEK(.8, .4), WIDE(1.0), BONE(1.0, .5), CORNER(.8)), {"smile": .26}),
    "javanese_woman": ("f", dict(woman_01=.65, woman_02=.35), (JAW(-.6), WIDE(.3), CORNER(.8), LIPS(.3)), {"smile": .22}),
    "balinese_woman": ("f", dict(woman_01=.80, woman_03=.35, woman_02=-.15), (JAW(-.8), BONE(.6, .4), LIPS(.5), CORNER(.8)), {"smile": .24}),
    "minang_woman": ("f", dict(woman_01=.45, woman_03=.45, woman_02=.10), (CHEEK(.6, .6), CHIN(.6), CORNER(.8)), {"smile": .22}),
    "batak_toba_woman": ("f", dict(woman_01=.70, woman_04=.45, woman_02=-.15), (JAW(1.8), BONE(1.4, .6), WIDE(1.0), CHIN(.6)), {"smile": .20}),
    "simalungun_woman": ("f", dict(woman_01=.35, woman_02=.25, woman_04=.40), (JAW(1.0), BONE(.8, .6), CHEEK(.8, .6), WIDE(.6)), {"smile": .22}),
}
def person(name, base, **look):
    """(the name of the face, the look) of a character: the skin, brows, and eyes of the head `base`, the face of FACES, and whatever is given on top."""
    from hairdo import look_of
    group, parts, sculpt, rest = FACES[name]; return DATA.mixed(name + "_face", parts), {**look_of(base), "sculpt": sculpt, "rest": rest or {}, **look}
