# fl-rot-port: test the any-angle option ported to villa's current main (CPU only, no GPU quota).
#   1. build vc_reader (the C++ transforms library main trains with) from villa at a pinned main commit
#   2. apply main_port.patch (a new preset `default_any_angle` = `default` with one Affine turn ahead of it)
#   3. checks, written to out/port_test.json:
#        graph      the new preset is ["Affine"] + the default graph; 2D and non-square patches keep the default graph
#        unchanged  preset `default` gives bit-identical output before and after the patch (60 seeds)
#        together   image, label and supervision mask turn together (40 seeds), as in the pytest added by the patch
#        angles     the turn is about the patch normal, within [-45, 45] degrees, with a spread that a KS test cannot tell from uniform (p > 0.01), and no change of scale
#   4. best effort: villa's own pytest for the touched test file, if the package imports in this image
import base64, importlib.util, json, os, subprocess, sys, time
T0 = time.time(); OUT = '/kaggle/working/out'; os.makedirs(OUT + '/logs', exist_ok=True)
MAIN = '__MAIN__'; PATCH = base64.b64decode('__PATCH_B64__').decode()
def log(*a):
    s = f"[{time.time() - T0:7.0f}s] " + ' '.join(str(x) for x in a); print(s, flush=True); open(OUT + '/run.log', 'a').write(s + '\n')
def sh(cmd, name, timeout=1800, ntail=6):
    lp = f"{OUT}/logs/{name}.log"
    try: rc = subprocess.run(['bash', '-lc', cmd], stdout=open(lp, 'w'), stderr=subprocess.STDOUT, timeout=timeout).returncode
    except subprocess.TimeoutExpired: rc = 124
    tail = open(lp, errors='replace').read().strip().splitlines()[-ntail:]
    log(f"{name}: rc={rc}"); [log('   |', t[:300]) for t in tail]; return rc
R = dict(main=MAIN, steps={})
def done(): json.dump(R, open(OUT + '/port_test.json', 'w'), indent=1); log('DONE', json.dumps(R.get('verdict'))); sys.exit(0)

R['steps']['image'] = sh("cat /etc/os-release | head -2; python --version; gcc --version | head -1; g++ --version | head -1; (cmake --version | head -1) || true; nproc; python -c 'import torch, numpy; print(torch.__version__, numpy.__version__)'", 'image', 120)
R['steps']['apt'] = sh("export DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y -qq --no-install-recommends nlohmann-json3-dev libcurl4-openssl-dev zlib1g-dev libsqlite3-dev ninja-build pkg-config libconcurrentqueue-dev libboost-dev libblosc-dev libblosc2-dev liblz4-dev libzstd-dev 2>&1 | tail -5", 'apt', 900)
R['steps']['clone'] = sh(f"rm -rf /tmp/villa && git clone -q --filter=blob:none --no-checkout https://github.com/ScrollPrize/villa /tmp/villa && cd /tmp/villa && git sparse-checkout set vc_reader vesuvius/src vesuvius/tests/ink_detection vesuvius/docs && git checkout -q {MAIN} && git log --oneline -1 && du -sh vc_reader vesuvius", 'clone', 1200)
if R['steps']['clone'] != 0: R['verdict'] = 'clone failed'; done()

# ---- build vc_reader, CPU only; fall back to a newer compiler if the image's one cannot build C++20 code
build = (f"cd /tmp/villa && {sys.executable} -m pip install -v --no-input ./vc_reader --config-settings=cmake.define.VC_READER_ENABLE_CUDA=OFF > /tmp/build_full.log 2>&1; rc=$?; "
         f"cp /tmp/build_full.log {OUT}/logs/build_full_$$.log; grep -n -i -E 'CMake Error|error:|fatal|Could NOT|not found|No such file|required' /tmp/build_full.log | head -40; tail -25 /tmp/build_full.log; exit $rc")
sh("cd /tmp/villa/vc_reader && cmake -S . -B /tmp/cfgtest -G Ninja -DVC_READER_ENABLE_CUDA=OFF 2>&1 | tail -40", 'cmake_configure_only', 600, ntail=40)
rc = sh(build, 'build_default', 3000, ntail=45)
if rc != 0 or subprocess.run([sys.executable, '-c', 'import vc_reader.transforms'], capture_output=True).returncode != 0:
    for cxx in ('g++-13', 'g++-12'):
        sh(f"export DEBIAN_FRONTEND=noninteractive; apt-get install -y -qq --no-install-recommends {cxx} {cxx.replace('g++', 'gcc')} || (apt-get install -y -qq software-properties-common && add-apt-repository -y ppa:ubuntu-toolchain-r/test && apt-get update -qq && apt-get install -y -qq --no-install-recommends {cxx} {cxx.replace('g++', 'gcc')})", 'apt_' + cxx, 1200)
        rc = sh(f"export CXX={cxx} CC={cxx.replace('g++', 'gcc')}; rm -rf /tmp/villa/vc_reader/build; " + build, 'build_' + cxx, 3000, ntail=12)
        if rc == 0 and subprocess.run([sys.executable, '-c', 'import vc_reader.transforms'], capture_output=True).returncode == 0: R['compiler'] = cxx; break
ok = subprocess.run([sys.executable, '-c', 'import vc_reader.transforms as A; print(sorted(n for n in dir(A) if n[0].isupper())[:80])'], capture_output=True, text=True)
R['steps']['build'] = ok.returncode; log('import vc_reader.transforms:', ok.returncode, ok.stdout[-600:], ok.stderr[-600:])
if ok.returncode != 0: R['verdict'] = 'vc_reader did not build in this image'; done()

# ---- patch
AUG = '/tmp/villa/vesuvius/src/vesuvius/ink_detection/data/augmentations.py'
sh(f"cp {AUG} /tmp/aug_before.py", 'copy_before', 60)
open('/tmp/main_port.patch', 'w').write(PATCH)
R['steps']['apply'] = sh("cd /tmp/villa && git apply --check -p1 /tmp/main_port.patch && git apply -p1 /tmp/main_port.patch && git status --short && git diff --stat | tail -1", 'apply', 120)
if R['steps']['apply'] != 0: R['verdict'] = 'patch does not apply to this commit'; done()
sh(f"cp {AUG} /tmp/aug_after.py && cd /tmp/villa && git diff > {OUT}/applied.diff", 'copy_after', 60)

import numpy as np, torch
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
before, after = load('/tmp/aug_before.py', 'aug_before'), load('/tmp/aug_after.py', 'aug_after')
names = lambda pipeline: [repr(t).split('(')[0] for t in pipeline.transforms]
C = R['checks'] = {}
try:
    # graph
    base = after.build_augmentations('default', (17, 128, 128), rotation_axes=(0,)); new = after.build_augmentations('default_any_angle', (17, 128, 128), rotation_axes=(0,))
    C['graph'] = dict(default=names(base), any_angle=names(new), ok=names(new) == ['Affine'] + names(base),
                      other_sizes_ok=all(names(after.build_augmentations('default_any_angle', s, rotation_axes=None)) == names(after.build_augmentations('default', s, rotation_axes=None)) for s in ((64, 64), (17, 96, 128))),
                      repr_first=repr(new.transforms[0])[:300])
    try: before.build_augmentations('default_any_angle', (17, 128, 128), rotation_axes=(0,)); C['graph']['unknown_before'] = False
    except ValueError: C['graph']['unknown_before'] = True
    # unchanged: the default preset, before against after, same seeds
    g = torch.Generator().manual_seed(0); img = torch.randn(1, 17, 128, 128, generator=g); lab = (torch.rand(1, 17, 128, 128, generator=g) > 0.7).float()
    smp = {'image': img, 'inklabels': lab, 'supervision_mask': torch.ones_like(lab)}
    pb = before.build_augmentations('default', (17, 128, 128), rotation_axes=(0,)); pa = after.build_augmentations('default', (17, 128, 128), rotation_axes=(0,))
    same = 0
    for seed in range(60):
        a, b = pa(smp, seed=seed), pb(smp, seed=seed); same += int(all(torch.equal(a[k], b[k]) for k in smp))
    C['unchanged'] = dict(seeds=60, identical=same, ok=same == 60 and names(pa) == names(pb))
    # together: the pytest body
    geo, _ = after.build_split_augmentations('default_any_angle', (17, 128, 128), rotation_axes=(0,))
    yy, xx = np.mgrid[:128, :128]; bars = (((yy // 12) % 2 == 0) & (xx > 20) & (xx < 100)).astype(np.float32)
    image = torch.from_numpy(np.repeat(bars[None], 17, axis=0)).unsqueeze(0); sample = {'image': image, 'inklabels': image.clone(), 'supervision_mask': torch.ones_like(image)}
    agree, kept, turned, bad = [], [], 0, []
    for seed in range(40):
        o = geo(sample, seed=seed); sup = o['supervision_mask'] > 0.5; turned += int(not bool(sup.all()))
        ag = ((o['image'] > 0.5) == (o['inklabels'] > 0.5))[sup].float().mean().item(); agree.append(ag); kept.append(sup.float().mean().item())
        if not (o['image'].shape == image.shape and sorted(o['inklabels'].unique().tolist()) in ([0.0, 1.0], [0.0]) and sorted(o['supervision_mask'].unique().tolist()) in ([0.0, 1.0], [1.0])
                and ag > 0.97 and float(o['inklabels'][~sup].sum()) == 0.0 and kept[-1] > 0.6): bad.append(seed)
    C['together'] = dict(seeds=40, turned=turned, agree_min=round(min(agree), 4), agree_mean=round(float(np.mean(agree)), 4), kept_min=round(min(kept), 3), failing_seeds=bad, ok=not bad and turned >= 15)
    # angles: the Affine alone (no quarter turns). Version 3 of this kernel read the angle from the structure tensor of sharp stripes; that
    # estimator reads small angles too large, so its spread could not be held against a uniform one. Here two smooth blobs sit 30 voxels either
    # side of the centre and the angle is the direction of the line between their centroids, which is exact to a small fraction of a degree.
    aff = after.A.Pipeline(after._any_angle((17, 128, 128)), targets=after._TARGETS)
    blob = lambda cy, cx: np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * 3.0 ** 2)).astype(np.float32)
    two = np.repeat((blob(63.5, 93.5) + blob(63.5, 33.5))[None], 17, axis=0)
    ls = {'image': torch.from_numpy(two).unsqueeze(0), 'inklabels': torch.from_numpy((two > 0.5).astype(np.float32)).unsqueeze(0), 'supervision_mask': torch.ones(1, 17, 128, 128)}
    def cen(a2, cols):
        w = a2[:, cols].astype(np.float64); return (w * yy[:, cols]).sum() / w.sum(), (w * xx[:, cols]).sum() / w.sum()
    def angle(a2):
        (ya, xa), (yb, xb) = cen(a2, slice(64, 128)), cen(a2, slice(0, 64)); return float(np.degrees(np.arctan2(ya - yb, xa - xb))), float(np.hypot(ya - yb, xa - xb))
    a0, d0 = angle(two[8]); angs, zsame, dist, untouched = [], [], [], 0
    for seed in range(400):
        o = aff(ls, seed=seed); v = o['image'][0].numpy(); sup = o['supervision_mask'][0].numpy() > 0.5
        if sup.all() and np.array_equal(v, two): untouched += 1; continue        # not turned (probability 0.3)
        an, di = angle(v[8]); angs.append(an); dist.append(di); zsame.append(float(np.abs(v[0] - v[16]).max()))
    a = np.array(angs)
    try:
        from scipy import stats; ks = stats.kstest(a, 'uniform', args=(-45, 90)); ksd, ksp = float(ks.statistic), float(ks.pvalue)
    except Exception as e: ksd, ksp = None, None; log('scipy kstest not available:', repr(e)[:200])
    h9 = np.histogram(np.abs(a), bins=[0, 9, 18, 27, 36, 45.5])[0].tolist()
    C['angles'] = dict(draws=400, turned=int(a.size), untouched=untouched, share_turned=round(a.size / 400, 3), level_reads=round(a0, 3), min=round(float(a.min()), 2), max=round(float(a.max()), 2), mean=round(float(a.mean()), 2),
                       abs_mean=round(float(np.abs(a).mean()), 2), abs_mean_if_uniform=22.5, quartiles=[round(float(q), 1) for q in np.percentile(a, [25, 50, 75])], abs_in_9_degree_bins=h9,
                       blob_distance_min=round(min(dist), 2), blob_distance_max=round(max(dist), 2), blob_distance_level=round(d0, 2), ks_statistic=None if ksd is None else round(ksd, 4), ks_p=None if ksp is None else round(ksp, 4),
                       z_slices_differ_max=round(max(zsame), 6),
                       ok=bool(a.min() >= -45.2 and a.max() <= 45.2 and 0.62 <= a.size / 400 <= 0.78 and (ksp is None or ksp > 0.01) and max(zsame) < 1e-4 and abs(a0) < 0.05 and min(dist) > 59 and max(dist) < 61))
    np.save(OUT + '/angles.npy', a)
except Exception as e:
    import traceback; C['error'] = repr(e)[:500]; log('checks failed:', traceback.format_exc()[-1500:])
R['verdict'] = 'pass' if all(C.get(k, {}).get('ok') for k in ('graph', 'unchanged', 'together', 'angles')) and C['graph'].get('other_sizes_ok') and C['graph'].get('unknown_before') else 'fail'
for k, v in C.items(): log(k, json.dumps(v)[:700])

# ---- best effort: villa's own test file, if the package imports here (it needs the whole training stack; a failure to import is not a test failure)
rc = sh(f"cd /tmp/villa/vesuvius && PYTHONPATH=/tmp/villa/vesuvius/src:/tmp/villa {sys.executable} -m pytest -q -x tests/ink_detection/test_numerical_foundation.py -k 'augmentation or any_angle' -p no:cacheprovider 2>&1 | tail -25", 'pytest', 1200, ntail=14)
R['steps']['pytest'] = rc; R['pytest_note'] = 'rc 0 = villa\'s own tests for the default graph and for the new preset passed in this image; other rc = see logs/pytest.log (usually an import this image lacks)'
open('/tmp/cfg_check.py', 'w').write("from vesuvius.ink_detection.config import AugmentationConfig as C\nprint(C.from_mapping({'augmentation_preset': 'default_any_angle'}))\n")
rc2 = sh(f"cd /tmp/villa/vesuvius && PYTHONPATH=/tmp/villa/vesuvius/src:/tmp/villa {sys.executable} /tmp/cfg_check.py", 'config', 300)
R['steps']['config'] = rc2
done()
