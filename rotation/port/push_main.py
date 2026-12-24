"""push_main.py <config.json> <kernel-slug>  - private Kaggle script kernel from port/train_main_template.py + config + main_port.patch.
The config's villa_commit is replaced by the pinned commit of main. A probe config is pushed without a GPU. DRY=1 writes the kernel and stops."""
import base64, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); cfg_path, slug = sys.argv[1], sys.argv[2]; MAIN = 'ecd2c46e6d4c97efb8f18b3b1e0af4cb5f66e3ce'
cfg = json.load(open(cfg_path)); cfg['villa_commit'] = MAIN; d = os.path.join(here, '..', '..', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True)
src = open(os.path.join(here, 'train_main_template.py')).read(); patch = open(os.path.join(here, 'main_port.patch'), 'rb').read()
assert "'''" not in json.dumps(cfg) and src.count("r'''__CFG__'''") == 1 and src.count('__PATCH_B64__') == 1
p = os.path.join(d, 'run.py'); fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, 'w') as f: f.write(src.replace('__CFG__', json.dumps(cfg)).replace('__PATCH_B64__', base64.b64encode(patch).decode()))
meta = {"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script",
        "is_private": True, "enable_gpu": not cfg.get('probe'), "enable_tpu": False, "enable_internet": True, "dataset_sources": [],
        "competition_sources": [], "kernel_sources": cfg.get("kernel_sources", []), "model_sources": []}
if not cfg.get('probe'): meta["machine_shape"] = cfg.get("machine_shape", "NvidiaTeslaT4")
json.dump(meta, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1)
subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
if os.environ.get('DRY') == '1': print('written', d); sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
