"""make_cfg.py <labels_parent> <out_cfg.json> --mode probe|pilot|main [--iters N] [--batch B] [--lr-mult M] [--p 0.7]
                [--budget MIN] [--read a211_t00,k343_L5_lvx,...] [--segments w035,w039] [--upload 0] [--save-every N] [--steps a,b]

Config for the any-angle training kernel (run/rot/train_template.py).
  <labels_parent>/native9/<segment>/<segment>_{inklabels,supervision_mask}.zarr  = the public ink_9um labels (level 0), copied from
  hf://buckets/scrollprize/datasets/ink_9um/labels/native9-scrollprizeorg-21slices. They are tarred and put in the private bucket
  (s3://$FL_BUCKET/vesuvius/fl/rot/) so the kernel does not depend on several thousand small downloads.
  Surface volumes are read by the kernel from the public open-data bucket; the object count of each is taken here and checked there.
  Renders to read = the tilt series of the two known texts (private bucket, made in November with vc_render_tifxyz).
Presigned URLs (24 h) go into the config file (0600) and the private kernel only, never printed. Needs the AWS env of run/awsenv.sh."""
import csv, io, json, os, re, subprocess, sys
lab_parent, out = sys.argv[1], sys.argv[2]
opt = dict(zip(sys.argv[3::2], sys.argv[4::2])); mode = opt.get('--mode', 'probe'); assert mode in ('probe', 'pilot', 'main'), mode
B = os.environ['FL_BUCKET']; here = os.path.dirname(os.path.abspath(__file__))
def presign(key): return subprocess.run(['aws', 's3', 'presign', f"s3://{B}/{key}", '--expires-in', '86400'], capture_output=True, text=True, check=True).stdout.strip()
OPEN = 's3://vesuvius-challenge-open-data/PHerc0139/segments'; SVNAME = '9.362um-1.2m-113keV-volume-20250728140407.zarr'
NATIVE = {'w035': '20260317000000-w035_2026031718', 'w039': '20260302000000-w039_2026030210', 'w040': '20250831000000-w040_2025083102',
          'w041': '20260108000000-w041_2026010816', 'w044': '20260115000000-w044_2026011522'}
RENDERS = [('a211_t00', 'k211t'), ('a211_t15', 'k211t'), ('a211_t30', 'k211t'), ('a211_t45', 'k211t'),
           ('k343_L5_lvx', 'lvx1'), ('k343_L5_m15', 'lvx2'), ('k343_L5_m30', 'lvx2'), ('k343_L5_m45', 'lvx2')]
segs = opt.get('--segments', 'w035' if mode == 'probe' else ','.join(NATIVE)).split(',')
read = opt.get('--read', 'a211_t00' if mode != 'main' else ','.join(r for r, _ in RENDERS)).split(',')

# ---- labels: check what is on disk, tar, upload
want = []
for s in segs:
    for k in ('inklabels', 'supervision_mask'):
        za = os.path.join(lab_parent, 'native9', s, f"{s}_{k}.zarr", '0', '.zarray'); z = json.load(open(za)); sh, ch = z['shape'], z['chunks']
        n = len([f for f in os.listdir(os.path.dirname(za)) if not f.startswith('.')]); need = -(-sh[1] // ch[1]) * -(-sh[2] // ch[2]) * -(-sh[0] // ch[0])
        assert n == need, f"{s} {k}: {n} chunk files on disk, the array has {need}"
        want.append((s, k, sh))
tar = os.path.join(lab_parent, 'labels_native9.tar'); key = 'vesuvius/fl/rot/labels_native9_' + '_'.join(segs) + '.tar'
if opt.get('--upload', '1') == '1':
    subprocess.run(['tar', '--no-xattrs', '-C', lab_parent, '-cf', tar] + [f"native9/{s}" for s in segs], check=True, env=dict(os.environ, COPYFILE_DISABLE='1'))
    subprocess.run(['aws', 's3', 'cp', '--only-show-errors', tar, f"s3://{B}/{key}"], check=True)

# ---- surface volumes: public bucket, object counts
segments = []
for s in segs:
    uri = f"{OPEN}/{NATIVE[s]}/surface-volumes/{SVNAME}"
    o = subprocess.run(['aws', 's3', 'ls', '--no-sign-request', '--recursive', '--summarize', uri + '/0/'], capture_output=True, text=True, check=True).stdout
    segments.append(dict(name=s, sv=uri, objects=int(re.search(r'Total Objects:\s*(\d+)', o).group(1)), bytes=int(re.search(r'Total Size:\s*(\d+)', o).group(1))))

# ---- renders to read
rows = {}
for rn in sorted({r for _, r in RENDERS}):
    rep = subprocess.run(['aws', 's3', 'cp', f's3://{B}/vesuvius/fl/{rn}/reports/regrow.csv', '-'], capture_output=True, text=True, check=True).stdout
    for r in csv.DictReader(io.StringIO(rep)):
        if r['render_rc'] == '0' and r['tar_bytes']: rows[r['tag']] = dict(r, run=rn)
pieces = [dict(name=t, mpx=round(int(rows[t]['rows']) * int(rows[t]['cols']) / 1e6, 1), url=presign(f"vesuvius/fl/{rows[t]['run']}/renders/{t}.tar")) for t in read]

b1 = json.load(open(os.path.join(here, '..', 'kaggle', 'cfg', 'b1.json'))); m = next(x for x in b1['models'] if x['key'] == opt.get('--model', 's42'))
D = dict(probe=dict(iters=4, batch=2, budget=75, save=2, warm=1, prec='no', tmo=25, log=1, reserve=20),
         pilot=dict(iters=150, batch=64, budget=75, save=150, warm=20, prec='fp16', tmo=25, log=10, reserve=20),
         main=dict(iters=3000, batch=64, budget=690, save=1000, warm=100, prec='fp16', tmo=300, log=50, reserve=240))[mode]
N = int(opt.get('--iters', D['iters'])); p = float(opt.get('--p', 0.7))
arms = [dict(key='ctl', any_angle=0, gpu=0, no_read=mode == 'probe'), dict(key='rot', any_angle=p, gpu=1)]
if mode != 'probe': arms.append(dict(key='base', base_only=True, gpu=0))
if mode == 'main' and opt.get('--seed43', '1') == '1':
    m43 = next(x for x in b1['models'] if x['key'] == 's43'); arms.append(dict(key='b43', base_only=True, gpu=0, name=m43['ckpt'], url=m43['files'][0]['url']))
if opt.get('--rep'):                                                       # second fine-tune seed of both arms + the earlier checkpoints of the first run (attached kernel)
    src, sd = opt['--rep'], int(opt.get('--rep-seed', 43)); kc, kr = opt.get('--rep-keys', 'ctlb,rotb').split(',')   # --rep-keys ctlc,rotc --rep-from rotb,ctlb: third seed + the second seed's earlier checkpoints
    arms = [dict(key=kc, any_angle=0, gpu=0, seed=sd), dict(key=kr, any_angle=p, gpu=1, seed=sd)]
    for st in [int(x) for x in opt.get('--rep-steps', '2000,1000').split(',') if x]:
        for k in opt.get('--rep-from', 'rot,ctl').split(','): arms.append(dict(key=f"{k}s{st:05d}", base_only=True, gpu=0, glob=f"/kaggle/input/**/ckpt/{k}_ckpt_{st:06d}.pth"))
if opt.get('--only'):                                                      # read-only run of other public checkpoints: key,file-name,url[;key,file-name,url]
    arms = [dict(key=k, base_only=True, gpu=i % 2, name=n, url=u) for i, (k, n, u) in enumerate(x.split(',') for x in opt['--only'].split(';'))]
steps = [int(x) for x in opt['--steps'].split(',')] if opt.get('--steps') else [N]
cfg = dict(villa_commit=b1['villa_commit'], probe=mode == 'probe', mode=mode, budget_min=int(opt.get('--budget', D['budget'])),
           model=dict(name=m['ckpt'], url=m['files'][0]['url']), labels_url=presign(key), labels_dir='native9', segments=segments, arms=arms,
           train=dict(num_iterations=N, batch_size=int(opt.get('--batch', D['batch'])), lr_mult=float(opt.get('--lr-mult', 0.2)), warmup_steps=D['warm'],
                      save_every=int(opt.get('--save-every', D['save'])), workers=2, mixed_precision=D['prec'], timeout_min=D['tmo'], log_every=D['log'], seed=42),
           infer=dict(steps=steps, overlap=0.0 if mode == 'probe' else 0.5, batch=4 if mode == 'probe' else 16, reserve_min=D['reserve'], min_left_min=4),
           pieces=pieces, kernel_sources=[f"carsonrodrigues/{x}" for x in opt['--rep'].split(',')] if opt.get('--rep') else [])
fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, 'w') as f: json.dump(cfg, f, indent=1)
print(f"mode {mode}: model {m['key']}, {len(segments)} segments ({sum(s['bytes'] for s in segments) / 1e9:.1f} GB of surface volume, {sum(s['objects'] for s in segments)} objects), "
      f"labels {len(want)} arrays, arms {[(a['key'], a.get('any_angle', '-')) for a in arms]}, {N} steps at batch {cfg['train']['batch_size']}, lr x{cfg['train']['lr_mult']}, "
      f"read {[(x['name'], x['mpx']) for x in pieces]} at steps {steps}, budget {cfg['budget_min']} min")
