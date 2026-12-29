"""The screens of the game that the front page shows, and a picture from the Dreamcast version's opening: work/assets/front_pictures.json.

  node tools/check_page.mjs chrome ja 800x600 room asuka quiz      takes them, and the same with en
  work/venv/bin/python tools/front_pictures.py                     after that and extract_dc.py, before build_assets.py
"""
import io
import json
from pathlib import Path

from PIL import Image

from media import CACHE, SETS, Set, ffmpeg

ROOT = Path(__file__).resolve().parent.parent

SCREENS = {'front_room': 'room', 'front_asuka': 'asuka_room', 'front_quiz': 'quiz_question', 'front_schedule': 'schedule'}
LANGUAGES = {'ja': '', 'en': '.en'}  # a picture without an ending is the original's
OPENING = 51.5  # the second of the film


def add_opening(pictures):
    """The opening comes from the disc, so an older set of screenshots can be kept."""
    film = json.loads((SETS / 'dc_movies.json').read_text())['dc_op']['file']
    frame = ffmpeg('-ss', OPENING, '-i', CACHE / film, '-frames:v', 1, '-f', 'image2pipe', '-c:v', 'png', '-')
    pictures.picture('front_opening', Image.open(io.BytesIO(frame)).convert('RGB').resize((800, 600), Image.LANCZOS))


def main():
    pictures = Set('front_pictures')
    for language, ending in LANGUAGES.items():
        for name, screen in SCREENS.items():
            pictures.picture(name + ending, Image.open(ROOT / f'work/screens/chrome-{language}-800x600/{screen}.png').convert('RGB'))
    add_opening(pictures)
    pictures.save()


if __name__ == '__main__':
    main()
