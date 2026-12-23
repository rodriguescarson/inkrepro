# fl-rot: does any-angle rotation in training remove the tilt failure of the 9 um ink models?
# Private kernel; nothing is published. Config is the JSON literal below (filled in by run/rot/push.py). Output: /kaggle/working/out.
#   Arms start from the same public checkpoint, train on the same public labels for the same number of steps with the same seed.
#     ctl = the trainer's stock augmentation (quarter turns, transposes, intensity).
#     rot = stock + an in-plane turn by a uniform angle in [-45, 45] degrees ahead of the quarter turns (so every angle is covered).
#   The only difference between the arms is the environment variable FL_ANY_ANGLE read by a small patch to the trainer's augmentation file.
#   Every listed checkpoint, and the untouched base, then reads the listed renders in both directions (both faces of the sheet).
import glob, json, os, shutil, subprocess, sys, threading, time
# ------------------------------------------------------------------ the patch: one optional transform, switched by FL_ANY_ANGLE
PATCH_HELPER = '''

def _fl_any_angle(patch_size):
    """FL_ANY_ANGLE=p: with probability p turn a 3D patch in its own plane by a uniform angle in [-45, 45] degrees.
    The quarter turns that follow make that every angle. Labels and masks turn with the image (nearest neighbour);
    what falls outside the source patch is zero in the image and in the supervision mask."""
    p = float(_fl_os.environ.get("FL_ANY_ANGLE", "0") or 0)
    if p <= 0 or len(patch_size) != 3:
        return []
    return [SpatialTransform(patch_size=tuple(int(v) for v in patch_size), patch_center_dist_from_border=0, random_crop=False,
                             p_elastic_deform=0, p_rotation=p, rotation=(-np.pi / 4, np.pi / 4), p_scaling=0,
                             bg_style_seg_sampling=False, mode_seg="nearest", allowed_rotation_axes=(0,))]

'''
def patch_aug(path):
    s = open(path).read()
    if '_fl_any_angle' in s: return 'already patched'
    a1 = 'from vesuvius.models.augmentation.transforms.spatial.rot90 import Rot90Transform\n'
    a2 = '\ndef _mirror_axes(dimension: int)'
    a3 = '    transforms = [MirrorTransform(allowed_axes=_mirror_axes(dimension))]\n'
    a4 = '    transforms = []\n    transpose_axes: set[int] = set()\n'
    for a in (a1, a2, a3, a4):
        if s.count(a) != 1: return 'anchor not found exactly once: ' + repr(a[:60])
    s = s.replace(a1, a1 + 'from vesuvius.models.augmentation.transforms.spatial.spatial import SpatialTransform\nimport os as _fl_os\n')
    s = s.replace(a2, PATCH_HELPER.rstrip('\n') + '\n\n' + a2)
    s = s.replace(a3, '    transforms = _fl_any_angle(patch_size) + [MirrorTransform(allowed_axes=_mirror_axes(dimension))]\n')
    s = s.replace(a4, '    transforms = _fl_any_angle(patch_size)\n    transpose_axes: set[int] = set()\n')
    open(path, 'w').write(s); return 'ok'
if os.environ.get('FL_PATCH_ONLY'):          # local dry run, no other side effect: FL_PATCH_ONLY=<file> python train_template.py
    print(patch_aug(os.environ['FL_PATCH_ONLY'])); sys.exit(0)
CFG = json.loads(r'''__CFG__''') if not os.environ.get('FL_PATCH_ONLY') else {}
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
    tail = ' | '.join(open(lf, errors='replace').read().replace('\r', '\n').strip().splitlines()[-ntail:])[-700:]
    if keep or rc != 0: log(f"{name}: rc={rc} {time.time() - t:.0f}s :: {tail}")
    else: os.remove(lf)
    return rc
def left(): return CFG.get('budget_min', 180) * 60 - (time.time() - T0)

sh('nvidia-smi; df -h / /kaggle/working /tmp 2>/dev/null; nproc; free -g | head -2; python3 --version', 'system')
NGPU = int(subprocess.run('nvidia-smi -L 2>/dev/null | grep -c GPU', shell=True, capture_output=True, text=True).stdout.strip() or 0)
log('gpus', NGPU, 'probe' if PROBE else '')

# ------------------------------------------------------------------ environment: villa's vesuvius at a pinned commit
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
if sh(f"{PY} -m vesuvius.ink_detection.training.train -h", 'train_help', 300) != 0: log('ABORT train -h'); sys.exit(0)
if sh(f"{PY} -m vesuvius.ink_detection.inference.infer --help", 'infer_help', 300) != 0: log('ABORT infer --help'); sys.exit(0)

# ------------------------------------------------------------------ apply the patch
AUG = V + '/vesuvius/src/vesuvius/ink_detection/data/augmentations.py'
pr = patch_aug(AUG); log('augmentation patch:', pr)
if pr not in ('ok', 'already patched'): log('ABORT patch'); sys.exit(0)
sh(f"cd {V} && git diff --stat -- vesuvius/src && git diff -- vesuvius/src > {OUT}/augmentation.patch && wc -l {OUT}/augmentation.patch", 'patch_diff', 120)

# ------------------------------------------------------------------ helper (runs in the venv)
HELPER = TMP + '/helper_rot.py'
open(HELPER, 'w').write(r'''
import json, os, sys
import numpy as np
def base(ckpt, out_json, start_pth):
    """the model's own training config, and a start checkpoint holding the weights inference uses"""
    import torch
    c = torch.load(ckpt, map_location='cpu', weights_only=False)
    print('checkpoint keys', [(k, type(v).__name__) for k, v in c.items()])
    w = None
    for k in ('ema_model', 'state_dict', 'model_state_dict', 'model'):
        if isinstance(c.get(k), dict) and c[k]: w = c[k]; print('weights from', k, 'tensors', len(w), 'params', sum(int(v.numel()) for v in w.values())); break
    cfg = c['config']; json.dump(cfg, open(out_json, 'w'), indent=1, default=str)
    torch.save({'model': w, 'config': cfg, 'step': int(c.get('step', 0) or 0)}, start_pth)
    print('step', c.get('step'), 'mode', cfg.get('mode'), 'model_type', cfg.get('model_type'), 'patch_size', cfg.get('patch_size'), 'jitter', cfg.get('flat_z_window_jitter'),
          'norm', cfg.get('image_normalization'), 'opt', cfg.get('optimizer'), cfg.get('learning_rate'), 'batch', cfg.get('batch_size'), 'loss', cfg.get('loss'),
          'precision', cfg.get('mixed_precision'), 'aug', cfg.get('augmentation_preset'), cfg.get('augmentation_rotation_axes'), 'ema', cfg.get('ema'))
def regtest(out_json):
    """Is the label still on the image after the transform, and does the transform turn the patch only when asked to?
    A bright bar (with one square beside it, so mirror errors show) is both the image and the label."""
    import torch
    from vesuvius.ink_detection.data import augmentations as M
    assert hasattr(M, '_fl_any_angle'), 'the patched file is not the one imported: ' + str(M.__file__)
    ps = (17, 128, 128); T = M.create_spatial_only_transforms(ps, (0,)); n = 60
    ious, cover, off = [], [], []
    for i in range(n):
        lab = np.zeros(ps, np.float32); lab[:, 58:70, 24:104] = 1; lab[:, 30:42, 84:96] = 1
        d = T(image=torch.from_numpy(lab[None].copy()), inklabels=torch.from_numpy(lab[None].copy()), supervision_mask=torch.ones((1,) + ps))
        a = (d['image'][0, 8] > 0.5).numpy(); b = (d['inklabels'][0, 8] > 0.5).numpy(); m = (d['supervision_mask'][0, 8] > 0.5).numpy()
        ious.append(float((a & b).sum()) / max(1.0, float((a | b).sum()))); cover.append(float(m.mean()))
        ys, xs = np.nonzero(b)
        if len(ys) > 50:
            w, v = np.linalg.eigh(np.cov(np.stack([ys, xs]).astype(float))); ang = abs(np.degrees(np.arctan2(v[0, 1], v[1, 1]))) % 90; off.append(min(ang, 90 - ang))
    lab0 = np.zeros(ps, np.float32); lab0[:, 58:70, 24:104] = 1; lab0[:, 30:42, 84:96] = 1; ys, xs = np.nonzero(lab0[8] > 0.5)
    w, v = np.linalg.eigh(np.cov(np.stack([ys, xs]).astype(float))); a0 = abs(np.degrees(np.arctan2(v[0, 1], v[1, 1]))) % 90; a0 = min(a0, 90 - a0)
    res = dict(p=os.environ.get('FL_ANY_ANGLE', ''), n=n, iou_min=round(min(ious), 3), iou_mean=round(float(np.mean(ious)), 3), cover_min=round(min(cover), 3),
               cover_mean=round(float(np.mean(cover)), 3), share_turned=round(float(np.mean([abs(o - a0) > 2 for o in off])), 3), axis_offset_untouched=round(a0, 2),
               transforms=[type(t).__name__ for t in T.transforms], file=M.__file__)
    json.dump(res, open(out_json, 'w')); print(json.dumps(res))
def view(src, dst):
    os.makedirs(dst, exist_ok=True); json.dump({'zarr_format': 2}, open(dst + '/.zgroup', 'w'))
    if not os.path.exists(dst + '/0'): os.symlink(os.path.abspath(src + '/0'), dst + '/0')
def preview(tif, png, ds):
    import tifffile, cv2
    a = tifffile.imread(tif); a = a[0] if a.ndim == 3 else a
    cv2.imwrite(png, cv2.resize(a, (max(1, a.shape[1] // ds), max(1, a.shape[0] // ds)), interpolation=cv2.INTER_AREA))
    print('preview', os.path.basename(png), a.shape, 'p50', float(np.percentile(a[a > 0], 50)) if (a > 0).any() else 0, 'share>=200', float((a >= 200).mean()))
def slim(ckpt, out):
    import torch
    c = torch.load(ckpt, map_location='cpu', weights_only=False); torch.save({'model': c['model'], 'config': c['config'], 'step': c['step']}, out)
    print('slim', out, os.path.getsize(out) / 1e6, 'MB')
def adopt(src, base_cfg_json, out, dump):
    """somebody else's published checkpoint, made readable by this commit's inference without touching a weight:
    the config is checked by the pinned code; a training-loss entry it does not know (unused when reading) is replaced
    by the start checkpoint's. Any other mismatch stops here. The weights' checksum is printed before and after."""
    import hashlib, torch
    from vesuvius.ink_detection.config import InkConfig
    def wsum(sd):
        h = hashlib.sha256()
        for k in sorted(sd): h.update(k.encode()); h.update(sd[k].detach().cpu().contiguous().numpy().tobytes())
        return h.hexdigest()
    c = torch.load(src, map_location='cpu', weights_only=True); cfg = dict(c['config']); json.dump(cfg, open(dump, 'w'), indent=1, default=str)
    before = wsum(c['model']); changed = []
    print('published config: mode', cfg.get('mode'), 'model_type', cfg.get('model_type'), 'patch_size', cfg.get('patch_size'), 'crop', cfg.get('crop_size'), 'norm', cfg.get('image_normalization'),
          'jitter', cfg.get('flat_z_window_jitter'), 'loss', json.dumps(cfg.get('loss'), default=str)[:500])
    for attempt in range(3):
        try: InkConfig.from_mapping(cfg); break
        except Exception as e:
            msg = repr(e)
            if 'loss' in msg.lower() and 'loss' not in changed:
                cfg['loss'] = json.load(open(base_cfg_json))['loss']; changed.append('loss'); print('config check:', msg[:300], '-> loss entry replaced by the start checkpoint\'s'); continue
            print('NOT ADOPTABLE', msg[:600]); sys.exit(4)
    else:
        print('NOT ADOPTABLE after replacements', changed); sys.exit(4)
    torch.save({'model': c['model'], 'config': cfg, 'step': int(c.get('step', 0) or 0)}, out)
    after = wsum(torch.load(out, map_location='cpu', weights_only=True)['model'])
    print('adopted', os.path.basename(out), 'entries replaced', changed, 'tensors', len(c['model']), 'params', sum(int(v.numel()) for v in c['model'].values()), 'weights sha256', before, 'same after' if before == after else 'CHANGED')
    if before != after: sys.exit(5)
def check(cfg_json, png):
    """what the loader really yields with augmentation on: patch count, ink share, supervised share, and a contact sheet"""
    import torch, cv2
    from vesuvius.ink_detection.training.train import stage_training_request, training_dataset_config
    from vesuvius.ink_detection.data.dataset import InkDataset
    req = stage_training_request(cfg_json); dc = training_dataset_config(req.config)
    ds = InkDataset(dc, do_augmentations=False); print('patches train', len(ds.training_patches), 'val', len(ds.validation_patches), 'segments', len(ds.segments))
    tds = InkDataset(dc, do_augmentations=True, patches=ds.training_patches, segments=ds.segments)
    rng = np.random.default_rng(0); pos = sup = tot = 0; n = 0; tiles = []
    for i in rng.choice(len(tds), size=min(48, len(tds)), replace=False):
        s = tds[int(i)]
        t = (torch.amax(s['inklabels'], dim=1) > 0); m = (torch.amax(s['supervision_mask'], dim=1) > 0)
        pos += int((t & m).sum()); sup += int(m.sum()); tot += int(m.numel()); n += 1
        if n == 1: print('sample', {k: (tuple(v.shape), str(v.dtype)) for k, v in s.items() if hasattr(v, 'shape')}, 'image min/mean/max', float(s['image'].min()), float(s['image'].mean()), float(s['image'].max()))
        if len(tiles) < 12 and int((t & m).sum()) > 200:
            im = s['image'][0, s['image'].shape[1] // 2].float().numpy(); lo, hi = np.percentile(im, 1), np.percentile(im, 99)
            g = np.clip((im - lo) / max(1e-6, hi - lo) * 255, 0, 255).astype(np.uint8); rgb = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
            lab = cv2.cvtColor((t[0].numpy() * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR); lab[~m[0].numpy()] = (60, 0, 0)
            tiles.append(np.concatenate([rgb, lab], axis=0))
    print('checked', n, 'patches: supervised share of pixels', round(sup / max(1, tot), 4), 'ink share of supervised', round(pos / max(1, sup), 4), 'tiles', len(tiles))
    if tiles: cv2.imwrite(png, np.concatenate(tiles, axis=1))
if __name__ == '__main__':
    f = sys.argv[1]; a = sys.argv[2:]
    if f == 'base': base(*a)
    elif f == 'regtest': regtest(*a)
    elif f == 'view': view(*a)
    elif f == 'preview': preview(a[0], a[1], int(a[2]))
    elif f == 'slim': slim(*a)
    elif f == 'check': check(*a)
    elif f == 'adopt': adopt(*a)
    else: sys.exit('unknown helper command ' + f)
''')

# ------------------------------------------------------------------ the transform: registered, and off unless asked for
reg = {}
for key, p in (('off', ''), ('on', '1.0')):
    e = dict(ENV); e.update(FL_ANY_ANGLE=p) if p else None
    sh(f"cd {TMP} && {PY} {HELPER} regtest {OUT}/regtest_{key}.json", f"regtest_{key}", 600, env=e, ntail=1)
    try: reg[key] = json.load(open(f"{OUT}/regtest_{key}.json"))
    except Exception: reg[key] = None
ok = bool(reg['off'] and reg['on'] and reg['off']['share_turned'] == 0 and reg['off']['cover_min'] == 1.0 and reg['off']['iou_min'] >= 0.99
          and reg['on']['share_turned'] >= 0.8 and reg['on']['iou_min'] >= 0.8 and 0.7 <= reg['on']['cover_min'] and reg['on']['cover_mean'] < 0.999)
log('registration test', 'PASS' if ok else 'FAIL', reg)
if not ok: log('ABORT registration test'); sys.exit(0)

# ------------------------------------------------------------------ the checkpoint and its own config
CK = TMP + '/ckpt'; os.makedirs(CK, exist_ok=True); M = CFG['model']; ck = os.path.join(CK, M['name'])
sh(f"curl -fL -sS --retry 4 -o {ck}.part '{M['url']}' && mv {ck}.part {ck} && ls -la {ck} && sha256sum {ck}", 'ckpt', 1800)
START = CK + '/start.pth'
if sh(f"{PY} {HELPER} base {ck} {OUT}/base_config.json {START}", 'base', 900, ntail=3) != 0: log('ABORT base config'); sys.exit(0)
B = json.load(open(OUT + '/base_config.json'))
if str(B.get('mode', 'flat')) != 'flat': log('ABORT: not a flat model', B.get('mode')); sys.exit(0)

# ------------------------------------------------------------------ data: public labels (mirrored tar), public surface volumes, renders to read
IN = TMP + '/in'; SV = TMP + '/sv'; SEG = TMP + '/seg'
for d in (IN, SV, SEG): os.makedirs(d, exist_ok=True)
if sh(f"curl -fL -sS --retry 4 '{CFG['labels_url']}' | tar -x -C {SEG} && find {SEG} -type f | wc -l", 'labels', 1800) != 0: log('ABORT labels'); sys.exit(0)
SEGROOT = os.path.join(SEG, CFG['labels_dir']); S = CFG['segments'] if any(not a.get('base_only') for a in CFG['arms']) else []; bad = []   # a read-only run needs no training volumes
def fetch_sv(s):
    d = f"{SV}/{s['name']}.zarr"; os.makedirs(d + '/0', exist_ok=True); json.dump({'zarr_format': 2}, open(d + '/.zgroup', 'w'))
    rc = sh(f"uvx --from awscli aws s3 sync --no-sign-request --only-show-errors '{s['sv'].rstrip('/')}/0/' {d}/0/ && find {d}/0 -type f | wc -l", 'sv_' + s['name'], 2400)
    n = sum(len(f) for _, _, f in os.walk(d + '/0'))
    if rc != 0 or n != int(s['objects']): bad.append((s['name'], rc, n, s['objects']))
    for suffix in ('inklabels', 'supervision_mask'):
        if not os.path.exists(f"{SEGROOT}/{s['name']}/{s['name']}_{suffix}.zarr/0/.zarray"): bad.append((s['name'], 'no ' + suffix))
th = []; sem = threading.Semaphore(3)
def guarded(fn, x):
    with sem: fn(x)
P = CFG['pieces']
def fetch_piece(p):
    d = f"{IN}/{p['name']}"; os.makedirs(d, exist_ok=True)
    rc = sh(f"curl -fL -sS --retry 4 '{p['url']}' | tar -x -C {d}", 'dl_' + p['name'], 2400, keep=False)
    src = glob.glob(d + '/*.zarr')
    if rc != 0 or not src: log('DLFAIL', p['name']); return
    p['src'] = src[0]
    try: p['shape'] = json.load(open(src[0] + '/0/.zarray'))['shape']
    except Exception: p['shape'] = None
for s in S: t = threading.Thread(target=guarded, args=(fetch_sv, s)); t.start(); th.append(t)
for p in P: t = threading.Thread(target=guarded, args=(fetch_piece, p)); t.start(); th.append(t)
[t.join() for t in th]
log('surface volumes', len(S), 'problems', bad, '; renders fetched', sum(1 for p in P if p.get('src')), 'of', len(P), [(p['name'], p.get('shape')) for p in P])
sh(f"du -sh {IN} {SV} {SEG}; df -h {TMP} | tail -1", 'disk')
if bad: log('ABORT training data incomplete'); sys.exit(0)

# ------------------------------------------------------------------ arms: train on one GPU each, then read
TR = CFG['train']; INF = CFG['infer']; done = {}; segs = [s['name'] for s in S]
def read(tag, ckpt, gpu, env):
    """one checkpoint over every fetched render, both directions; maps named <piece>__<tag>__d+0[_reverse].tif"""
    names = [p for p in P if p.get('src')]; F = f"{TMP}/inf_{tag}"; shutil.rmtree(F, ignore_errors=True); os.makedirs(F)
    k = 0; t = time.time(); os.makedirs(OUT + '/maps', exist_ok=True)
    for p in names:
        if left() < INF.get('min_left_min', 8) * 60: log('time: read skipped', tag, p['name']); continue
        Z = int(p['shape'][0]) if p.get('shape') else 41; s0 = Z // 2 - 8; t1 = time.time(); Fp = f"{F}/{p['name']}_in"; d = f"{Fp}/{p['name']}"
        subprocess.run([PY, HELPER, 'view', p['src'], f"{d}/{p['name']}.zarr"], env=ENV)
        sh(f"cd {TMP} && {PY} -m vesuvius.ink_detection.inference.infer --folder {Fp} --checkpoint-path {ckpt} --direction both --overlap {INF.get('overlap', 0.5)} "
           f"--blend-mode hann --batch-size {INF.get('batch', 4)} --num-workers 2 --no-compile --layer-start {s0} --layer-end {s0 + 17} --output-prefix fl",
           f"infer_{tag}_{p['name']}", int(p.get('mpx', 30) * 90 + 1800), env=env)
        fw = glob.glob(f"{d}/preds/fl_{p['name']}_*_forward_*.tif"); rv = glob.glob(f"{d}/preds/fl_{p['name']}_*_reverse_*.tif")
        if not fw or not rv: log('NOPRED', p['name'], tag, sorted(os.listdir(d))[:6]); continue
        of = f"{OUT}/maps/{p['name']}__{tag}__d+0.tif"; shutil.move(fw[0], of); shutil.move(rv[0], of[:-4] + '_reverse.tif'); k += 1
        sh(f"{PY} {HELPER} preview {of[:-4]}_reverse.tif {of[:-4]}_reverse_ds4.png 4", 'prev_' + os.path.basename(of)[:-4], 300, keep=False)
        log(f"read {tag} {p['name']}: {time.time() - t1:.0f}s, {left() / 60:.0f} min left")
    log(f"read {tag}: {k}/{len(names)} renders in {time.time() - t:.0f}s"); shutil.rmtree(F, ignore_errors=True)
def run_arm(a, gpu):
    key = a['key']; R = f"{TMP}/run_{key}"; os.makedirs(R, exist_ok=True)
    env = dict(ENV, CUDA_VISIBLE_DEVICES=str(gpu) if NGPU else '', TMPDIR=TMP)
    if float(a.get('any_angle', 0)) > 0: env['FL_ANY_ANGLE'] = str(a['any_angle'])
    if a.get('base_only'):
        ckb = ck
        if a.get('url'):                                                   # another public checkpoint, read as published (noise floor between seeds)
            ckb = os.path.join(CK, a['name'])
            if sh(f"curl -fL -sS --retry 4 -o {ckb}.part '{a['url']}' && mv {ckb}.part {ckb} && sha256sum {ckb}", 'ckpt_' + key, 1800) != 0: log('arm', key, 'checkpoint download failed'); return
            if a.get('sha256'):                                            # somebody else's file: it must be the published one, and it is never unpickled freely
                import hashlib; h = hashlib.sha256()
                with open(ckb, 'rb') as f:
                    for blk in iter(lambda: f.read(1 << 24), b''): h.update(blk)
                if h.hexdigest() != a['sha256']: log('arm', key, 'checksum differs from the published one', h.hexdigest()); return
                try:
                    import torch; c = torch.load(ckb, map_location='cpu', weights_only=True)
                except Exception as e:
                    log('arm', key, 'not loadable as plain weights, skipped:', repr(e)[:300]); return
                log('arm', key, 'plain-weights load ok; keys', sorted(c.keys())[:12] if isinstance(c, dict) else type(c).__name__, 'step', c.get('step') if isinstance(c, dict) else None)
                clean = ckb[:-4] + '_clean.pth'; torch.save(c, clean); del c
                if sh(f"{PY} {HELPER} adopt {clean} {OUT}/base_config.json {clean[:-4]}_read.pth {OUT}/{key}_published_config.json", 'adopt_' + key, 900, env=env, ntail=4) != 0 or not os.path.exists(clean[:-4] + '_read.pth'): log('arm', key, 'config not readable by this commit, skipped'); return
                ckb = clean[:-4] + '_read.pth'
        if a.get('glob'):                                                  # a checkpoint saved by an earlier run of this kernel family, attached as a kernel input
            hits = sorted(glob.glob(a['glob'], recursive=True))
            if not hits: log('arm', key, 'no checkpoint matches', a['glob']); return
            ckb = hits[-1]; sh(f"sha256sum {ckb}", 'ckpt_' + key, 600)
        read(key, ckb, gpu, env); done[key] = ['base']; return
    cfg = dict(B)
    for k in ('wandb_project', 'wandb_entity', 'wandb_resume', 'wandb_run_id', 'fixed_scroll_prior', 'unlabeled_datasets', 'patch_cache_filename', 'volume_cache_dir',
              'volume_cache_max_gb', 'volume_auth_json', 'label_version', 'benchmark', 'max_steps', 'sampling_audit_every', 'pin_memory'): cfg.pop(k, None)
    sn = str((B.get('scheduler') or {}).get('name', 'diffusers_cosine_warmup')) if isinstance(B.get('scheduler'), dict) else 'diffusers_cosine_warmup'
    cfg['scheduler'] = dict(name=sn if sn in ('diffusers_cosine_warmup', 'cosine_annealing') else 'diffusers_cosine_warmup')
    cfg.update(description=f"fl-rot arm {key}: any-angle probability {a.get('any_angle', 0)}",
               datasets=[dict(segments_path=SEGROOT, segments=segs, surface_volume_paths={s: f"{SV}/{s}.zarr" for s in segs}, volume_scale=0, sampling_scroll='0139')],
               out_dir=R, checkpoint=START, weights_only=True, sampling_strategy='uniform', patch_discovery_mode='labeled', patch_min_labeled_coverage=0.0,
               batch_size=int(TR['batch_size']), num_iterations=int(TR['num_iterations']), learning_rate=float(B.get('learning_rate', 0.01)) * float(TR['lr_mult']),
               warmup_steps=int(TR['warmup_steps']), save_every=int(TR['save_every']), val_every=10 ** 9, val_steps=1, log_every=int(TR.get('log_every', 20)),
               best_checkpoint_metric=None, ema=dict(enabled=False), mixed_precision=TR.get('mixed_precision', 'fp16'), dataloader_workers=int(TR.get('workers', 2)),
               seed=int(a.get('seed', TR.get('seed', 42))), augmentation_preset=B.get('augmentation_preset', 'default'))
    cj = f"{R}/train.json"; json.dump(cfg, open(cj, 'w'), indent=1); shutil.copy(cj, f"{OUT}/train_{key}.json")
    sh(f"cd {TMP} && {PY} {HELPER} check {cj} {OUT}/aug_samples_{key}.png", f"check_{key}", 1800, env=env, ntail=4)
    t = time.time(); bs = int(TR['batch_size'])
    while True:
        rc = sh(f"cd {TMP} && {PY} -m vesuvius.ink_detection.training.train {cj}", f"train_{key}_b{bs}", int(min(TR['timeout_min'] * 60, max(600, left() - INF.get('reserve_min', 40) * 60))), env=env, ntail=3)
        cks = sorted(glob.glob(f"{R}/ckpt_*.pth")); lg = open(f"{OUT}/logs/train_{key}_b{bs}.log", errors='replace').read()
        if cks or bs <= 1 or 'out of memory' not in lg.lower(): break
        bs //= 2; cfg.update(batch_size=bs, learning_rate=cfg['learning_rate'] / 2); json.dump(cfg, open(cj, 'w'), indent=1); shutil.copy(cj, f"{OUT}/train_{key}.json")
        log('arm', key, 'out of GPU memory; retrying with batch', bs, 'and half the learning rate')
    dt = time.time() - t
    log('arm', key, 'train rc', rc, 'batch', bs, f"{dt:.0f}s", f"{dt / max(1, int(TR['num_iterations'])):.2f} s/step incl. start-up", 'checkpoints', [os.path.basename(c) for c in cks])
    if not cks: return
    want = [c for c in cks if int(os.path.basename(c)[5:11]) in set(INF['steps'])] or [cks[-1]]
    if cks[-1] not in want: want.append(cks[-1])
    os.makedirs(OUT + '/ckpt', exist_ok=True)
    for c in cks: sh(f"{PY} {HELPER} slim {c} {OUT}/ckpt/{key}_{os.path.basename(c)}", f"slim_{key}_{os.path.basename(c)[5:11]}", 600)
    for c in ([] if a.get('no_read') else want[::-1]): read(f"{key}s{int(os.path.basename(c)[5:11]):05d}", c, gpu, env)          # the last checkpoint first, in case time runs out
    for x in glob.glob(f"{R}/*.json") + glob.glob(f"{R}/*.jsonl"): shutil.copy(x, f"{OUT}/run_{key}_{os.path.basename(x)}") if os.path.getsize(x) < 5e6 else None
    done[key] = [os.path.basename(c) for c in cks]
lanes = {}
for i, a in enumerate(CFG['arms']): lanes.setdefault(int(a.get('gpu', i)) % max(1, NGPU), []).append(a)
def lane(g):
    for a in lanes[g]:
        try: run_arm(a, g)
        except Exception as e: log('arm', a['key'], 'failed', repr(e)[:300])
ths = []
for g in sorted(lanes):
    t = threading.Thread(target=lane, args=(g,)); t.start(); ths.append(t)
    if NGPU < 2: t.join()
[t.join() for t in ths]
json.dump(done, open(OUT + '/done.json', 'w'), indent=1)
sh(f"du -sh {OUT}; ls -la {OUT} {OUT}/maps 2>/dev/null | head -80; df -h /kaggle/working | tail -1", 'final', ntail=1)
log('ALL DONE', f"{(time.time() - T0) / 60:.1f} min", done)
