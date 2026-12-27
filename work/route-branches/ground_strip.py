"""The ground beside each branch for the 3D people, in the first line's format (work/route-own/data/ground.npz): s, miles from the join along the branch, a row every 0.1 mile; n, miles sideways, a column every 0.02 mile to 1.5 miles each side, positive to the right when looking away from the join (north on both branches); ground_ft[s, n]. Longitude and latitude of every spot are in it too.
Run: python3 work/route-branches/ground_strip.py       After line.py and fetch_ground.py. No network. Writes data/ground_<branch>.npz. Source: USGS 3D Elevation Program"""
from geo import *
from fetch_ground import Ground
def strip(b):
    J = json.load(open(D(f"line_{b}.json"))); F = Flat(b); m = np.array(J["mile"]); P = F.pts(np.column_stack([J["lon"], J["lat"]])); s = np.arange(0, m[-1] + .05, .1); s[-1] = min(s[-1], m[-1]); n = np.round(np.arange(-1.5, 1.501, .02), 2); at = lambda q: np.column_stack([np.interp(q, m, P[:, k]) for k in (0, 1)]); c = at(s); t = at(np.minimum(s + .15, m[-1])) - at(np.maximum(s - .15, 0)); t /= np.hypot(*t.T)[:, None]; right = np.column_stack([t[:, 1], -t[:, 0]]); X, Y = c[:, :1] + right[:, :1] * n[None], c[:, 1:] + right[:, 1:] * n[None]; lon, lat = F.ll(X, Y); g = Ground().at(lon, lat); np.savez_compressed(D(f"ground_{b}.npz"), s=s.astype(np.float32), n=n.astype(np.float32), ground_ft=np.round(g, 1).astype(np.float32), lon=lon.astype(np.float32), lat=lat.astype(np.float32)); return g, s, n
if __name__ == "__main__":
    for b in NAME:
        g, s, n = strip(b); J = json.load(open(D(f"line_{b}.json"))); own = np.interp(s, J["ground_mile"], J["ground_ft"]); off = float(np.nanmedian(np.abs(g[:, len(n) // 2] - own)))
        print(NAME[b], g.shape, f"blank {np.isnan(g).mean():.2%}, {np.nanmin(g):.0f} to {np.nanmax(g):.0f} ft, {os.path.getsize(D(f'ground_{b}.npz')) // 1000} kB; the middle is {off:.1f} ft off the line's own readings (middle value)")
