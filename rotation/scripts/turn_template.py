# fl-rot-turn: the tilt test on public, hand-labelled surfaces of scrolls the start checkpoint never trained on.
# For each surface volume (public open-data bucket): turn the image stack in its plane by each angle (bilinear, canvas grown
# so nothing is cut; 0 degrees is the published stack untouched), read it with each model in both layer orders, turn each
# prediction back onto the published canvas, and score it against the published hand labels (resized to that canvas).
# This series turns the IMAGE, not the mesh (the mesh-turned series on PHerc0343 / PHerc0211 is the primary one).
# Outputs: out/maps (turned-back maps), out/scores/turn.csv, out/crops (the same window per surface for every model/angle).
import glob, json, os, queue, shutil, subprocess, sys, threading, time
CFG = json.loads(r'''__CFG__''')
T0 = time.time(); PROBE = bool(CFG.get('probe'))
OUT = '/kaggle/working/out'; os.makedirs(OUT + '/logs', exist_ok=True)
TMP = '/kaggle/tmp/fl' if os.path.isdir('/kaggle/tmp') else '/tmp/fl'; os.makedirs(TMP, exist_ok=True)
LOGF = open(os.path.join(OUT, 'run.log'), 'a'); LOCK = threading.Lock()
def log(*a):
    s = f"[{time.time() - T0:7.0f}s] " + ' '.join(str(x) for x in a)
    with LOCK: print(s, flush=True); LOGF.write(s + '\n'); LOGF.flush()
ENV = {k: v for k, v in os.environ.items() if not (k.startswith('UV_') or k.startswith('PIP_') or k in ('PYTHONPATH', 'FL_ANY_ANGLE'))}
ENV.update(UV_CACHE_DIR=TMP + '/uvcache', UV_LINK_MODE='copy', UV_HTTP_TIMEOUT='600', LC_ALL='C.UTF-8', TQDM_MININTERVAL='30',
           PATH=os.path.expanduser('~/.local/bin') + ':' + ENV.get('PATH', ''), OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2')
def sh(cmd, name, timeout=3600, env=None, keep=True, ntail=2):
    lf = os.path.join(OUT, 'logs', name + '.log'); t = time.time()
    with open(lf, 'w') as f:
        try: rc = subprocess.run(cmd, shell=True, executable='/bin/bash', stdout=f, stderr=subprocess.STDOUT, env=env or ENV, timeout=timeout).returncode
        except subprocess.TimeoutExpired: rc = 124
    tail = ' | '.join(open(lf, errors='replace').read().replace('\r', '\n').strip().splitlines()[-ntail:])[-900:]
    if keep or rc != 0: log(f"{name}: rc={rc} {time.time() - t:.0f}s :: {tail}")
    else: os.remove(lf)
    return rc
def left(): return CFG.get('budget_min', 180) * 60 - (time.time() - T0)
sh('nvidia-smi; nproc; free -g | head -2', 'system')
NGPU = int(subprocess.run('nvidia-smi -L 2>/dev/null | grep -c GPU', shell=True, capture_output=True, text=True).stdout.strip() or 0)
log('gpus', NGPU, 'probe' if PROBE else '')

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
sh(f"uv pip install --python {PY} tifffile numcodecs opencv-python-headless pillow requests", 'extras', 900)
if sh(f"{PY} -m vesuvius.ink_detection.inference.infer --help", 'infer_help', 300) != 0: log('ABORT infer --help'); sys.exit(0)

# ------------------------------------------------------------------ helper (runs in the venv)
HELPER = TMP + '/helper_turn.py'
open(HELPER, 'w').write(r'''
import csv, glob, json, os, sys
import numpy as np
def load_sv(d):
    """level 0 of a surface-volume zarr (v2, uint8, no compressor, '/' separator, missing chunk = zeros) -> [Z, H, W]"""
    z = json.load(open(d + '/0/.zarray')); assert z['compressor'] is None and z['dtype'] == '|u1' and z.get('dimension_separator', '.') == '/', z
    (Z, H, W), (cz, cy, cx) = z['shape'], z['chunks']; assert cz == Z, (Z, cz)
    A = np.zeros((Z, H, W), np.uint8); n = 0
    for f in glob.glob(d + '/0/0/*/*'):
        i, j = int(f.split('/')[-2]), int(os.path.basename(f)); c = np.fromfile(f, np.uint8).reshape(cz, cy, cx)
        y0, x0 = i * cy, j * cx; A[:, y0:y0 + cy, x0:x0 + cx] = c[:, :max(0, min(cy, H - y0)), :max(0, min(cx, W - x0))]; n += 1
    return A, n
def save_sv(A, d):
    Z, H, W = A.shape; c = 128; os.makedirs(d + '/0/0', exist_ok=True)
    json.dump({'zarr_format': 2}, open(d + '/.zgroup', 'w'))
    json.dump({'zarr_format': 2, 'shape': [Z, H, W], 'chunks': [Z, c, c], 'dtype': '|u1', 'compressor': None, 'fill_value': 0, 'order': 'C', 'filters': None,
               'dimension_separator': '/'}, open(d + '/0/.zarray', 'w'))
    n = 0
    for i in range(-(-H // c)):
        for j in range(-(-W // c)):
            b = A[:, i * c:(i + 1) * c, j * c:(j + 1) * c]
            if not b.any(): continue
            if b.shape != (Z, c, c):
                p = np.zeros((Z, c, c), np.uint8); p[:, :b.shape[1], :b.shape[2]] = b; b = p
            os.makedirs(f"{d}/0/0/{i}", exist_ok=True); np.ascontiguousarray(b).tofile(f"{d}/0/0/{i}/{j}"); n += 1
    return n
def turn(sv, outdir, name, angles, crop):
    import cv2, tifffile
    A, n = load_sv(sv); Z, H, W = A.shape; print('loaded', name, A.shape, 'chunks', n, 'nonzero share mid', float((A[Z // 2] > 0).mean()))
    if crop and crop != 'none':
        y0, x0, h, w = [int(v) for v in crop.split(',')]; A = np.ascontiguousarray(A[:, y0:y0 + h, x0:x0 + w]); Z, H, W = A.shape; print('cropped to', A.shape)
    tifffile.imwrite(f"{outdir}/{name}_mid.tif", A[Z // 2])
    for a in [int(v) for v in angles.split(',')]:
        if a == 0: B = A; M = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]; nh, nw = H, W
        elif a == 90:                                                        # exact quarter turn: no resampling at all (check of the turn / read / turn-back chain)
            B = np.ascontiguousarray(np.rot90(A, k=1, axes=(1, 2))); M = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]; nh, nw = W, H
        elif a == 360:                                                       # there and back: turned 45 degrees and turned back, so resampled twice but level again (what resampling alone costs)
            M1 = cv2.getRotationMatrix2D((W / 2.0, H / 2.0), 45.0, 1.0); cs, sn = abs(M1[0, 0]), abs(M1[0, 1])
            w1, h1 = int(np.ceil(H * sn + W * cs)), int(np.ceil(H * cs + W * sn)); M1[0, 2] += w1 / 2.0 - W / 2.0; M1[1, 2] += h1 / 2.0 - H / 2.0
            B = np.stack([cv2.warpAffine(cv2.warpAffine(A[k], M1, (w1, h1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), M1, (W, H),
                                         flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=0) for k in range(Z)]); M = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]; nh, nw = H, W
        else:
            M = cv2.getRotationMatrix2D((W / 2.0, H / 2.0), float(a), 1.0); cs, sn = abs(M[0, 0]), abs(M[0, 1])
            nw, nh = int(np.ceil(H * sn + W * cs)), int(np.ceil(H * cs + W * sn)); M[0, 2] += nw / 2.0 - W / 2.0; M[1, 2] += nh / 2.0 - H / 2.0
            B = np.stack([cv2.warpAffine(A[k], M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) for k in range(Z)]); M = M.tolist()
        k = save_sv(B, f"{outdir}/{name}_a{a:02d}.zarr")
        json.dump({'angle': a, 'M': M, 'canvas': [nh, nw], 'orig': [H, W], 'Z': Z}, open(f"{outdir}/{name}_a{a:02d}.json", 'w'))
        print('turned', name, a, 'canvas', (nh, nw), 'chunks written', k)
def back(tif, meta, out):
    import cv2, tifffile
    m = json.load(open(meta)); P = tifffile.imread(tif); P = P[0] if P.ndim == 3 else P; H, W = m['orig']
    if tuple(P.shape) != tuple(m['canvas']): print('SHAPE', P.shape, m['canvas']); sys.exit(3)
    if m['angle'] in (0, 360): Q = P
    elif m['angle'] == 90: Q = np.ascontiguousarray(np.rot90(P, k=-1))
    else: Q = cv2.warpAffine(P, np.array(m['M'], np.float64), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=0)
    if tuple(Q.shape) != (H, W): print('BACK SHAPE', Q.shape, (H, W)); sys.exit(3)
    tifffile.imwrite(out, Q, compression='zlib'); print('back', os.path.basename(out), Q.shape)
def labels(ld, H, W, crop, full, out):
    """published 2D label arrays (zarr v3, finer grid, same canvas) -> ink / known masks on the surface volume's canvas"""
    import cv2, zarr
    R = {}
    for k in ('inklabels', 'supervision', 'validation'):
        a = np.asarray(zarr.open(f"{ld}/{k}.zarr/0", mode='r')[:]); u = np.unique(a)[:6].tolist()
        fh, fw = [int(v) for v in full.split(',')]; r = cv2.resize((a > 0).astype(np.float32), (fw, fh), interpolation=cv2.INTER_AREA) >= 0.5
        if crop and crop != 'none':
            y0, x0, h, w = [int(v) for v in crop.split(',')]; r = r[y0:y0 + h, x0:x0 + w]
        assert r.shape == (int(H), int(W)), (r.shape, H, W); R[k] = r; print('label', k, a.shape, a.dtype, 'values', u, 'share', float(r.mean()))
    np.savez_compressed(out, ink=R['inklabels'], sup=R['supervision'], val=R['validation'])
def auc(pos, neg, rng, n=200000):
    pos = rng.choice(pos, min(n, len(pos)), replace=False); neg = rng.choice(neg, min(n, len(neg)), replace=False)
    v = np.concatenate([pos, neg]).astype(np.float64); r = np.empty(len(v)); r[v.argsort(kind='mergesort')] = np.arange(1, len(v) + 1)
    u, inv, cnt = np.unique(v, return_inverse=True, return_counts=True); s = np.zeros(len(u)); np.add.at(s, inv, r); r = (s / cnt)[inv]
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))
def score(name, scroll, mapdir, work, out_csv, cropdir):
    """every turned-back map of one surface against the hand labels. known = the supervision mask; ink = label inside it."""
    import cv2, tifffile
    L = np.load(f"{work}/{name}_labels.npz"); mid = tifffile.imread(f"{work}/{name}_mid.tif")
    ct = cv2.erode(cv2.morphologyEx((mid > 0).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((33, 33), np.uint8)) > 0   # on the rendered sheet, 33 px in from its edge; single dark voxels do not count as edge
    known = L['sup'] & ct; ink = L['ink'] & known; non = known & ~L['ink']          # the validation array's meaning is not documented; it is recorded, not used
    print(name, 'canvas', mid.shape, 'known share', float(known.mean()), 'ink share of known', float(ink.sum() / max(1, known.sum())), 'validation share', float(L['val'].mean()), 'ink outside supervision', float((L['ink'] & ~L['sup']).mean()))
    rng = np.random.default_rng(0); rows = []; M = {}
    for f in sorted(glob.glob(f"{mapdir}/{name}_a*__*__d+0*.tif")):
        b = os.path.basename(f)[:-4]; piece, model, d = b.split('__'); ang = int(piece.rsplit('_a', 1)[1]); side = 'reverse' if d.endswith('_reverse') else 'forward'
        M[(model, side, ang)] = tifffile.imread(f)
    for (model, side, ang), P in sorted(M.items()):
        if P.shape != mid.shape: print('shape mismatch', model, side, ang, P.shape); continue
        a, n = P[ink].astype(np.float32), P[non].astype(np.float32); P0 = M.get((model, side, 0)); B0 = M.get(('base', side, 0))
        tp = float((a >= 128).sum()); fp = float((n >= 128).sum()); fn = float((a < 128).sum())
        r = dict(surface=name, scroll=scroll, model=model, side=side, angle=ang, n_ink=int(ink.sum()), n_blank=int(non.sum()),
                 share_ge128_on_ink=round(float((a >= 128).mean()), 4), share_ge128_on_blank=round(float((n >= 128).mean()), 4),
                 share_ge170_on_ink=round(float((a >= 170).mean()), 4), share_ge170_on_blank=round(float((n >= 170).mean()), 4),
                 share_ge200_on_ink=round(float((a >= 200).mean()), 4), auc_ink_vs_blank=round(auc(a, n, rng), 4), dice_at_128=round(2 * tp / max(1.0, 2 * tp + fp + fn), 4))
        for key, Q in (('own_level', P0), ('base_level', B0)):
            if Q is None or Q.shape != P.shape: r['r_with_' + key] = ''; r['iou128_with_' + key] = ''; continue
            x, y = P[ct].astype(np.float32), Q[ct].astype(np.float32); i = float(((x >= 128) & (y >= 128)).sum()); u = float(((x >= 128) | (y >= 128)).sum())
            r['r_with_' + key] = round(float(np.corrcoef(x, y)[0, 1]), 4) if x.std() > 0 and y.std() > 0 else ''; r['iou128_with_' + key] = round(i / u, 4) if u else ''
        rows.append(r); print(' ', model, side, ang, 'on ink', r['share_ge128_on_ink'], 'on blank', r['share_ge128_on_blank'], 'auc', r['auc_ink_vs_blank'], 'dice', r['dice_at_128'], 'r own level', r['r_with_own_level'])
    if rows:
        new = not os.path.exists(out_csv)
        with open(out_csv, 'a', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            if new: w.writeheader()
            w.writerows(rows)
    # the same window for every model and angle: the 1024 x 1536 window holding the most labelled ink; the side the start checkpoint reads best when level
    os.makedirs(cropdir, exist_ok=True); h, w = min(1024, mid.shape[0]), min(1536, mid.shape[1]); best = (-1, 0, 0); I = cv2.integral(ink.astype(np.uint8))
    for y in range(0, mid.shape[0] - h + 1, 128):
        for x in range(0, mid.shape[1] - w + 1, 128):
            s = int(I[y + h, x + w] - I[y, x + w] - I[y + h, x] + I[y, x])
            if s > best[0]: best = (s, y, x)
    _, y, x = best; sides = {s: next((q['auc_ink_vs_blank'] for q in rows if q['model'] == 'base' and q['side'] == s and q['angle'] == 0), 0) for s in ('forward', 'reverse')}
    ws = max(sides, key=sides.get); json.dump({'window_yxhw': [y, x, h, w], 'written_side': ws, 'base_level_auc': sides}, open(f"{cropdir}/{name}__window.json", 'w'))
    cv2.imwrite(f"{cropdir}/{name}__ct.png", mid[y:y + h, x:x + w]); lab = np.zeros((h, w, 3), np.uint8); lab[..., :] = 40
    lab[known[y:y + h, x:x + w]] = (90, 90, 90); lab[ink[y:y + h, x:x + w]] = (255, 255, 255); cv2.imwrite(f"{cropdir}/{name}__label.png", lab)
    for (model, side, ang), P in M.items():
        if P.shape == mid.shape: cv2.imwrite(f"{cropdir}/{name}__{model}__a{ang:02d}__{side}.png", P[y:y + h, x:x + w])
    print('crops', name, 'window', (y, x, h, w), 'written side', ws, sides)
if __name__ == '__main__':
    globals()[sys.argv[1]](*sys.argv[2:])
''')

# ------------------------------------------------------------------ checkpoints: the public start checkpoint and the two fine-tuned arms (another private kernel's output)
CK = TMP + '/ckpt'; os.makedirs(CK, exist_ok=True); MODELS = {}
for m in CFG['models']:
    if m.get('url'):
        p = os.path.join(CK, m['name'])
        if sh(f"curl -fL -sS --retry 4 -o {p}.part '{m['url']}' && mv {p}.part {p} && sha256sum {p}", 'ckpt_' + m['key'], 1800) == 0: MODELS[m['key']] = p
    else:
        c = sorted(glob.glob(m['glob'], recursive=True))
        if c: MODELS[m['key']] = c[-1]; sh(f"sha256sum {c[-1]}", 'ckpt_' + m['key'], 600)
        else: log('checkpoint not found for', m['key'], m['glob'])
log('models', {k: os.path.basename(v) for k, v in MODELS.items()})
if 'base' not in MODELS or len(MODELS) < 2: log('ABORT checkpoints', os.listdir('/kaggle/input') if os.path.isdir('/kaggle/input') else '-'); sys.exit(0)

# ------------------------------------------------------------------ data: public surface volumes and labels; turn the stacks
SV = TMP + '/sv'; W = TMP + '/work'; LB = TMP + '/labels'; ANG = ','.join(str(a) for a in CFG['angles'])
for d in (SV, W, LB, OUT + '/maps', OUT + '/scores', OUT + '/crops'): os.makedirs(d, exist_ok=True)
S = CFG['surfaces']; good = []
def prep(s):
    n = s['name']; d = f"{SV}/{n}.zarr"; os.makedirs(d + '/0', exist_ok=True)
    rc = sh(f"uvx --from awscli aws s3 sync --no-sign-request --only-show-errors '{s['sv'].rstrip('/')}/0/' {d}/0/ && find {d}/0 -type f | wc -l", 'sv_' + n, 2400)
    k = sum(len(f) for _, _, f in os.walk(d + '/0'))
    if rc != 0 or k != int(s['objects']): log('SV incomplete', n, rc, k, s['objects']); return
    for a in ('inklabels', 'supervision', 'validation'):
        dst = f"{LB}/{n}/{a}.zarr/0"; os.makedirs(dst, exist_ok=True)
        if sh(f"uvx --from awscli aws s3 sync --no-sign-request --only-show-errors '{s['labels'].rstrip('/')}/{a}.zarr/0/' {dst}/ && find {dst} -type f | wc -l", f"lab_{n}_{a}", 900, keep=False) != 0 \
           or not os.path.exists(dst + '/zarr.json'): log('label fetch failed', n, a); return
    crop = s.get('crop') or 'none'
    if sh(f"{PY} {HELPER} turn {d} {W} {n} {ANG} {crop}", 'turn_' + n, 3600, ntail=3) != 0: return
    m = json.load(open(f"{W}/{n}_a00.json")); H, Wd = m['orig']
    if sh(f"{PY} {HELPER} labels {LB}/{n} {H} {Wd} {crop} {s['shape'][1]},{s['shape'][2]} {W}/{n}_labels.npz", 'labels_' + n, 1200, ntail=3) != 0: return
    s['Z'] = m['Z']; good.append(s)
th = [threading.Thread(target=prep, args=(s,)) for s in S]
for i in range(0, len(th), 2):
    for t in th[i:i + 2]: t.start()
    for t in th[i:i + 2]: t.join()
log('surfaces ready', [s['name'] for s in good], 'of', len(S)); sh(f"du -sh {SV} {W}; df -h {TMP} | tail -1", 'disk')
if not good: log('ABORT no surface'); sys.exit(0)

# ------------------------------------------------------------------ read: one (model, surface) job at a time per GPU, all angles of that surface in one call
INF = CFG['infer']; jobs = queue.Queue(); ndone = [0]
for s in sorted(good, key=lambda s: -s['shape'][1] * s['shape'][2]):
    for k in MODELS: jobs.put((k, s))
def worker(gpu):
    env = dict(ENV, CUDA_VISIBLE_DEVICES=str(gpu) if NGPU else '', TMPDIR=TMP)
    while True:
        try: k, s = jobs.get_nowait()
        except queue.Empty: return
        n = s['name']
        if left() < INF.get('min_left_min', 10) * 60: log('time: skipped', k, n); continue
        F = f"{TMP}/inf_{k}_{n}"; shutil.rmtree(F, ignore_errors=True); t = time.time(); s0 = int(s['Z']) // 2 - 8
        for a in CFG['angles']:
            p = f"{n}_a{a:02d}"; d = f"{F}/{p}/{p}.zarr"; os.makedirs(d, exist_ok=True); json.dump({'zarr_format': 2}, open(d + '/.zgroup', 'w')); os.symlink(f"{W}/{p}.zarr/0", d + '/0')
        mpx = s['shape'][1] * s['shape'][2] / 1e6 * len(CFG['angles'])
        sh(f"cd {TMP} && {PY} -m vesuvius.ink_detection.inference.infer --folder {F} --checkpoint-path {MODELS[k]} --direction both --overlap {INF.get('overlap', 0.5)} "
           f"--blend-mode hann --batch-size {INF.get('batch', 16)} --num-workers 2 --no-compile --layer-start {s0} --layer-end {s0 + 17} --output-prefix fl",
           f"infer_{k}_{n}", int(mpx * (600 if not NGPU else 60) + 1800), env=env)
        got = 0
        for a in CFG['angles']:
            p = f"{n}_a{a:02d}"; fw = glob.glob(f"{F}/{p}/preds/fl_{p}_*_forward_*.tif"); rv = glob.glob(f"{F}/{p}/preds/fl_{p}_*_reverse_*.tif")
            if not fw or not rv: log('NOPRED', k, p, sorted(os.listdir(f"{F}/{p}"))[:6]); continue
            for src, suf in ((fw[0], ''), (rv[0], '_reverse')):
                if subprocess.run([PY, HELPER, 'back', src, f"{W}/{p}.json", f"{OUT}/maps/{p}__{k}__d+0{suf}.tif"], env=ENV, capture_output=True).returncode == 0: got += 1
                else: log('BACK failed', k, p, suf)
        with LOCK: ndone[0] += 1
        log(f"read {k} {n}: {got}/{2 * len(CFG['angles'])} maps in {time.time() - t:.0f}s, {left() / 60:.0f} min left"); shutil.rmtree(F, ignore_errors=True)
ws = [threading.Thread(target=worker, args=(g,)) for g in range(max(1, NGPU))]
[t.start() for t in ws]; [t.join() for t in ws]

# ------------------------------------------------------------------ score and cut the comparison windows
for s in good:
    sh(f"{PY} {HELPER} score {s['name']} {s['scroll']} {OUT}/maps {W} {OUT}/scores/turn.csv {OUT}/crops", 'score_' + s['name'], 3600, ntail=3)
    shutil.copy(f"{OUT}/logs/score_{s['name']}.log", f"{OUT}/scores/score_{s['name']}.log")
sh(f"du -sh {OUT}; ls {OUT}/maps | wc -l; ls {OUT}/crops | wc -l; wc -l {OUT}/scores/turn.csv", 'final', ntail=4)
log('ALL DONE', f"{(time.time() - T0) / 60:.1f} min", 'jobs', ndone[0])
