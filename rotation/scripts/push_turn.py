"""push_turn.py <out_slug> <source_kernel_slug> [probe]

Private kernel for the labelled tilt test (run/rot/turn_template.py): the public start checkpoint and the fine-tuned arms
(checkpoints in <source_kernel_slug>'s output) read five public, hand-labelled surfaces on three scrolls that the start
checkpoint never trained on, with the image stack turned 0 / 15 / 30 / 45 degrees. Everything it reads is public.
`probe` = no GPU, one cropped surface, two angles: checks that every step runs. DRY=1 writes the kernel and stops."""
import json, os, re, subprocess, sys, urllib.request
here = os.path.dirname(os.path.abspath(__file__)); slug, source = sys.argv[1], sys.argv[2]; probe = 'probe' in sys.argv[3:]
opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ARMS = opt('--models', 'ctl,rot').split(','); ANGLES = [int(a) for a in opt('--angles', '0,30' if probe else '0,15,30,45').split(',')]   # 90 = exact quarter turn, 360 = turned 45 and back (level, resampled twice)
OPEN = 's3://vesuvius-challenge-open-data'; HTTP = 'https://vesuvius-challenge-open-data.s3.amazonaws.com'
SURF = [('s0841w00', 'PHerc0841', 'PHerc0841/segments/20260220213127-w00', '9.366um-1.2m-113keV-volume-20250821151531.zarr', '2.403um-volume-20260319124803/20260918'),
        ('s0841g1', 'PHerc0841', 'PHerc0841/segments/20260220214732-auto_grown_20260220144552896', '9.366um-1.2m-113keV-volume-20250821151531.zarr', '2.403um-volume-20260319124803/20260918'),
        ('s0841g2', 'PHerc0841', 'PHerc0841/segments/20260221022814-auto_grown_20260220174252405', '9.366um-1.2m-113keV-volume-20250821151531.zarr', '2.403um-volume-20260319124803/20260918'),
        ('s0009B', 'PHerc0009B', 'PHerc0009B/segments/20250919125754-auto_grown_20250919055754487_inp_hr', '8.64um-1.2m-116keV-volume-20250521125136.zarr', '2.401um-volume-20250820154339/20260918'),
        ('s0500P2', 'PHerc0500P2', 'PHerc0500P2/segments/20250825181859--1', '9.362um-1.2m-113keV-volume-20250820143440.zarr', '2.215um-volume-20250526151718/20260918')]
if probe: SURF = SURF[2:3]
surfaces = []
for name, scroll, seg, sv, lab in SURF:
    z = json.load(urllib.request.urlopen(f"{HTTP}/{seg}/surface-volumes/{sv}/0/.zarray", timeout=60))
    o = subprocess.run(['uvx', '-q', '--from', 'awscli', 'aws', 's3', 'ls', '--no-sign-request', '--recursive', '--summarize', f"{OPEN}/{seg}/surface-volumes/{sv}/0/"],
                       capture_output=True, text=True, check=True).stdout
    s = dict(name=name, scroll=scroll, sv=f"{OPEN}/{seg}/surface-volumes/{sv}", shape=z['shape'], objects=int(re.search(r'Total Objects:\s*(\d+)', o).group(1)),
             bytes=int(re.search(r'Total Size:\s*(\d+)', o).group(1)), labels=f"{OPEN}/{seg}/ink-labels/{lab}")
    if probe: s['crop'] = f"{z['shape'][1] // 2 - 512},{z['shape'][2] // 2 - 768},1024,1536"
    surfaces.append(s)
b1 = json.load(open(os.path.join(here, '..', 'kaggle', 'cfg', 'b1.json'))); m = next(x for x in b1['models'] if x['key'] == 's42')
cfg = dict(villa_commit=b1['villa_commit'], probe=probe, budget_min=70 if probe else 420, angles=ANGLES,
           models=[dict(key='base', name=m['ckpt'], url=m['files'][0]['url'])] + [dict(key=k, glob=f'/kaggle/input/**/ckpt/{k}_ckpt_*.pth') for k in ARMS],
           infer=dict(overlap=0.0 if probe else 0.5, batch=4 if probe else 16, min_left_min=6), surfaces=surfaces)
src = open(os.path.join(here, 'turn_template.py')).read(); assert "'''" not in json.dumps(cfg) and src.count("r'''__CFG__'''") == 1
d = os.path.join(here, '..', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True); p = os.path.join(d, 'run.py')
open(p, 'w').write(src.replace('__CFG__', json.dumps(cfg)))
meta = {"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script", "is_private": True,
        "enable_gpu": not probe, "enable_tpu": False, "enable_internet": True, "dataset_sources": [], "competition_sources": [],
        "kernel_sources": ["carsonrodrigues/" + source], "model_sources": []}
if not probe: meta["machine_shape"] = "NvidiaTeslaT4"
json.dump(meta, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1)
subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
print('kernel written', slug, 'source', source, 'probe' if probe else 'full', [(s['name'], s['shape'], s['objects'], round(s['bytes'] / 1e6)) for s in surfaces])
if os.environ.get('DRY') == '1': sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
