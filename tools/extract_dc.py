"""Convert the two films that only the Dreamcast version has, into work/cache and work/assets/dc_movies.json.

  python3 tools/extract_dc.py ["… (Track 3).bin"]
      The first time it needs the third track of the disc, to take the films out of it into work/dc.

Its opening, with a song of its own, and a promotional film the game never plays. Everything else on the disc is in the
PC version too, in the same size or larger. Its texts are in pc_scenes.py and pc_endings.py.
"""
import struct
import sys
from pathlib import Path

from media import ROOT, Set, movie

FILMS = {'dc_op': 'AYANAMI.SFD', 'dc_promo': 'EVA01.SFD'}
FOLDER = ROOT / 'work/dc'
SECTOR, HEAD, DATA, START = 2352, 16, 2048, 45000  # the track holds raw sectors, and the disc counts them from 45000


def take_out(track):
    """Write the films to work/dc. Both are in the main folder of the disc."""
    with open(track, 'rb') as disc:
        def read(sector, size):
            disc.seek((sector - START) * SECTOR)
            raw = disc.read(-(-size // DATA) * SECTOR)
            return b''.join(raw[at + HEAD:at + HEAD + DATA] for at in range(0, len(raw), SECTOR))[:size]

        root = read(START + 16, DATA)[156:190]
        folder, at, found = read(*struct.unpack('<I4xI', root[2:14])), 0, {}
        while at < len(folder):
            if not (length := folder[at]):  # the rest of this sector is empty
                at = (at // DATA + 1) * DATA
                continue
            entry = folder[at:at + length]
            found[entry[33:33 + entry[32]].decode('latin1').split(';')[0]] = struct.unpack('<I4xI', entry[2:14])
            at += length
        FOLDER.mkdir(parents=True, exist_ok=True)
        for name in FILMS.values():
            (FOLDER / name).write_bytes(read(*found[name]))


def main():
    if sys.argv[1:]:
        take_out(Path(sys.argv[1]))
    elif not all((FOLDER / name).is_file() for name in FILMS.values()):
        sys.exit('The Dreamcast films are missing. Run python3 tools/extract_dc.py "sources/Track 3.bin" with the raw third track.')
    made = Set('dc_movies')
    for asset, name in FILMS.items():
        video, sound = movie((FOLDER / name).read_bytes(), '.sfd', 44100, 2)
        made.add(asset, video, '.mp4', 'video')
        made.add(f'{asset}_sound', sound, '.mp3', 'video')
        print(asset, f'{video.stat().st_size / 1e6:.1f} MB', flush=True)
    made.save()


if __name__ == '__main__':
    main()
