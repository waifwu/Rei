"""Merge the PC, PS2, DS and Dreamcast sets in work/assets into dist/assets and write its manifest.

Where the PC and PS2 have the same picture, the sharper one (`pc_better`) is used.
Files are named after their content, so browsers can keep them for good. They are hard links
into work/cache where the disk allows it, so dist/ takes no extra room.
"""
import hashlib
import json
import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import film_stills
import front_pictures
from media import CACHE, SETS, Set

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist/assets'
# The game and english_art.py can run before the screenshots for the front page exist.
BASE = ['ps2_images', 'ps2_sound', 'ps2_movies', 'pc_images', 'pc_sound', 'ds_images', 'ds_battle', 'ds_sound', 'ds_movie', 'dc_movies', 'clean_plates', 'english_art', 'film_stills']
REPLACE = ['pc_better', 'pc_icons']  # their ids already exist in BASE
MOST_FILES, LARGEST = 18_000, 18 * 2 ** 20  # Cloudflare Pages stops at 20,000 files and 25 MiB


def load_set(name):
    """Fill in the new film pictures when upgrading a build from before the Dreamcast update."""
    path = SETS / f'{name}.json'
    if name == 'dc_movies' and not path.is_file():
        raise SystemExit('Run tools/extract_dc.py with the Dreamcast third track first.')
    if name == 'front_pictures' and not path.is_file():
        raise SystemExit('Run python3 tools/build_web.py --for-screenshots and follow the screenshot steps in README.md.')
    entries = {} if name == 'film_stills' and not path.is_file() else json.loads(path.read_text())
    if name == 'film_stills' and any(f'still_{film}' not in entries for film in film_stills.STILLS):
        film_stills.main()
        return json.loads(path.read_text())
    if name == 'front_pictures' and 'front_opening' not in entries:
        pictures = Set(name)
        pictures.entries.update(entries)
        front_pictures.add_opening(pictures)
        pictures.save()
        return pictures.entries
    return entries


def merged(*, for_screenshots=False):
    found = {}
    sets = BASE + REPLACE
    if not for_screenshots:
        sets.append('front_pictures')
    for name in sets:
        for asset, entry in load_set(name).items():
            assert (asset in found) == (name in REPLACE), f'{asset} from {name}: ' + ('no such id' if name in REPLACE else 'id already taken')
            assert asset == asset.lower(), f'{asset}: ids are lower case'
            if name in REPLACE:  # the picture changes, but not how the game animates it
                assert found[asset].get('anim') == entry.get('anim'), f'{asset}: animation differs'
            found[asset] = entry
    return found


def publish(item):
    asset, entry = item
    source = CACHE / entry['file']
    data = source.read_bytes()
    assert data, f'{asset}: empty file'
    path = OUT / entry['folder'] / f'{asset}.{hashlib.sha256(data).hexdigest()[:8]}{entry["ext"]}'
    if not path.exists():
        try:
            os.link(source, path)
        except OSError:
            shutil.copyfile(source, path)
    return asset, path, len(data), {k: v for k, v in entry.items() if k not in ('file', 'ext', 'folder')}


def main(*, for_screenshots=False):
    entries = merged(for_screenshots=for_screenshots)
    for folder in {e['folder'] for e in entries.values()}:
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        done = list(pool.map(publish, sorted(entries.items())))
    keep = {path for _, path, _, _ in done}
    old = [p for p in OUT.rglob('*') if p.is_file() and p not in keep and p.name != 'manifest.json']
    for path in old:
        path.unlink()
    manifest = {asset: {'src': f'assets/{path.relative_to(OUT)}', **extra} for asset, path, _, extra in done}
    (OUT / 'manifest.json').write_text(json.dumps(manifest, separators=(',', ':')))

    largest = max(done, key=lambda d: d[2])
    assert len(done) < MOST_FILES and largest[2] < LARGEST, 'too much for Cloudflare Pages'
    print(f'{len(done)} files, {sum(d[2] for d in done) / 1e6:.0f} MB, largest {largest[0]} at {largest[2] / 1e6:.1f} MB, '
          f'manifest {(OUT / "manifest.json").stat().st_size / 1e6:.2f} MB, {len(old)} old files removed')


if __name__ == '__main__':
    main()
