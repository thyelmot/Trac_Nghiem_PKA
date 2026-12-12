"""Keep the illustrations required to answer source questions available locally."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
assets = json.loads((ROOT / 'sources/assets.json').read_text())
for asset in assets:
    path = ROOT / 'Ngan_Hang_Cau_Hoi' / asset['path']
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location', '--retry', '2',
                    '--max-time', '40', asset['url'], '-o', str(path)], check=True)
    data = path.read_bytes()
    assert data.startswith((b'\x89PNG', b'\xff\xd8\xff', b'GIF8', b'RIFF')), (path, data[:50])
    print(path.name, len(data), flush=True)
assert len(assets) == 25
