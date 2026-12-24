"""push_port.py <kernel-slug> [template.py]  - write a private CPU-only Kaggle script kernel from port_test_template.py + main_port.patch and push it. DRY=1 writes and stops."""
import base64, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); slug = sys.argv[1]; MAIN = 'ecd2c46e6d4c97efb8f18b3b1e0af4cb5f66e3ce'; TEMPLATE = sys.argv[2] if len(sys.argv) > 2 else 'port_test_template.py'
d = os.path.join(here, '..', '..', 'kaggle', 'kernels', slug); os.makedirs(d, exist_ok=True)
src = open(os.path.join(here, TEMPLATE)).read(); patch = open(os.path.join(here, 'main_port.patch'), 'rb').read()
assert src.count('__MAIN__') == 1 and src.count('__PATCH_B64__') == 1
p = os.path.join(d, 'run.py'); open(p, 'w').write(src.replace('__MAIN__', MAIN).replace('__PATCH_B64__', base64.b64encode(patch).decode()))
json.dump({"id": "carsonrodrigues/" + slug, "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": False, "enable_tpu": False,
           "enable_internet": True, "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}, open(os.path.join(d, 'kernel-metadata.json'), 'w'), indent=1)
subprocess.run([sys.executable, '-m', 'py_compile', p], check=True)
if os.environ.get('DRY') == '1': print('written', d); sys.exit(0)
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip())
