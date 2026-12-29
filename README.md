# Ayanami Raising Project: Master Edition

An unofficial fan edition of *Neon Genesis Evangelion: Ayanami Raising Project with Asuka Supplementing Project*. It joins the PC, Dreamcast, PlayStation 2 and Nintendo DS versions into one game that runs in a browser, or as an app on Windows, Mac and Android.

You are a second lieutenant at NERV, put in charge of Rei Ayanami or Asuka Langley Soryu. You plan her week, spend your Sundays with her, and see who she becomes.

The game can be read in English, Japanese or Spanish. The voices are Japanese. The game opens in your device's language if it is one of these and in English otherwise, and you can change it on the title screen.

**[Play in your browser](https://rei.ayanami.date/)** · [What comes from which version](#what-comes-from-which-version) · [Apps](#apps) · [Controls](#controls) · [Saving](#saving) · [What is in this repository](#what-is-in-this-repository) · [Build it](#build-it) · [Translate it](#translate-it)

## What comes from which version

| Version | What this edition takes from it |
|---|---|
| PC, 2001 | The 800 × 600 screens and sharper pictures, a voice for the protagonist on Rei's route, 14 job endings the PlayStation 2 version left out, and abilities that go up to 999 if you turn that on |
| Dreamcast, 2002 | The original wording of the scenes and endings that only the PC and Dreamcast versions have, one more opening with its own song, and a promotional film of Rei |
| PlayStation 2, 2003 | The script and the rules, the whole of Asuka's route, nine more endings for Rei, 63 movies, 7,486 voice recordings and the eight shops in town |
| Nintendo DS, 2008 | A quiz with 630 questions, one more ending for each girl, two costumes, and its own wording, opening and battle view, which you can choose in Options |

Together that is 68 endings plus the PC version's 14, 113 items and an album of 217 pictures.

New in this edition are a flowchart of the story, a music player and a video gallery beside the album, a pause menu, touch controls, and saved games you can export to a file.

## Apps

The apps hold the whole game and play without a connection. They say when a new version is out, and the Windows app installs it by itself.

| System | Download | Needs |
|---|---|---|
| Windows | [AyanamiRaisingProject-Setup.exe](https://github.com/waifwu/Rei/releases/latest/download/AyanamiRaisingProject-Setup.exe), about 495 MB | Windows 10 or later |
| Mac | [AyanamiRaisingProject.dmg](https://github.com/waifwu/Rei/releases/latest/download/AyanamiRaisingProject.dmg), about 505 MB | Apple silicon, macOS 13 or later |
| Android | [AyanamiRaisingProject.apk](https://github.com/waifwu/Rei/releases/latest/download/AyanamiRaisingProject.apk), about 395 MB | Android 8 or later |

The desktop apps are not signed with a publisher's certificate. On Windows, choose **More info**, then **Run anyway**. On a Mac, try to open the app, close the warning, then choose **Open Anyway** in **System Settings** under **Privacy & Security**.

## Controls

| Action | Mouse and keyboard | Touch |
|---|---|---|
| Go on | Click, Enter or Space | Tap |
| Choose | Click, or the arrow keys and Enter | Tap |
| Skip text | Hold Ctrl | Touch and hold, or the Skip button |
| Go back or pause | Esc or a right click | Swipe down, or the Menu and Back button |
| Turn pages | Click the arrows on the screen | Swipe left or right |

## Saving

**Nothing is saved by itself.** On a Sunday, choose **System**, then **Save**. There are 18 places.

Saved games stay in the browser or the app you play in. To move them, export them to a file under **Options**, **Saved games**, and import that file in the other one.

## What is in this repository

| Folder | What it holds |
|---|---|
| `web/` | The page and the engine, in plain JavaScript |
| `data/` | The scripts, the rules and all texts, as the engine reads them |
| `i18n/` | The files for translators |
| `tools/` | The programs that read the original games, build the site and check it |
| `notes/` | Lists the tools read, and what the script instructions and the rules of the original games do |
| `english_pictures/` | 15 pictures with their Japanese lettering redrawn in English |
| `desktop/`, `android/` | The apps |
| `pc-port/` | The source of an earlier browser port of the PC version alone |

**The game's sound, movies and most of its pictures are not here**, so a copy of this repository does not run on its own. The tools take them from the original games.

## Build it

Run the commands from the repository root. The build uses Python 3 with Pillow, NumPy and OpenCV, FFmpeg, `vgmstream-cli`, Node.js and Chrome. The English lettering uses the macOS fonts listed in [lettering.py](tools/lettering.py).

**Updating an existing three-version build?** Run the Dreamcast extraction command below, then `python3 tools/film_stills.py` and the [final build](#final-build). The asset builder adds the opening picture to your existing screenshots.

### First build

| Original | Where the tools read it |
|---|---|
| PlayStation 2 disc image | `work/ps2/game.iso` |
| Nintendo DS cartridge image | `work/nds/game.nds` |
| PC installer | Unpack `arik.exe` into `work/arik/` with 7-Zip. Decode the four picture archives as described in [extract_pc.py](tools/extract_pc.py) using [lb5_decode.c](notes/lb5_decode.c). |
| Dreamcast disc | Pass the raw third track (2,352 bytes per sector) to `extract_dc.py`. Substitute your file's path for `sources/Track 3.bin`. |

The first Dreamcast extraction saves `AYANAMI.SFD` and `EVA01.SFD` in `work/dc/`. Once both are there, you can omit the track argument. Generate the film thumbnails after extracting all four versions.

```sh
python3 tools/extract_ps2.py
python3 tools/extract_pc.py
python3 tools/extract_nds.py
python3 tools/extract_dc.py "sources/Track 3.bin"
python3 tools/clean_plates.py
python3 tools/film_stills.py
python3 tools/english_art.py
```

The front page needs screenshots from a running game. Build a temporary version in `dist/` without those pictures and leave the server running. The final build replaces it after you capture the screenshots.

```sh
python3 tools/build_web.py --for-screenshots
python3 -m http.server 8123 --bind 127.0.0.1 --directory dist
```

In a second terminal, capture the screens in both languages. `front_pictures.py` combines them with a frame from the Dreamcast opening. Stop the first server with Ctrl+C when this finishes.

```sh
npx -y playwright-core --version
GAME=http://127.0.0.1:8123/ node tools/check_page.mjs chrome ja 800x600 room asuka quiz
GAME=http://127.0.0.1:8123/ node tools/check_page.mjs chrome en 800x600 room asuka quiz
python3 tools/front_pictures.py
```

### Final build

```sh
python3 tools/build_assets.py
python3 tools/build_web.py
python3 tools/check_dist.py
python3 -m http.server 8123 --directory dist
```

The game is then at [localhost:8123](http://localhost:8123/).

### The apps

They are packed from the finished `dist/`.

```sh
cd desktop
npm ci
npm run build:win
npm run build:mac
```

The installer and the disk image are written to `desktop/release/`. Both commands also draw the icon the Android app needs, so run one of them first. Then, with the Android SDK installed:

```sh
cd android
./gradlew assembleDebug
```

### Checks

| Command | What it checks |
|---|---|
| `node tools/check_page.mjs chrome en` | Goes through every menu in Chrome and finds errors, texts that do not fit and buttons that cannot be reached |
| `node tools/check_facts.mjs` | Single facts about how the game behaves |
| `node tools/check_network.mjs` | Slow, broken and lost connections |
| `python3 tools/check_dist.py` | The built site: sizes, names and missing files |
| `python3 tools/validate_i18n.py` | Every language |

The first three play the game in a browser. Serve it at port 8123 for them, and run `npx -y playwright-core --version` once to get Playwright.

## Translate it

The steps and the rules are in [i18n/README.md](i18n/README.md). An empty line shows the Japanese one in the game, or the English one if you like, so a translation can be played before it is finished.

## Rights

*Neon Genesis Evangelion* and the original games belong to their rights holders. This is a fan project and is not connected to them.
