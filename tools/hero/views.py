"""Where the camera stands for the pictures of a hero model. Directions are (degrees around from the front, degrees up).
whole = the big picture, close = the comparison, at = its middle inside the box around the model (0..1 for width, length from the front, height), span = its width compared to the diagonal of the model."""
VIEWS = dict(
    angkot=dict(close=(52, 8), at=(.98, .16, .36), span=.27),
)
def view(name): return {**dict(whole=(38, 14), away=1., close=(38, 12), at=(.6, .3, .6), span=.3), **VIEWS.get(name, {})}
