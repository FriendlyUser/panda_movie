"""Sets and props: Sculta makes them.

A set is written as a .sculta script: boxes, cylinders, lathed and lofted shapes, cut and
joined, with a material for each part. Sculta (https://www.npmjs.com/package/sculta-3d) turns
the script into a .glb file, which the stage brings into Blender.

    made("pao/sets/cryo.sculta")      the .glb, made now if the script has changed
    look("pao/sets/cryo.sculta")      a picture of it by Sculta itself, without Blender

Sculta is found as `sculta` on the PATH, or where SCULTA says:

    npm install -g sculta-3d@0.4.6        # or build it, and set SCULTA to its program

The language is described by Sculta itself: `sculta spec`, and `sculta spec --topic scene`.
What film/README.md says about writing a set for this kit is shorter.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
# Everything the kit makes is kept here: sets, Panda's meshes, frames, sound, the film. The
# folder is hidden because the app's own checks look through every folder that is not, and
# would find the film's sound there (tests/run_tests.gd, _sound_users: the app has four sounds).
BUILD = FILM / ".build"


class Wrong(Exception):
    """Sculta would not make a set: its own words say why."""


def sculta():
    """Where Sculta is."""
    named = os.environ.get("SCULTA")
    places = [named] if named else []
    places += [shutil.which("sculta")]
    for place in places:
        if place and Path(place).is_file():
            return str(place)
    raise Wrong("Sculta was not found. Install it (npm install -g sculta-3d) "
                "or set SCULTA to the path of its program.")


def _version():
    return subprocess.run([sculta(), "--version"], capture_output=True, text=True).stdout.strip()


def _name(script, extra=""):
    """A name for what a script makes, that changes when the script does."""
    text = Path(script).read_bytes() + _version().encode() + extra.encode()
    return "%s-%s" % (Path(script).stem, hashlib.sha1(text).hexdigest()[:12])


def _run(args, script):
    done = subprocess.run([sculta()] + args + [str(script)], capture_output=True, text=True, cwd=str(Path(script).parent))
    if done.returncode:
        raise Wrong("%s: Sculta said (%d):\n%s" % (script, done.returncode, (done.stdout + done.stderr).strip()))
    return done.stdout


def made(script, strict=False):
    """The .glb file of a .sculta script: every named part of it, as one scene. It is kept
    in .build/sets and made again only when the script changes. With `strict`, Sculta refuses
    a part that is not a closed solid; a film's set need not be one, so it is off."""
    script = Path(script)
    if not script.is_absolute():
        script = FILM / script
    out = BUILD / "sets" / (_name(script, "strict" if strict else "") + ".glb")
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp.glb")
        _run(["eval", "--scene", "--strict" if strict else "--no-strict", "--out", str(tmp)], script)
        os.replace(tmp, out)
    return out


def look(script, out=None, view="quad", size=768):
    """A picture of a set by Sculta's own quick renderer: enough to see its shapes and how
    they sit together. `view` is quad (four views at once), front, back, right, left, top
    or iso."""
    script = Path(script)
    if not script.is_absolute():
        script = FILM / script
    out = Path(out) if out else BUILD / "sets" / (_name(script, view + str(size)) + ".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    _run(["render", "--scene", "--view", view, "--size", str(size), "--out", str(out)], script)
    return out


def main():
    """python3 -m kit.sets pao/sets/cryo.sculta   (from the film folder) makes one set, and a picture of it."""
    for script in sys.argv[1:]:
        print(made(script))
        print(look(script))


if __name__ == "__main__":
    main()
