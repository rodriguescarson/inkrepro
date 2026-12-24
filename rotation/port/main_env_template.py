# fl-rot-mainenv: can villa's current main train and read here? (CPU only; no training, no GPU quota)
#   uv sync of main's own lockfile, the port patch, villa's tests for the touched file, the command-line help of the trainer and
#   the reader, and whether main accepts the config stored in the public ink_9um checkpoint.
import base64, json, os, subprocess, sys, time
T0 = time.time(); OUT = '/kaggle/working/out'; os.makedirs(OUT + '/logs', exist_ok=True); TMP = '/tmp/fl'; os.makedirs(TMP, exist_ok=True)
MAIN = '__MAIN__'; PATCH = base64.b64decode('__PATCH_B64__').decode()
CKPT = 'https://huggingface.co/scrollprize/ink_9um/resolve/main/hybrid_3d2d-seed42/step-075000.pth'; CKSHA = 'e635558ae6a1a807a7e5ec1e83adfd45bc3c0ac53883ea43f1d4e085d62a9cab'
def log(*a):
    s = f"[{time.time() - T0:7.0f}s] " + ' '.join(str(x) for x in a); print(s, flush=True); open(OUT + '/run.log', 'a').write(s + '\n')
ENV = {k: v for k, v in os.environ.items() if not (k.startswith('UV_') or k.startswith('PIP_') or k == 'PYTHONPATH')}
ENV.update(UV_CACHE_DIR=TMP + '/uvcache', UV_LINK_MODE='copy', UV_HTTP_TIMEOUT='600', LC_ALL='C.UTF-8', PATH=os.path.expanduser('~/.local/bin') + ':' + ENV.get('PATH', ''))
def sh(cmd, name, timeout=1800, ntail=6):
    lp = f"{OUT}/logs/{name}.log"; t = time.time()
    try: rc = subprocess.run(cmd, shell=True, executable='/bin/bash', stdout=open(lp, 'w'), stderr=subprocess.STDOUT, timeout=timeout, env=ENV).returncode
    except subprocess.TimeoutExpired: rc = 124
    tail = open(lp, errors='replace').read().replace('\r', '\n').strip().splitlines()[-ntail:]
    log(f"{name}: rc={rc} {time.time() - t:.0f}s"); [log('   |', x[:400]) for x in tail]; return rc
R = dict(main=MAIN, steps={})
def done(v): R['verdict'] = v; json.dump(R, open(OUT + '/main_env.json', 'w'), indent=1); log('DONE', v, json.dumps(R['steps'])); sys.exit(0)
st = R['steps']
sh("cat /etc/os-release | head -1; nproc; free -g | head -2; df -h /tmp | tail -1; (nvidia-smi | head -15) || echo no-gpu", 'system', 120, ntail=4)
st['apt'] = sh("export DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y -qq --no-install-recommends build-essential git curl ninja-build pkg-config nlohmann-json3-dev libconcurrentqueue-dev "
               "libboost-dev libcurl4-openssl-dev zlib1g-dev libsqlite3-dev libblosc-dev libblosc2-dev liblz4-dev libzstd-dev 2>&1 | tail -3", 'apt', 900, ntail=2)
st['uv'] = sh('curl -LsSf https://astral.sh/uv/install.sh | sh && uv --version', 'uv_install', 600, ntail=1)
V = TMP + '/villa'; PY = V + '/vesuvius/.venv/bin/python'
st['clone'] = sh(f"rm -rf {V} && mkdir -p {V} && cd {V} && git init -q && git remote add origin https://github.com/ScrollPrize/villa.git && git fetch -q --depth 1 origin {MAIN} && git checkout -q FETCH_HEAD && git rev-parse HEAD && du -sh .", 'clone', 1200, ntail=2)
if st['clone'] != 0: done('clone failed')
skip = "--no-install-package volume-cartographer --no-install-package vc-object-store"
st['sync'] = sh(f"cd {V}/vesuvius && uv sync --frozen --extra models --extra tests {skip}", 'uv_sync', 3300, ntail=8)
if st['sync'] != 0: st['sync_unfrozen'] = sh(f"cd {V}/vesuvius && uv sync --extra models --extra tests {skip}", 'uv_sync_unfrozen', 3300, ntail=8)
if not os.path.exists(PY): done('uv sync failed')
st['torch'] = sh(f"{PY} -c \"import sys, torch, numpy; print(sys.version.split()[0], torch.__version__, numpy.__version__, 'cuda', torch.cuda.is_available(), torch.version.cuda)\"", 'torch', 300, ntail=2)
st['vc_reader'] = sh(f"{PY} -c \"import vc_reader, vc_reader.transforms as A; print(vc_reader.__file__); print(A.Affine(degrees=A.Uniform(-45, 45), rotation_axes='z', p=0.7))\"", 'vc_reader', 300, ntail=3)
st['train_help'] = sh(f"cd {V}/vesuvius && {PY} -m vesuvius.ink_detection.training.train -h", 'train_help', 600, ntail=12)
st['infer_help'] = sh(f"cd {V}/vesuvius && {PY} -m vesuvius.ink_detection.inference.infer --help", 'infer_help', 600, ntail=60)
open(TMP + '/main_port.patch', 'w').write(PATCH)
st['apply'] = sh(f"cd {V} && git apply --check -p1 {TMP}/main_port.patch && git apply -p1 {TMP}/main_port.patch && git diff --stat | tail -1", 'apply', 120, ntail=2)
st['pytest_touched'] = sh(f"cd {V}/vesuvius && PYTHONPATH={V} {PY} -m pytest -q tests/ink_detection/test_numerical_foundation.py -p no:cacheprovider 2>&1 | tail -15", 'pytest_touched', 1800, ntail=8)
st['pytest_ink'] = sh(f"cd {V}/vesuvius && PYTHONPATH={V} {PY} -m pytest -q tests/ink_detection -m 'not slow and not network' -p no:cacheprovider -x -q 2>&1 | tail -25", 'pytest_ink', 3000, ntail=10)
# ---- the public checkpoint's own config, held against main's config reader
ck = TMP + '/ink9um.pth'
st['ckpt'] = sh(f"curl -fL -sS --retry 4 -o {ck} '{CKPT}' && ls -la {ck} && sha256sum {ck} | grep -c {CKSHA}", 'ckpt', 1800, ntail=2)
open(TMP + '/cfgcheck.py', 'w').write(r'''
import json, sys, traceback, torch
c = torch.load(sys.argv[1], map_location='cpu', weights_only=False); cfg = dict(c['config']); json.dump(cfg, open(sys.argv[2], 'w'), indent=1, default=str)
print('checkpoint keys', [(k, type(v).__name__) for k, v in c.items()]); print('config keys', sorted(cfg))
from vesuvius.ink_detection.config import InkConfig
drop = ('wandb_project', 'wandb_entity', 'wandb_resume', 'wandb_run_id', 'fixed_scroll_prior', 'unlabeled_datasets', 'patch_cache_filename', 'volume_cache_dir', 'volume_cache_max_gb', 'volume_auth_json',
        'label_version', 'benchmark', 'max_steps', 'sampling_audit_every', 'pin_memory')
for name, m in (('as stored', cfg), ('with the run-specific keys dropped', {k: v for k, v in cfg.items() if k not in drop})):
    for preset in ('default', 'default_any_angle'):
        try:
            ic = InkConfig.from_mapping(dict(m, augmentation_preset=preset)); print('ACCEPTED', name, preset, type(ic).__name__)
        except Exception as e:
            print('REJECTED', name, preset, repr(e)[:700])
''')
st['config'] = sh(f"cd {V}/vesuvius && {PY} {TMP}/cfgcheck.py {ck} {OUT}/base_config.json", 'config', 900, ntail=8)
done('ok' if all(st.get(k) == 0 for k in ('torch', 'vc_reader', 'train_help', 'infer_help', 'apply', 'pytest_touched', 'config')) else 'see steps')
