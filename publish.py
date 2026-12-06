"""Assemble the public ORE release at the GitHub Pages project path."""
import base64
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from time import sleep
from urllib.parse import quote
from urllib.request import urlopen
import zlib

ORIGIN = 'https://ore-objects-and-worlds.handybulb3.chatgpt.site'
ROOT = Path('public')
release = json.loads(Path('release.json').read_text())


def write(name, data):
    target = ROOT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if name.endswith('.html'):
        html = re.sub(r'((?:href|src)="|url=)/(?!/)', r'\1/ore/', data.decode())
        data = html.encode()
    if name in ('app.js', 'guestbook.js'):
        data = data.replace(b"'/api/", ("'" + ORIGIN + "/api/").encode())
    target.write_bytes(data)


def retrieve(item):
    name, digest = item
    for attempt in range(4):
        try:
            with urlopen(ORIGIN + '/' + quote(name) + '?release=' + digest[:12], timeout=75) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError('Checksum mismatch for ' + name)
            write(name, data)
            return
        except Exception:
            if attempt == 3:
                raise
            sleep(2 ** attempt)


with ThreadPoolExecutor(max_workers=8) as pool:
    list(pool.map(retrieve, release['files'].items()))
for name, content in json.loads(zlib.decompress(base64.b64decode(release['text_zlib']))).items():
    write(name, content.encode())
(ROOT / '.nojekyll').touch()
