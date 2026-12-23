"""push_score.py <out_slug> <source_kernel_slug> [<source_kernel_slug> ...]

Private CPU kernel that scores the ink maps of other private kernels (attached as inputs) on the two known texts.
  PHerc0343: the four mesh-turned renders of k343_L5 against the winner's 18 letter boxes (public repo files, local copy
             in ref/pherc343-first-letters) with inkrepro levelling/known_row_eval.py as published on origin/main.
  PHerc0211: the four mesh-turned renders against the winner's probability map (CC BY-NC; stays in the private bucket and
             in the kernel's /tmp, never on this Mac and never in a kernel output) with levelling/reference_map_eval.py.
Presigned URLs (24 h) go only into the 0600 kernel file. Needs run/awsenv.sh. DRY=1 writes the kernel and stops."""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(here)); B = os.environ['FL_BUCKET']
slug, sources = sys.argv[1], sys.argv[2:]; assert sources
def presign(key): return subprocess.run(['aws', 's3', 'presign', f"s3://{B}/{key}", '--expires-in', '86400'], capture_output=True, text=True, check=True).stdout.strip()
INK = '/Users/carson/Projects/inkrepro'
scripts = {f: subprocess.run(['git', '-C', INK, 'show', f'origin/main:levelling/{f}'], capture_output=True, text=True, check=True).stdout
           for f in ('known_row_eval.py', 'reference_map_eval.py')}
K = ['k343_L5_lvx', 'k343_L5_m15', 'k343_L5_m30', 'k343_L5_m45']; A = ['a211_t00', 'a211_t15', 'a211_t30', 'a211_t45']
# PHerc0343 bundle: public reference + our four turned meshes -> one tar in the private bucket
stage = os.path.join(ROOT, 'results', 'rot', 'score_k343'); R = os.path.join(ROOT, 'ref', 'pherc343-first-letters')
subprocess.run(['rm', '-rf', stage]); os.makedirs(stage + '/mesh')
subprocess.run(['cp', '-R', f"{R}/outputs/concat_w047-w048_R5B2_z9500-11000.tifxyz", stage + '/ref'], check=True)
subprocess.run(['cp', f"{R}/inputs/concat_w047-w048_R5B2_z9500-11000_letter_boxes.json", stage + '/letter_boxes.json'], check=True)
for t in K: subprocess.run(['cp', '-R', os.path.join(ROOT, 'results', 'rot', 'meshes', t), f"{stage}/mesh/{t}"], check=True)
tar = stage + '.tar'; subprocess.run(['tar', '--no-xattrs', '-C', stage, '-cf', tar, '.'], check=True, env=dict(os.environ, COPYFILE_DISABLE='1'))
subprocess.run(['aws', 's3', 'cp', '--only-show-errors', tar, f"s3://{B}/vesuvius/fl/rot/score_k343.tar"], check=True)
files = {}
for f in ('x.tif', 'y.tif', 'z.tif', 'meta.json'):
    files[f"a211/ref/{f}"] = presign(f"vesuvius/fl/k211t/in/a211_lines123/{f}")
    for t in A: files[f"a211/mesh/{t}/{f}"] = presign(f"vesuvius/fl/k211t/patches/{t}/{f}")
files['a211/prob.tif'] = presign('vesuvius/fl/drive0211b/raw/PHerc0211-crop1711-lines123-manual-20261028-1316-legacyuv20-v9_studiosoft_probability_f32.tif')
cfg = dict(scripts=scripts, files=files, tars={'k343': presign('vesuvius/fl/rot/score_k343.tar')}, k343=K, a211=True)
src = open(os.path.join(here, 'score_template.py')).read(); assert "'''" not in json.dumps(cfg) and src.count("r'''__CFG__'''") == 1
d = os.path.join(here, '..', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True)
p = os.path.join(d, 'run.py'); fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, 'w') as f: f.write(src.replace('__CFG__', json.dumps(cfg)))
meta = {"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script", "is_private": True,
        "enable_gpu": False, "enable_tpu": False, "enable_internet": True, "dataset_sources": [], "competition_sources": [],
        "kernel_sources": ["carsonrodrigues/" + s for s in sources], "model_sources": []}
json.dump(meta, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1)
subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
print('kernel written', slug, 'sources', sources, 'reference files', len(files))
if os.environ.get('DRY') == '1': sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
