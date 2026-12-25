"""Three river boulders."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from scenery import *
clear_scene()
def make(m):
    for x, y, S, seed in ((0, 0, (1.5, 1.15, .95), 1), (1.55, -.5, (.75, .85, .55), 2), (-1.15, -.95, (.5, .42, .36), 3)):
        r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=(6, 4, 3)[m.level] - (seed > 1), radius=1); V = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
        for i in range(16): n = r.normal(0, 1, 3); n /= np.linalg.norm(n); q = V @ n - r.uniform(.66, .92); V -= np.where(q > 0, q * .88, 0)[:, None] * n
        k = np.array([noise.fractal(Vector(v) * 1.3 + Vector((seed * 9, 0, 0)), .9, 2.1, 5) * .13 + noise.fractal(Vector(v) * 6 + Vector((0, seed * 5, 0)), .8, 2.1, 3) * .022 for v in V]); V = V * (1 + k)[:, None] * S; V[:, 2] = np.where(V[:, 2] < -S[2] * .45, -S[2] * .45, V[:, 2]) + S[2] * .4; V[:, :2] += (x, y); N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        for i in range(3): np.add.at(N, F[:, i], fn)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; ax = np.abs(fn).argmax(1)
        for a, o in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))): f = F[ax == a]; u, idx = np.unique(f, return_inverse=True); m.mesh("rock", V[u], idx.reshape(-1, 3), V[u][:, o], 0, N[u], True)
export_scenery("boulders", make, dict(category="nature", title="Boulders"))
