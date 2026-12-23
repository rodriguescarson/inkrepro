"""push_probe.py <out_slug> [--gpu] [--blocks "z0,y0,x0;..."] [--stride 4] [--ckpt-glob '/kaggle/input/**/ckpt/rot_ckpt_003000.pth'] [--source fl-rot-main]

Private kernel for the no-mesh 3D reading probe (run/s3d/probe_template.py) on PHerc0343, around the seed of my own grown
patch (letter 5 of the published First Letters reading). Everything the prediction uses is the public volume and the public
ink_9um checkpoint. The level mesh of that patch is embedded only for the comparison afterwards, and the ordinary
mesh-based read of the same surface comes from the earlier private kernel's output. DRY=1 writes the kernel and stops."""
import json, os, subprocess, sys
import numpy as np, tifffile
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, '..', '..')); slug = sys.argv[1]
opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
gpu = '--gpu' in sys.argv; N = 256
blocks = [dict(zip(('z0', 'y0', 'x0'), [int(v) for v in b.split(',')])) for b in opt('--blocks', '10368,4352,5760').split(';')]
assert all(v % 128 == 0 for b in blocks for v in b.values())
m = os.path.join(root, 'results', 'rot', 'meshes', 'k343_L5_lvx'); X, Y, Z = [tifffile.imread(os.path.join(m, k + '.tif')) for k in 'xyz']
meta = json.load(open(os.path.join(m, 'meta.json'))); step = int(round(1 / meta['scale'][0])); inside = np.zeros(X.shape, bool)
for b in blocks: inside |= (X > 0) & (X >= b['x0'] - 24) & (X < b['x0'] + N + 24) & (Y >= b['y0'] - 24) & (Y < b['y0'] + N + 24) & (Z >= b['z0'] - 24) & (Z < b['z0'] + N + 24)
rr, cc = np.nonzero(inside); assert len(rr), 'the mesh does not pass through these blocks'
r0, r1, c0, c1 = max(0, rr.min() - 1), min(X.shape[0], rr.max() + 2), max(0, cc.min() - 1), min(X.shape[1], cc.max() + 2)
mesh = dict(r0=int(r0), c0=int(c0), step=step, x=np.round(X[r0:r1, c0:c1], 2).tolist(), y=np.round(Y[r0:r1, c0:c1], 2).tolist(), z=np.round(Z[r0:r1, c0:c1], 2).tolist())
if '--oracle' in sys.argv:
    # DIAGNOSTIC: the same block read with frames taken from the held-out mesh, to bound what a perfect frame would give.
    # A = mesh normal + the mesh's own row/column directions (text level); B = mesh normal + the scroll axis projected on the sheet (what a mesh-free method could know)
    P = np.stack([Z, Y, X], -1).astype(np.float64); du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); out = []
    for b in blocks:
        o = np.array([b['z0'], b['y0'], b['x0']], float); A_, B_ = [], []
        for r in range(int(r0), int(r1), 3):                       # every third grid point = 60 voxels apart, so 128-wide tiles overlap by about half
            for c in range(int(c0), int(c1), 3):
                if not inside[r, c] or min(X[r, c], X[r, min(c + 1, X.shape[1] - 1)], X[min(r + 1, X.shape[0] - 1), c], X[r, max(c - 1, 0)], X[max(r - 1, 0), c]) <= 0: continue
                q = P[r, c] - o
                if np.any(q < 40) or np.any(q > N - 41): continue
                a = du[r, c] / np.linalg.norm(du[r, c]); bb = dv[r, c] / np.linalg.norm(dv[r, c]); n = np.cross(a, bb); n /= np.linalg.norm(n); bb = np.cross(n, a)
                if n @ np.array([0.0, P[r, c][1] - 4297, P[r, c][2] - 4297]) < 0: n = -n; a = -a          # normal pointing away from the centre line, frame kept right-handed like the estimated one
                A_.append(dict(c=q.tolist(), n=n.tolist(), a=a.tolist(), b=np.cross(n, a).tolist() if False else bb.tolist()))
                zz = np.array([1.0, 0.0, 0.0]); b2 = zz - (zz @ n) * n; b2 /= np.linalg.norm(b2); a2 = np.cross(n, b2); B_.append(dict(c=q.tolist(), n=n.tolist(), a=a2.tolist(), b=b2.tolist()))
        Rr = int(opt('--oracle-R', 24)); out += [dict(b, oracle_tiles=A_, R=Rr, stride=2, label='oracle frame, text level'), dict(b, oracle_tiles=B_, R=Rr, stride=2, label='oracle normal, scroll-axis frame')]
        print('oracle tiles', len(A_), 'per variant, R', Rr)
    blocks = out
if '--local' in sys.argv:
    # frames from the block alone, no mesh: a local structure tensor at every read position. The mesh window above is still embedded, for scoring only.
    from scipy import ndimage as ndi
    A = np.load(opt('--local', '')).astype(np.float32); assert A.shape == (N, N, N) and len(blocks) == 1
    sg, rho = float(opt('--sigma', 2.0)), float(opt('--rho', 24.0)); g = np.gradient(ndi.gaussian_filter(A, sg))
    S = {(i, j): ndi.gaussian_filter(g[i] * g[j], rho, truncate=2.5) for i in range(3) for j in range(i, 3)}
    def top(M):
        w, V = np.linalg.eigh(M); return V[:, -1]
    def at(p):
        z, y, x = [int(round(v)) for v in p]; M = np.zeros((3, 3))
        for (i, j), v in S.items(): M[i, j] = M[j, i] = v[z, y, x]
        return top(M)
    def frame(n):
        n = n / np.linalg.norm(n); zz = np.array([1.0, 0.0, 0.0]); b_ = zz - (zz @ n) * n; b_ /= np.linalg.norm(b_); a_ = np.cross(n, b_); return n, a_ / np.linalg.norm(a_), b_
    b = blocks[0]; c = np.array([(N - 1) / 2.0] * 3); M0 = np.zeros((3, 3))
    for (i, j), v in S.items(): M0[i, j] = M0[j, i] = v[64:192, 64:192, 64:192].mean()
    n0 = top(M0)
    if n0 @ np.array([0.0, c[1] + b['y0'] - 4297, c[2] + b['x0'] - 4297]) < 0: n0 = -n0
    n0, a0, b0 = frame(n0); tiles = []; dev = []
    for ta in (-64, 0, 64):
        for tb in (-64, 0, 64):
            for r in range(-112, 113, 8):
                pt = c + ta * a0 + tb * b0 + r * n0
                if np.any(pt < 40) or np.any(pt > N - 41): continue
                n = at(pt)
                if n @ n0 < 0: n = -n
                n, a_, b_ = frame(n); tiles.append(dict(c=pt.tolist(), n=n.tolist(), a=a_.tolist(), b=b_.tolist())); dev.append(float(np.degrees(np.arccos(min(1.0, n @ n0)))))
    blocks = [dict(b, oracle_tiles=tiles, R=12, stride=4, label=f'frames from the block alone (local structure tensor, sigma {sg}, rho {rho})')]
    print('local frames', len(tiles), 'read positions; block normal (z,y,x)', np.round(n0, 3).tolist(), 'local normals differ from it by up to', round(max(dev), 1), 'deg, median', round(float(np.median(dev)), 1))
b1 = json.load(open(os.path.join(root, 'run', 'kaggle', 'cfg', 'b1.json'))); mm = next(x for x in b1['models'] if x['key'] == 's42')
model = dict(name=mm['ckpt'], url=mm['files'][0]['url'])
if '--ckpt-glob' in sys.argv: model['glob'] = opt('--ckpt-glob', '')
cfg = dict(villa_commit=b1['villa_commit'], budget_min=int(opt('--budget', 150)), block=N, blocks=blocks, model=model,
           volume='https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc0343/volumes/20250521140437-8.640um-1.2m-116keV-masked.zarr',
           centre_yx=[4297, 4297], tiles_a=opt('--tiles-a', '-64,0,64'), tiles_b=opt('--tiles-b', '-64,0,64'), R=int(opt('--R', 128)), stride=int(opt('--stride', 4)),
           batch=16 if gpu else 8, slab=int(opt('--slab', 6)), mesh=mesh, standard_glob='/kaggle/input/**/maps/k343_L5_lvx__base__d+0*.tif')
src = open(os.path.join(here, 'probe_template.py')).read(); assert "'''" not in json.dumps(cfg) and src.count("r'''__CFG__'''") == 1
d = os.path.join(root, 'run', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True); p = os.path.join(d, 'run.py'); open(p, 'w').write(src.replace('__CFG__', json.dumps(cfg)))
source = opt('--source', 'fl-rot-main')
km = {"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": gpu, "enable_tpu": False,
      "enable_internet": True, "dataset_sources": [], "competition_sources": [], "kernel_sources": ["carsonrodrigues/" + s for s in source.split(',')], "model_sources": []}
if gpu: km["machine_shape"] = "NvidiaTeslaT4"
json.dump(km, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1); subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
print('kernel written', slug, 'gpu' if gpu else 'cpu', 'blocks', [dict({k: v for k, v in x.items() if k != 'oracle_tiles'}, tiles=len(x.get('oracle_tiles', []))) for x in blocks], 'mesh window rows', (int(r0), int(r1)), 'cols', (int(c0), int(c1)), 'grid points inside', int(inside.sum()), 'stride', cfg['stride'])
if os.environ.get('DRY') == '1': sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
