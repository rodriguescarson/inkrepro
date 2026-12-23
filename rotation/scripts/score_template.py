# fl-rot-score: score ink maps of the two known texts with the two PUBLISHED scorers, unchanged
# (inkrepro levelling/known_row_eval.py for PHerc0343, levelling/reference_map_eval.py for PHerc0211).
# CPU only. The maps come from other private kernels attached as inputs (/kaggle/input/<slug>/out/maps/*.tif).
# Reference files arrive by presigned URL and stay in /tmp: nothing of them is written to the kernel output.
# Output: out/scores/k343.csv, out/scores/k343.log, out/scores/a211.log, out/scores/maps.txt. Numbers only.
import glob, json, os, subprocess, sys, time
CFG = json.loads(r'''__CFG__''')
T0 = time.time(); OUT = '/kaggle/working/out'; SD = '/tmp/fl_score'; os.makedirs(OUT + '/scores', exist_ok=True); os.makedirs(SD, exist_ok=True)
LOGF = open(OUT + '/run.log', 'a')
def log(*a):
    s = f"[{time.time() - T0:6.0f}s] " + ' '.join(str(x) for x in a); print(s, flush=True); LOGF.write(s + '\n'); LOGF.flush()
ENV = {k: v for k, v in os.environ.items() if not (k.startswith('UV_') or k.startswith('PIP_') or k == 'PYTHONPATH')}
ENV.update(PATH=os.path.expanduser('~/.local/bin') + ':' + ENV.get('PATH', ''), UV_LINK_MODE='copy', LC_ALL='C.UTF-8')
def sh(cmd, out=None, timeout=3600):
    r = subprocess.run(cmd, shell=True, executable='/bin/bash', capture_output=True, text=True, env=ENV, timeout=timeout)
    if out: open(out, 'a').write(r.stdout + (('\nSTDERR\n' + r.stderr[-3000:]) if r.returncode else ''))
    return r.returncode, r.stdout, r.stderr
maps = sorted(glob.glob('/kaggle/input/**/maps/*__d+0*.tif', recursive=True))
log('maps found', len(maps)); open(OUT + '/scores/maps.txt', 'w').write('\n'.join(maps) + '\n')
if not maps: log('ABORT no maps', os.listdir('/kaggle/input')); sys.exit(0)
M = SD + '/maps'; os.makedirs(M, exist_ok=True); seen = {}
for f in maps:                                           # one flat folder; a name that appears in two inputs keeps the first and is reported
    b = os.path.basename(f)
    if b in seen: log('DUPLICATE name, kept', seen[b], 'skipped', f); continue
    seen[b] = f; os.symlink(f, f"{M}/{b}")
rc, _, e = sh('curl -LsSf https://astral.sh/uv/install.sh | sh'); log('uv', rc)
for name, src in CFG['scripts'].items(): open(f"{SD}/{name}", 'w').write(src)
bad = 0
for rel, url in CFG['files'].items():
    dst = f"{SD}/{rel}"; os.makedirs(os.path.dirname(dst), exist_ok=True)
    if subprocess.run(['curl', '-fL', '-sS', '--retry', '4', '-o', dst, url]).returncode != 0: bad += 1; log('fetch failed', rel)
for rel, url in CFG.get('tars', {}).items():
    dst = f"{SD}/{rel}"; os.makedirs(dst, exist_ok=True)
    if subprocess.run(f"curl -fL -sS --retry 4 '{url}' | tar -x -C {dst}", shell=True).returncode != 0: bad += 1; log('fetch failed', rel)
log('reference files', len(CFG['files']), 'tars', len(CFG.get('tars', {})), 'failed', bad)
UVR = "uv run -q --no-project --with numpy --with tifffile --with imagecodecs --with scipy --with opencv-python-headless python -I"
for tag in CFG.get('k343', []):
    ms = sorted(glob.glob(f"{M}/{tag}__*__d+0*.tif"))
    if not ms: log('k343', tag, 'no maps'); continue
    open(OUT + '/scores/k343.log', 'a').write(f"=== {tag}\n")
    rc, o, e = sh(f"cd {SD} && {UVR} known_row_eval.py k343/mesh/{tag} k343/ref k343/letter_boxes.json {' '.join(ms)} --csv {OUT}/scores/k343.csv", OUT + '/scores/k343.log')
    log('k343', tag, 'maps', len(ms), 'rc', rc, (e[-300:] if rc else ''))
if CFG.get('a211') and glob.glob(f"{M}/a211_*__d+0*.tif"):
    rc, o, e = sh(f"cd {SD} && {UVR} reference_map_eval.py a211/ref a211/prob.tif a211/mesh {M}", OUT + '/scores/a211.log')
    log('a211 rc', rc, (e[-300:] if rc else ''))
for f in ('k343.log', 'a211.log'):
    p = OUT + '/scores/' + f
    if os.path.exists(p): log(f, 'lines', sum(1 for _ in open(p)))
log('ALL DONE', f"{(time.time() - T0) / 60:.1f} min")
