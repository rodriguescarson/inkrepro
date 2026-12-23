"""push.py <config.json> <kernel-slug>  - write a private Kaggle script kernel from run/rot/train_template.py + config and push it.
A probe config (cfg.probe) is pushed without a GPU: it only checks that every step runs. DRY=1 writes the kernel and stops."""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); cfg_path, slug = sys.argv[1], sys.argv[2]
cfg = json.load(open(cfg_path)); d = os.path.join(here, '..', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True)
src = open(os.path.join(here, 'train_template.py')).read()
assert "'''" not in json.dumps(cfg) and src.count("r'''__CFG__'''") == 1
p = os.path.join(d, 'run.py'); fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, 'w') as f: f.write(src.replace('__CFG__', json.dumps(cfg)))
meta = {"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script",
        "is_private": True, "enable_gpu": not cfg.get('probe'), "enable_tpu": False, "enable_internet": True, "dataset_sources": [],
        "competition_sources": [], "kernel_sources": cfg.get("kernel_sources", []), "model_sources": []}
if not cfg.get('probe'): meta["machine_shape"] = cfg.get("machine_shape", "NvidiaTeslaT4")
json.dump(meta, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1)
subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
if os.environ.get('DRY') == '1': print('written', d); sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
