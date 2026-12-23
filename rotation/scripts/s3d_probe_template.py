# fl-s3d-probe: can a stock 2D ink model read ink inside a small 3D block with no mesh?
# One or more 256-voxel blocks of a public scroll volume. In each block: estimate the sheet normal of every 128-wide column from the
# structure tensor of the block itself, resample the column as a stack of planes along that normal, slide a 17-layer window
# along the stack, read every window with the unmodified ink model (the stock inference command on one mosaic surface volume),
# and write each 2D ink map back into the block at the window's centre. Nothing from outside the block is used to make the
# prediction. A held-out mesh is used ONLY afterwards, to project the 3D result onto the same pixels as the ordinary
# mesh-based read of that surface, so the two can be compared. This is a go / no-go probe, not a result.
import glob, json, os, shutil, subprocess, sys, threading, time
CFG = json.loads(r'''__CFG__''')
T0 = time.time()
OUT = '/kaggle/working/out'; os.makedirs(OUT + '/logs', exist_ok=True)
TMP = '/kaggle/tmp/fl' if os.path.isdir('/kaggle/tmp') else '/tmp/fl'; os.makedirs(TMP, exist_ok=True)
LOGF = open(os.path.join(OUT, 'run.log'), 'a'); LOCK = threading.Lock()
def log(*a):
    s = f"[{time.time() - T0:7.0f}s] " + ' '.join(str(x) for x in a)
    with LOCK: print(s, flush=True); LOGF.write(s + '\n'); LOGF.flush()
ENV = {k: v for k, v in os.environ.items() if not (k.startswith('UV_') or k.startswith('PIP_') or k in ('PYTHONPATH',))}
ENV.update(UV_CACHE_DIR=TMP + '/uvcache', UV_LINK_MODE='copy', UV_HTTP_TIMEOUT='600', LC_ALL='C.UTF-8', TQDM_MININTERVAL='30',
           PATH=os.path.expanduser('~/.local/bin') + ':' + ENV.get('PATH', ''))
def sh(cmd, name, timeout=3600, env=None, keep=True, ntail=2):
    lf = os.path.join(OUT, 'logs', name + '.log'); t = time.time()
    with open(lf, 'w') as f:
        try: rc = subprocess.run(cmd, shell=True, executable='/bin/bash', stdout=f, stderr=subprocess.STDOUT, env=env or ENV, timeout=timeout).returncode
        except subprocess.TimeoutExpired: rc = 124
    tail = ' | '.join(open(lf, errors='replace').read().replace('\r', '\n').strip().splitlines()[-ntail:])[-900:]
    if keep or rc != 0: log(f"{name}: rc={rc} {time.time() - t:.0f}s :: {tail}")
    else: os.remove(lf)
    return rc
def left(): return CFG.get('budget_min', 120) * 60 - (time.time() - T0)
sh('nvidia-smi; nproc; free -g | head -2', 'system')
NGPU = int(subprocess.run('nvidia-smi -L 2>/dev/null | grep -c GPU', shell=True, capture_output=True, text=True).stdout.strip() or 0)
log('gpus', NGPU)

# ------------------------------------------------------------------ environment: villa's vesuvius at the pinned commit (inference only, unpatched)
V = TMP + '/villa'; PY = V + '/vesuvius/.venv/bin/python'
sh('curl -LsSf https://astral.sh/uv/install.sh | sh', 'uv_install', 600)
sh(f"rm -rf {V} && mkdir -p {V} && cd {V} && git init -q && git remote add origin https://github.com/ScrollPrize/villa.git && "
   f"git fetch -q --depth 1 origin {CFG['villa_commit']} && git checkout -q FETCH_HEAD && git rev-parse HEAD", 'villa_clone', 900)
rc = sh(f"cd {V}/vesuvius && uv sync --frozen --extra models --extra label-transfer --no-install-package volume-cartographer", 'uv_sync', 2400)
if rc != 0: rc = sh(f"cd {V}/vesuvius && uv sync --extra models --no-install-package volume-cartographer", 'uv_sync_unfrozen', 2400)
if rc != 0: log('ABORT environment'); sys.exit(0)
chk = "import torch;print(torch.__version__, int(torch.cuda.is_available()), torch.cuda.device_count(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '-')"
r = subprocess.run([PY, '-c', chk], capture_output=True, text=True, env=ENV); log('torch', r.stdout.strip(), r.stderr.strip()[-200:])
if ' 1 ' not in r.stdout and NGPU > 0:
    tv = subprocess.run([PY, '-c', "import torch;print(torch.__version__.split('+')[0])"], capture_output=True, text=True, env=ENV).stdout.strip()
    vv = subprocess.run([PY, '-c', "import torchvision;print(torchvision.__version__.split('+')[0])"], capture_output=True, text=True, env=ENV).stdout.strip()
    sh(f"uv pip install --python {PY} --reinstall torch=={tv}+cu126" + (f" torchvision=={vv}+cu126" if vv else '') +
       " --index https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match", 'torch_cu126', 1800)
    r = subprocess.run([PY, '-c', chk], capture_output=True, text=True, env=ENV); log('torch after reinstall', r.stdout.strip(), r.stderr.strip()[-300:])
    if ' 1 ' not in r.stdout: log('ABORT no cuda in the venv'); sys.exit(0)
sh(f"uv pip install --python {PY} tifffile numcodecs opencv-python-headless pillow requests scipy", 'extras', 900)
if sh(f"{PY} -m vesuvius.ink_detection.inference.infer --help", 'infer_help', 300) != 0: log('ABORT infer --help'); sys.exit(0)

# ------------------------------------------------------------------ helper (runs in the venv)
HELPER = TMP + '/helper_s3d.py'
open(HELPER, 'w').write(r'''
import glob, json, os, sys
import numpy as np
def fetch(base, z0, y0, x0, n, out):
    """a chunk-aligned n^3 block of a public zarr v2 volume (uint8, 128^3 chunks, no compressor; a missing chunk is zeros)"""
    import requests
    za = requests.get(base + '/0/.zarray', timeout=60).json(); assert za['compressor'] is None and za['dtype'] == '|u1' and za['chunks'] == [128, 128, 128], za
    z0, y0, x0, n = int(z0), int(y0), int(x0), int(n); assert z0 % 128 == y0 % 128 == x0 % 128 == n % 128 == 0
    A = np.zeros((n, n, n), np.uint8); got = miss = 0
    for i in range(n // 128):
        for j in range(n // 128):
            for k in range(n // 128):
                u = f"{base}/0/{z0 // 128 + i}/{y0 // 128 + j}/{x0 // 128 + k}"
                for attempt in range(4):
                    try: r = requests.get(u, timeout=120); break
                    except Exception as e: r = None
                if r is None or r.status_code not in (200, 404, 403): print('FETCH FAILED', u, getattr(r, 'status_code', None)); sys.exit(3)
                if r.status_code != 200: miss += 1; continue
                c = np.frombuffer(r.content, np.uint8); assert c.size == 128 ** 3, (u, c.size)
                A[i * 128:(i + 1) * 128, j * 128:(j + 1) * 128, k * 128:(k + 1) * 128] = c.reshape(128, 128, 128); got += 1
    np.save(out, A); print('block', (z0, y0, x0), n, 'chunks', got, 'missing', miss, 'shape', za['shape'], 'mean', float(A.mean()), 'zero share', float((A == 0).mean()))
def _frame(n):
    """in-plane axes for a sheet normal n (z,y,x order): b = the scroll axis (z) projected onto the sheet, a = n x b"""
    n = n / np.linalg.norm(n); z = np.array([1.0, 0.0, 0.0]); b = z - (z @ n) * n
    if np.linalg.norm(b) < 0.2: b = np.array([0.0, 1.0, 0.0]) - n[1] * n                      # sheet nearly across the axis: any in-plane axis will do
    b /= np.linalg.norm(b); a = np.cross(n, b); return n, a / np.linalg.norm(a), b
def frames(block, out, tiles_a, tiles_b, centre_yx, oracle='none'):
    """sheet normal of the whole block and of each 128-wide column, from the structure tensor of the block alone.
    oracle = a json of ready-made tiles (centre, normal, in-plane axes in block coordinates): a DIAGNOSTIC that takes the
    frames from the held-out mesh, to measure what a perfect frame would give. It is never part of a prediction method."""
    from scipy import ndimage as ndi
    if oracle != 'none':
        T = json.load(open(oracle)); n3 = np.load(block, mmap_mode='r').shape[0]
        F = dict(n0=T[0]['n'], a0=T[0]['a'], b0=T[0]['b'], ev0=[], centre=[(n3 - 1) / 2.0] * 3, tiles=[dict(ta=0, tb=0, c=t['c'], n=t['n'], a=t['a'], b=t['b'], ev=[], angle_to_block_normal=0.0, voxels=0) for t in T], oracle=True)
        json.dump(F, open(out, 'w'), indent=1); print('ready-made frames (the block label says where they come from):', len(T), 'tiles'); return
    A = np.load(block).astype(np.float32); n3 = A.shape[0]; G = ndi.gaussian_filter(A, 2.0); g = np.stack(np.gradient(G), 0); m = (A > 0)
    m = ndi.binary_erosion(m, iterations=3) if m.any() else m
    def normal(sel):
        v = g[:, sel]; T = v @ v.T; w, E = np.linalg.eigh(T); return E[:, -1], (w / max(1e-9, w.sum())).tolist()
    n0, ev0 = normal(m); c = np.array([(n3 - 1) / 2.0] * 3)
    cy, cx = [float(v) for v in centre_yx.split(',')]; out_dir = np.array([0.0, c[1] - cy, c[2] - cx])       # away from the scroll's centre line (umbilicus stand-in)
    if n0 @ out_dir < 0: n0 = -n0
    n0, a0, b0 = _frame(n0); zz, yy, xx = np.meshgrid(*[np.arange(n3, dtype=np.float32)] * 3, indexing='ij'); q = np.stack([zz - c[0], yy - c[1], xx - c[2]], 0)
    qa = np.tensordot(a0, q, 1); qb = np.tensordot(b0, q, 1); F = dict(n0=n0.tolist(), a0=a0.tolist(), b0=b0.tolist(), ev0=ev0, centre=c.tolist(), tiles=[])
    for ta in [float(v) for v in tiles_a.split(',')]:
        for tb in [float(v) for v in tiles_b.split(',')]:
            sel = m & (np.abs(qa - ta) < 64) & (np.abs(qb - tb) < 64)
            if sel.sum() < 20000: continue
            nt, ev = normal(sel)
            if nt @ n0 < 0: nt = -nt
            nt, at, bt = _frame(nt); ct = c + ta * a0 + tb * b0
            F['tiles'].append(dict(ta=ta, tb=tb, c=ct.tolist(), n=nt.tolist(), a=at.tolist(), b=bt.tolist(), ev=ev, angle_to_block_normal=float(np.degrees(np.arccos(np.clip(nt @ n0, -1, 1)))), voxels=int(sel.sum())))
    json.dump(F, open(out, 'w'), indent=1)
    print('block normal (z,y,x)', np.round(n0, 3).tolist(), 'eigen shares', np.round(ev0, 3).tolist(), 'tiles', len(F['tiles']), 'angles to block normal', [round(t['angle_to_block_normal'], 1) for t in F['tiles']])
def build(block, frames_json, zarr_dir, meta_json, R, stride):
    """every column as a stack of planes along its own normal; every 17-layer window of every column as one 128 x 128 tile of a mosaic surface volume"""
    from scipy import ndimage as ndi
    A = np.load(block).astype(np.float32); F = json.load(open(frames_json)); R = int(R); stride = int(stride); L = 2 * R + 1; W = list(range(0, L - 17 + 1, stride))
    vv, uu = np.meshgrid(np.arange(128) - 63.5, np.arange(128) - 63.5, indexing='ij'); M = np.zeros((17, 128 * len(F['tiles']), 128 * len(W)), np.uint8); filled = []
    for ti, t in enumerate(F['tiles']):
        c, n, a, b = [np.array(t[k]) for k in ('c', 'n', 'a', 'b')]; S = np.zeros((L, 128, 128), np.float32)
        base = c[:, None, None] + b[:, None, None] * vv[None] + a[:, None, None] * uu[None]
        for l in range(L): S[l] = ndi.map_coordinates(A, base + (l - R) * n[:, None, None], order=1, mode='constant', cval=0)
        S = np.clip(S + 0.5, 0, 255).astype(np.uint8); filled.append(float((S > 0).mean()))
        for wi, s in enumerate(W): M[:, ti * 128:(ti + 1) * 128, wi * 128:(wi + 1) * 128] = S[s:s + 17]
        np.save(os.path.join(os.path.dirname(meta_json), f'stack_{ti}.npy'), S)
    c = 128; os.makedirs(zarr_dir + '/0/0', exist_ok=True); json.dump({'zarr_format': 2}, open(zarr_dir + '/.zgroup', 'w'))
    json.dump({'zarr_format': 2, 'shape': list(M.shape), 'chunks': [17, c, c], 'dtype': '|u1', 'compressor': None, 'fill_value': 0, 'order': 'C', 'filters': None, 'dimension_separator': '/'}, open(zarr_dir + '/0/.zarray', 'w'))
    k = 0
    for i in range(M.shape[1] // c):
        for j in range(M.shape[2] // c):
            blk = M[:, i * c:(i + 1) * c, j * c:(j + 1) * c]
            if blk.any(): os.makedirs(f"{zarr_dir}/0/0/{i}", exist_ok=True); np.ascontiguousarray(blk).tofile(f"{zarr_dir}/0/0/{i}/{j}"); k += 1
    json.dump(dict(R=R, stride=stride, windows=W, L=L, mosaic=list(M.shape)), open(meta_json, 'w'))
    print('mosaic', M.shape, 'tiles', len(F['tiles']), 'windows', len(W), 'patches written', k, 'filled share per column', np.round(filled, 2).tolist())
def collect(pred_tif, frames_json, meta_json, n3, out_npy):
    """each window's 2D ink map goes back into the block at the window's centre plane; columns blended with a Hann weight"""
    import tifffile
    from scipy import ndimage as ndi
    P = tifffile.imread(pred_tif); P = P[0] if P.ndim == 3 else P; F = json.load(open(frames_json)); m = json.load(open(meta_json)); n3 = int(n3)
    assert tuple(P.shape) == tuple(m['mosaic'][1:]), (P.shape, m['mosaic']); W = m['windows']; R, stride = m['R'], m['stride']
    num = np.zeros((n3, n3, n3), np.float32); den = np.zeros((n3, n3, n3), np.float32); hann = np.hanning(130)[1:-1]
    zz, yy, xx = np.meshgrid(*[np.arange(n3, dtype=np.float32)] * 3, indexing='ij')
    for ti, t in enumerate(F['tiles']):
        c, n, a, b = [np.array(t[k], np.float32) for k in ('c', 'n', 'a', 'b')]; q = np.stack([zz - c[0], yy - c[1], xx - c[2]], 0)
        r = np.tensordot(n, q, 1); v = np.tensordot(b, q, 1) + 63.5; u = np.tensordot(a, q, 1) + 63.5; del q
        I = np.stack([P[ti * 128:(ti + 1) * 128, wi * 128:(wi + 1) * 128] for wi in range(len(W))], 0).astype(np.float32)        # [window, v, u]
        w = (r + R - 8) / stride; ok = (w >= 0) & (w <= len(W) - 1) & (v >= 0) & (v <= 127) & (u >= 0) & (u <= 127)
        val = ndi.map_coordinates(I, np.stack([w[ok], v[ok], u[ok]], 0), order=1, mode='nearest')
        wt = np.interp(v[ok], np.arange(128), hann) * np.interp(u[ok], np.arange(128), hann) + 1e-3
        num[ok] += val * wt; den[ok] += wt
    Vv = np.where(den > 0, num / np.maximum(den, 1e-6), 0); np.save(out_npy, np.clip(Vv + 0.5, 0, 255).astype(np.uint8))
    print('collected', os.path.basename(out_npy), 'covered share', float((den > 0).mean()), 'share >=128', float((Vv >= 128).mean()), 'max', float(Vv.max()))
def score(cfg_json, blocks_json, std_glob, outdir):
    """project each 3D result onto the held-out mesh (max over a thin slab along the mesh normal) and compare with the ordinary mesh-based read"""
    import cv2, tifffile
    from scipy import ndimage as ndi
    C = json.load(open(cfg_json)); B = json.load(open(blocks_json)); mesh = C['mesh']; r0, c0 = mesh['r0'], mesh['c0']; sc = int(mesh['step'])
    X, Y, Z = [np.array(mesh[k], np.float32) for k in 'xyz']; ok = X > 0; H, Wd = X.shape
    ii, jj = np.meshgrid(np.arange((H - 1) * sc + 1, dtype=np.float32) / sc, np.arange((Wd - 1) * sc + 1, dtype=np.float32) / sc, indexing='ij')
    up = lambda a: ndi.map_coordinates(a, np.stack([ii, jj], 0), order=1, mode='nearest')                                        # exact: grid point (i, j) lands on pixel (sc i, sc j)
    PX, PY_, PZ = up(X), up(Y), up(Z); valid = up(ok.astype(np.float32)) > 0.999                                                 # render pixel (sc r0 + i, sc c0 + j)
    P = np.stack([PZ, PY_, PX], 0); du = np.gradient(P, axis=2); dv = np.gradient(P, axis=1); N = np.cross(du, dv, axis=0); N /= np.maximum(np.linalg.norm(N, axis=0), 1e-6)
    std = {}
    for f in sorted(glob.glob(std_glob, recursive=True)):
        side = 'reverse' if f.endswith('_reverse.tif') else 'forward'; a = tifffile.imread(f); std[side] = a[r0 * sc:r0 * sc + P.shape[1], c0 * sc:c0 * sc + P.shape[2]]
    print('mesh window', X.shape, 'pixels', P.shape[1:], 'standard maps', {k: v.shape for k, v in std.items()})
    K = int(C.get('slab', 6)); res = dict(blocks=[]); maps = {}
    for d in ('forward', 'reverse'):
        acc = np.zeros(P.shape[1:], np.float32); cov = np.zeros(P.shape[1:], bool); prof = np.zeros(2 * 16 + 1, np.float64); pn = 0
        for b in B:
            Vv = np.load(b[d]).astype(np.float32); o = np.array([b['z0'], b['y0'], b['x0']], np.float32)[:, None, None]; n3 = Vv.shape[0]
            Q = P - o; inside = valid & np.all((Q >= 8) & (Q <= n3 - 9), axis=0)
            if not inside.any(): continue
            best = np.zeros(P.shape[1:], np.float32)
            for k in range(-16, 17):
                s = ndi.map_coordinates(Vv, Q + k * N, order=1, mode='constant', cval=0)
                if abs(k) <= K: best = np.maximum(best, s)
                prof[k + 16] += float(s[inside].sum())
            pn += int(inside.sum()); acc[inside] = np.maximum(acc[inside], best[inside]); cov |= inside
        maps[d] = acc; row = dict(direction=d, pixels=int(cov.sum()), profile_along_mesh_normal=[round(x / max(1, pn), 2) for x in prof])
        for side, S in std.items():
            if cov.sum() > 1000:
                x, y = acc[cov], S[cov].astype(np.float32); i = float(((x >= 128) & (y >= 128)).sum()); u = float(((x >= 128) | (y >= 128)).sum())
                row['r_with_standard_' + side] = round(float(np.corrcoef(x, y)[0, 1]), 4) if x.std() > 0 and y.std() > 0 else None; row['iou128_with_standard_' + side] = round(i / u, 4) if u else None
                row['share128'] = round(float((x >= 128).mean()), 4); row['standard_share128_' + side] = round(float((y >= 128).mean()), 4)
        res['blocks'].append(row); print(json.dumps(row))
        if cov.any():
            ys, xs = np.nonzero(cov); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; res['window_render_yx'] = [int(r0 * sc + y0), int(r0 * sc + y1), int(c0 * sc + x0), int(c0 * sc + x1)]
            cv2.imwrite(f"{outdir}/s3d_{d}.png", np.clip(acc[y0:y1, x0:x1], 0, 255).astype(np.uint8))
            for side, S in std.items(): cv2.imwrite(f"{outdir}/standard_{side}.png", np.where(cov, S, 0)[y0:y1, x0:x1].astype(np.uint8))
            tifffile.imwrite(f"{outdir}/s3d_{d}.tif", np.clip(acc, 0, 255).astype(np.uint8), compression='zlib')
    json.dump(res, open(f"{outdir}/score.json", 'w'), indent=1)
if __name__ == '__main__':
    f = sys.argv[1]; a = sys.argv[2:]
    if f in ('fetch', 'frames', 'build', 'collect', 'score'): globals()[f](*a)
    else: sys.exit('unknown helper command ' + f)
''')

# ------------------------------------------------------------------ model
CK = TMP + '/ckpt'; os.makedirs(CK, exist_ok=True); ck = os.path.join(CK, CFG['model']['name'])
if sh(f"curl -fL -sS --retry 4 -o {ck}.part '{CFG['model']['url']}' && mv {ck}.part {ck} && sha256sum {ck}", 'ckpt', 1800) != 0: log('ABORT checkpoint'); sys.exit(0)
if CFG['model'].get('glob'):
    hits = sorted(glob.glob(CFG['model']['glob'], recursive=True))
    if hits: ck = hits[-1]; sh(f"sha256sum {ck}", 'ckpt_alt', 600)
    else: log('ABORT alt checkpoint not found'); sys.exit(0)

# ------------------------------------------------------------------ blocks
W = TMP + '/work'; os.makedirs(W, exist_ok=True); os.makedirs(OUT + '/s3d', exist_ok=True); done = []
json.dump(CFG, open(W + '/cfg.json', 'w'))
for bi, b in enumerate(CFG['blocks']):
    if left() < CFG.get('min_left_min', 12) * 60: log('time: block skipped', bi); continue
    n3 = int(CFG['block']); d = f"{W}/b{bi}"; os.makedirs(d, exist_ok=True); name = f"b{bi}"; t = time.time()
    if sh(f"{PY} {HELPER} fetch '{CFG['volume']}' {b['z0']} {b['y0']} {b['x0']} {n3} {d}/block.npy", f'fetch_{name}', 1800) != 0: continue
    orc = 'none'
    if b.get('oracle_tiles'): orc = f"{d}/oracle.json"; json.dump(b['oracle_tiles'], open(orc, 'w'))
    if sh(f"{PY} {HELPER} frames {d}/block.npy {d}/frames.json {CFG['tiles_a']} {CFG['tiles_b']} {CFG['centre_yx'][0] - b['y0']},{CFG['centre_yx'][1] - b['x0']} {orc}", f'frames_{name}', 1800) != 0: continue
    F = f"{d}/inf"; z = f"{F}/{name}/{name}.zarr"; os.makedirs(z, exist_ok=True)
    if sh(f"{PY} {HELPER} build {d}/block.npy {d}/frames.json {z} {d}/meta.json {b.get('R', CFG['R'])} {b.get('stride', CFG['stride'])}", f'build_{name}', 3600) != 0: continue
    shutil.copy(f"{d}/frames.json", f"{OUT}/s3d/{name}_frames.json"); shutil.copy(f"{d}/meta.json", f"{OUT}/s3d/{name}_meta.json")
    env = dict(ENV, CUDA_VISIBLE_DEVICES='0' if NGPU else '', TMPDIR=TMP)
    if sh(f"cd {TMP} && {PY} -m vesuvius.ink_detection.inference.infer --folder {F} --checkpoint-path {ck} --direction both --overlap 0 --blend-mode constant "
          f"--batch-size {CFG.get('batch', 8)} --num-workers 2 --no-compile --layer-start 0 --layer-end 17 --output-prefix fl", f'infer_{name}', int(max(600, left() - 300)), env=env, ntail=3) != 0: continue
    rec = dict(z0=b['z0'], y0=b['y0'], x0=b['x0'], name=name, label=b.get('label', name))
    for dn in ('forward', 'reverse'):
        p = glob.glob(f"{F}/{name}/preds/fl_{name}_*_{dn}_*.tif")
        if not p: log('NOPRED', name, dn, sorted(os.listdir(f"{F}/{name}"))[:6]); break
        shutil.copy(p[0], f"{OUT}/s3d/{name}_mosaic_{dn}.tif")
        if sh(f"{PY} {HELPER} collect {p[0]} {d}/frames.json {d}/meta.json {n3} {OUT}/s3d/{name}_{dn}.npy", f'collect_{name}_{dn}', 1800) != 0: break
        rec[dn] = f"{OUT}/s3d/{name}_{dn}.npy"
    else:
        done.append(rec); log(f"block {name} done in {time.time() - t:.0f}s, {left() / 60:.0f} min left")
json.dump(done, open(OUT + '/s3d/blocks.json', 'w'))
for rec in done:                                                      # one comparison per block entry (entries may be the same block read with different frames)
    od = f"{OUT}/s3d/{rec['name']}_score"; os.makedirs(od, exist_ok=True); json.dump([rec], open(f"{W}/{rec['name']}_one.json", 'w'))
    sh(f"{PY} {HELPER} score {W}/cfg.json {W}/{rec['name']}_one.json '{CFG['standard_glob']}' {od}", f"score_{rec['name']}", 1800, ntail=3); log('scored', rec['name'], rec['label'])
sh(f"du -sh {OUT}; ls {OUT}/s3d | head -40", 'final', ntail=40)
log('ALL DONE', f"{(time.time() - T0) / 60:.1f} min", 'blocks', len(done))
