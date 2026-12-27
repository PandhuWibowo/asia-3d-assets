"""Where the camera stands for the pictures of a hero model. Directions are (degrees around from the front, degrees up). photo.py finds the close-up by itself; what stands here goes first.
whole = direction of the big picture, close = direction of the comparison, at = its middle inside the box around the model (0..1 for width, length from the front, height), span = its width compared to the diagonal of the model."""
VIEWS = dict(
    angkot=dict(close=(52, 8), at=(.98, .16, .36), span=.27),
    downhill_bike=dict(whole=(-46, 11), close=(-62, 15), at=(.5, .52, .50), span=.25),
)
LOOK_FROM = [(38, 12), (-38, 12), (20, 30), (-55, 25), (60, 25)]
def view(name): return {**dict(whole=(38, 14), close=None), **VIEWS.get(name, {})}
def closeup(stage, name, lo, hi, P, M, bonus):
    """(direction, target, distance) of the comparison"""
    v = view(name)
    if v["close"]: return v["close"], lo + (hi - lo) * v["at"], v["span"] * stage.size / (.036 / .085)
    return stage.find(P, M, bonus, LOOK_FROM)
