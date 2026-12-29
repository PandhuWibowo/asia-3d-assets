"""Where the camera stands for the pictures of a hero model. Directions are (degrees around from the front, degrees up). photo.py finds the close-up by itself; what stands here goes first.
whole = direction of the big picture, close = direction of the comparison, at = its middle inside the box around the model (0..1 for width, length from the front, height), span = its width compared to the diagonal of the model.
Rooms are photographed from the inside: inside = (where the camera stands, what it looks at) of the big picture, near = the same for the comparison, lens = focal lengths of both, light = exposure."""
VIEWS = dict(
    angkot=dict(close=(52, 8), at=(.98, .16, .36), span=.27),
    potholed_road=dict(whole=(28, 24), close=(-20, 24), at=(.56, .37, .46), span=.17), muddy_road=dict(whole=(28, 24), close=(12, 24), at=(.50, .30, .46), span=.17), cracked_road=dict(whole=(28, 26), close=(-20, 28), at=(.55, .50, .47), span=.17),
    broken_concrete_road=dict(whole=(24, 26), close=(-14, 20), at=(.42, .52, .50), span=.19), washed_out_road=dict(whole=(38, 24), close=(60, 22), at=(.64, .50, .42), span=.21), collapsed_road=dict(whole=(-38, 30), close=(-72, 26), at=(.42, .50, .50), span=.21),
    office_room=dict(inside=((3.7, -2.75, 1.75), (-1.6, 1.0, .85)), near=((1.15, -2.2, 1.45), (-1.35, -.35, .72)), lens=(21, 34), light=1.9),
    ampera_bridge=dict(close=(24, 9), at=(.62, .447, .34), span=.034), kl_tower=dict(close=(28, 8), at=(.62, .22, .745), span=.062), gbk_stadium=dict(close=(18, 10), at=(.56, .02, .40), span=.075), monas=dict(close=(28, 10), at=(.52, .42, .155), span=.105), borobudur=dict(close=(24, 16), at=(.56, .335, .80), span=.060), lawang_sewu=dict(close=(30, 8), at=(.50, .08, .25), span=.20), colonial_long_block=dict(close=(28, 9), at=(.70, .12, .36), span=.20),  # as near as a visitor would stand
    plastic_chair=dict(whole=(32, 14), close=(38, 18), at=(.78, .36, .54), span=.46), potted_plant=dict(whole=(28, 10), close=(24, 34), at=(.50, .44, .40), span=.44), goods_sack=dict(whole=(28, 14), close=(16, 24), at=(.62, .30, .62), span=.52),
    suitcase_river=dict(whole=(-30, 12), close=(-24, 14), at=(.61, .02, .37), span=.20), suitcase_horizon=dict(whole=(-30, 12), close=(-24, 14), at=(.60, .02, .70), span=.24), suitcase_anyaman=dict(whole=(-30, 12), close=(-26, 16), at=(.48, .02, .73), span=.22),
    suitcase_terrace=dict(whole=(-30, 12), close=(-20, 12), at=(.31, .02, .70), span=.22), suitcase_doors=dict(whole=(-30, 12), close=(-28, 14), at=(.48, .02, .78), span=.26), suitcase_lurik=dict(whole=(-30, 12), close=(-24, 16), at=(.48, .02, .69), span=.26),
    leather_weekender=dict(whole=(-28, 14), close=(-20, 14), at=(.50, .22, .33), span=.30), golf_bag=dict(whole=(-34, 14), close=(-20, 10), at=(.49, .08, .52), span=.24),
    downhill_bike=dict(whole=(-46, 11), close=(-62, 15), at=(.5, .52, .50), span=.25),
    **{f"bike_{n}": dict(whole=w) for n, w in dict(frame=(-62, 12), fork=(40, 26), shock=(-38, 28), handlebar=(32, 24), brake_front=(-40, 24), brake_rear=(62, 20), shifter=(62, 20), saddle=(38, 22), seatpost=(40, 26), crankset=(30, 42), pedal=(38, 30), chain=(28, 40), cassette=(35, 32), chain_guide=(30, 44), derailleur=(25, 40), wheel_front=(58, 9), wheel_rear=(-58, 9), tyre=(52, 12), rim=(52, 12), brake_disc=(30, 40)).items()},
)
LOOK_FROM = [(38, 12), (-38, 12), (20, 30), (-55, 25), (60, 25)]
def view(name): return {**dict(whole=(38, 14), close=None), **VIEWS.get(name, {})}
def closeup(stage, name, lo, hi, P, M, bonus):
    """(direction, target, distance) of the comparison"""
    v = view(name)
    if v["close"]: return v["close"], lo + (hi - lo) * v["at"], v["span"] * stage.size / (.036 / .085)
    return stage.find(P, M, bonus, LOOK_FROM)
