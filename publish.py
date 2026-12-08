"""Assemble the public ORE release at the GitHub Pages project path."""
import base64
import tarfile
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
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


# Keep all artwork and films on GitHub so a release has no dependency on
# another host at build time. Text editions can be updated in the manifest.
ASSET = 'https://github.com/summerlin1004-creator/ore/releases/download/v1.0.0/ore-public-site.tar.gz'
with TemporaryDirectory() as tmp:
    bundle = Path(tmp) / 'site.tar.gz'
    urlretrieve(ASSET, bundle)
    with tarfile.open(bundle, 'r:gz') as archive:
        for name, digest in release['files'].items():
            data = archive.extractfile(name).read()
            if sha256(data).hexdigest() != digest:
                raise ValueError('Checksum mismatch for ' + name)
            write(name, data)
for name, content in json.loads(zlib.decompress(base64.b64decode(release['text_zlib']))).items():
    write(name, content.encode())
extra_film = Path('we-saved-you-a-seat.mp4')
if extra_film.is_file():
    write('assets/studio-film/we-saved-you-a-seat.mp4', extra_film.read_bytes())
(ROOT / '.nojekyll').touch()