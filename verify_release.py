"""Verify first science, independent checks, fresh execution and runtime files."""
import hashlib
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parent
for manifest in ['SCIENTIFIC_SEAL.json','WEBSITE_RELEASE.json']:
    for name,digest in json.loads((ROOT/manifest).read_text()).items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,(manifest,name)
for command in [['python3','check_results.py'],['node','check_browser_math.mjs'],['python3','build_site_data.py','--check']]:
    subprocess.run(command,cwd=ROOT,check=True)
with tempfile.TemporaryDirectory(prefix='shelf-horizon-fresh-') as d:
    target=Path(d);shutil.copyfile(ROOT/'study.py',target/'study.py')
    subprocess.run(['python3',str(target/'study.py')],check=True,capture_output=True)
    names=['manifest.json','summary.json']+[r['file'] for r in json.loads((ROOT/'results/manifest.json').read_text())]
    for name in names:
        original=(ROOT/'results'/name).read_bytes();fresh=(target/'results'/name).read_bytes()
        if name.endswith('.gz'):original=gzip.decompress(original);fresh=gzip.decompress(fresh)
        assert original==fresh,name
runtime={str(p.relative_to(ROOT)) for p in (ROOT/'site').rglob('*') if p.is_file()}
assert runtime==set(json.loads((ROOT/'WEBSITE_RELEASE.json').read_text()))
print('PASS: sealed science, independent checks, complete projection,194fresh result bodies and exact runtime set.')
