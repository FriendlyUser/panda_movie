#!/usr/bin/env python3
"""Renders Free Snacks: its frames, its sound, its cut, and a contact sheet.

    python film/snacks/render.py                          every frame, full size
    python film/snacks/render.py --look rough --every 6   a quick rough cut
    python film/snacks/render.py --shots ask whisper      only some of the shots
    python film/snacks/render.py --force                  draw them again
    python film/snacks/render.py --contact-sheet          and a sheet of all four shots

Frames go to film/.build/snacks/<look>/<shot>/%04d.png. A shot's frames are kept while the
stamp of everything it is made from is unchanged, and thrown away and drawn again when it
changes (or when --force says so). The sound is written to film/.build/snacks/sound.wav,
with a picture of it beside it; the cut is joined with kit.cut, and its thumbnail taken
when that frame has been rendered.
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
if str(FILM) not in sys.path:
    sys.path.insert(0, str(FILM))

from kit import cut, shoot, sound
from kit.film import FPS, Film


def render_sound(film, say=print):
    """The film's score, written as sound.wav, and a picture of it as sound.png."""
    score = importlib.import_module(film.name + ".score")
    began = time.time()
    mix = score.score(film)
    film.build.mkdir(parents=True, exist_ok=True)
    out = mix.wav(film.build / "sound.wav", **getattr(score, "MASTER", {}))
    sound.picture(sound.read(out), film.build / "sound.png")
    say("  %s: %.1f s of sound, made in %.0f s" % (out, mix.seconds, time.time() - began))
    return out


def render_frames(film, look="final", every=1, names=None, force=False, say=print):
    """Draws the frames of the shots picked (all of them for none), keeping the ones a
    stamp says are already right."""
    began = time.time()
    for shot in film.pick(names):
        settings = shoot.sized(film, look, shot)
        folder = shoot.folder_of(film, shot, look)
        folder.mkdir(parents=True, exist_ok=True)
        stamp = shot.stamp(repr(sorted(settings.items())))
        mark = folder / "stamp"
        if force or not mark.exists() or mark.read_text() != stamp:
            for old in folder.glob("*.png"):
                old.unlink()
        mark.write_text(stamp)
        wanted = sorted(set(range(0, shot.frames, every)) | {shot.frames - 1})
        todo = [i for i in wanted if force or not (folder / ("%04d.png" % i)).exists()]
        for i in todo:
            shot.module.draw(i, size=settings["size"]).save(folder / ("%04d.png" % i))
        say("  %-12s %3d frames at %d x %d%s" % (shot.name, len(todo), *settings["size"],
                                                "" if todo else " (all there)"))
    say("  frames in %.0f s" % (time.time() - began))


def make_contact_sheet(film, look="rough", out=None, say=print):
    """Two moments of each shot on one sheet: the four shots across, and two down."""
    from PIL import Image, ImageDraw
    cells = []
    for shot in film.shots:
        folder = shoot.folder_of(film, shot, look)
        have = sorted(int(p.stem) for p in folder.glob("[0-9][0-9][0-9][0-9].png"))
        for moment in shot.stills:
            if not have:
                break
            want = min(shot.frames - 1, int(round(moment * FPS)))
            pick = min(have, key=lambda i: abs(i - want))
            cells.append((folder / ("%04d.png" % pick), "%s  %.2f s" % (shot.name, pick / FPS)))
    if not cells:
        say("  no frames to put on a contact sheet yet")
        return None
    wide = 480
    with Image.open(cells[0][0]) as first:
        high = wide * first.size[1] // first.size[0]
    across = 4
    rows = (len(cells) + across - 1) // across
    sheet = Image.new("RGB", (wide * across, (high + 26) * rows), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)
    for n, (path, words) in enumerate(cells):
        x, y = (n % across) * wide, (n // across) * (high + 26)
        with Image.open(path) as picture:
            sheet.paste(picture.convert("RGB").resize((wide, high), Image.LANCZOS), (x, y + 26))
        draw.text((x + 8, y + 7), words, fill=(235, 235, 210))
    out = Path(out) if out else film.build / "contact_sheet.png"
    sheet.save(out)
    say("  %s" % out)
    return out


def _join(film, look, say=print):
    """`cut.join`, with one hair of a fade in.

    kit.cut builds its filter as "null" plus the fade out when the fade in is 0, which
    ffmpeg will not parse ("nullfade=..."). A thousandth of a second of fade in is
    invisible, and keeps the filter valid without touching the kit."""
    fades = getattr(film.module, "FADES", (0.0, 0.0))
    if fades[0] == 0 and fades[1]:
        film.module.FADES = (0.001, fades[1])
        try:
            return cut.join(film, look)
        finally:
            film.module.FADES = fades
    return cut.join(film, look)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--look", default="final", choices=("rough", "draft", "final"))
    parser.add_argument("--every", type=int, default=1)
    parser.add_argument("--shots", nargs="*")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--contact-sheet", action="store_true")
    parser.add_argument("--no-sound", action="store_true")
    parser.add_argument("--no-cut", action="store_true")
    args = parser.parse_args(argv)
    film = Film("snacks")
    began = time.time()
    if not args.no_sound:
        render_sound(film)
    render_frames(film, args.look, max(1, args.every), args.shots, args.force)
    if not args.no_cut:
        _join(film, args.look)
        thumb = getattr(film.module, "THUMBNAIL", {})
        if thumb:
            shot = film.shot(thumb["shot"])
            i = min(shot.frames - 1, int(round(thumb.get("t", 0.0) * FPS)))
            if (shoot.folder_of(film, shot, args.look) / ("%04d.png" % i)).exists():
                cut.thumbnail(film, args.look)
    if args.contact_sheet:
        make_contact_sheet(film, args.look)
    print("done in %.0f s" % (time.time() - began))
    return 0


if __name__ == "__main__":
    sys.exit(main())
