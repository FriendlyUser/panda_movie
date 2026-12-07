# Handing over

Where the work on *PAO: 5,000 Years Above Earth* stands, and what someone needs to carry it on:
how to set up a computer for it, how to make the film there or on GitHub, how it is put
together, how to change it, and what is left to do.

Three other files say more:

- `film/README.md` is the kit's manual.
- `film/pao/STORY.md` is the film itself, shot by shot.
- `film/pao/upload.md` is what goes up to YouTube with the film.

## Where it stands

As of 7 December 2026.

**Done**

- **The story and the cut** (`film/pao/STORY.md`): 13 shots and 1,200 frames, exactly 50 seconds
  at 24 frames a second.
- **The making of it**: every shot, set, prop and move, and the sound. Each shot went through
  rounds of review and fixes (see "How the film was reviewed").
- **The checks pass**:
  - `film/test_kit.py`: 37 checks, none skipped.
  - `make.py pao check`: "nothing wrong".
- **What goes up to YouTube with it** (`film/pao/upload.md`): the title, description, tags,
  settings and thumbnail.

**Under way**

The final render, on the machine where the film was made. Rendered frames are not kept in git
(`film/.build/` is ignored), so whoever carries on makes them again: on GitHub (see "On GitHub")
or on their own computer.

**Not done**

- The film has not been uploaded to YouTube.
- The repository has no licence (see "Licences").
- A few small faults were let stand (see "Known faults").

## Setting up a computer

The film was made on Ubuntu 24.04, on 4 processor cores with 16 GB of memory. It needs no
graphics card: Blender's Cycles renders on the processor. Other Linux systems and macOS should
work, but only Ubuntu 24.04 has been tried. It was made with these versions:

| What | Version | For |
|---|---|---|
| Python | 3.13 (3.13.18) | all of it. bpy 5.3.0 runs on Python 3.13 only |
| bpy (Blender as a Python module) | 5.3.0 | rendering. About 900 MB installed |
| numpy, scipy, scikit-image, Pillow | 2.5.3, 1.18.1, 0.26.0, 13.0.0 | the kit, the sound, Panda's model |
| Forma | 0.4.5: commit `089f2df` of [wrong-nebula/forma](https://github.com/wrong-nebula/forma) | the sets and props. Built with Rust: it needs 1.82 or later, and was built with 1.97 |
| ffmpeg | 6.1.1 (Ubuntu's package) | joining the film, and measuring how loud it is |
| Inter typeface | 4.0 (Ubuntu's `fonts-inter`) | the titles, in InterDisplay-ExtraLight. Without it the titles are set in another typeface and look different |

`film/requirements.txt` pins the Python packages. On Ubuntu 24.04, from the repository's folder,
first the system's packages:

- ffmpeg;
- the Inter typeface;
- what Blender needs: the libraries it links against, and something to start its graphics on.
  Blender needs graphics even though Cycles renders on the processor. Mesa's Vulkan driver
  draws on the processor too. A desktop has these already; a server may not.

They are the same packages the GitHub workflows install:

```bash
sudo apt-get install ffmpeg fonts-inter libgl1 libglx0 libx11-6 libxext6 libxfixes3 libxi6 libxrender1 libxkbcommon0 libsm6 libice6 mesa-vulkan-drivers libegl1 libegl-mesa0
```

If neither Vulkan nor EGL is there, Blender stops at the first frame it renders: "Couldn't open
libEGL.so.1", then "Aborted (core dumped)".

Then Python 3.13. Ubuntu 24.04's own Python is 3.12; uv, pyenv or the deadsnakes PPA give 3.13.

```bash
python3.13 -m venv .venv && . .venv/bin/activate && pip install -r film/requirements.txt
```

Then Forma, at the commit the film was made with:

```bash
git clone https://github.com/wrong-nebula/forma ../forma
git -C ../forma checkout 089f2dfd8d71e30730d143599926aa9b2fb90e79
cargo build --release --locked -p forma-cli --manifest-path ../forma/Cargo.toml
export FORMA=$PWD/../forma/target/release/forma
```

The kit finds Forma where `FORMA` says. Without it, the kit looks for `forma` on the `PATH`,
then in `~/.cargo/bin`, then at `wrong-nebula/forma/target/release/forma` in the folder that
holds this repository.

Then see that everything is there:

```bash
python film/test_kit.py
```

That runs 37 checks in under a minute. A check that needs a missing tool is skipped, and
says so.

```bash
python film/make.py pao check
```

That checks everything that can be wrong before a frame is rendered, and ends with "nothing
wrong".

On a Mac, which has not been tried: Homebrew's `ffmpeg` and `rust`, the Inter typeface installed
for the user, and Python 3.13 from python.org or uv.

## Making the film

From the repository's folder, with the Python that has bpy. Everything made goes into
`film/.build/`. The times are for one 4-core computer.

| Command | What it makes | Where, in `film/.build/` | How long |
|---|---|---|---|
| `python film/make.py pao list` | the cut: every shot, its length and its cues | printed | a moment |
| `python film/make.py pao check` | everything that can be wrong before a frame is rendered | printed | 20 s |
| `python film/make.py pao sets` | the sets and props, by Forma, and a picture of each | `sets/`, and the pictures in `pao/sets/` | a minute |
| `python film/make.py pao tour loft` | a set alone, from each view its module names | `pao/tour/loft.png` | minutes |
| `python film/make.py pao stills helmet` | the moments a shot names, at draft size, on a sheet | `pao/stills/sheet_helmet.png` | minutes |
| `python film/make.py pao frames helmet 92 100` | the frames asked for, at draft size | `pao/draft/helmet/0092.png` | seconds a frame |
| `python film/make.py pao rough` | one frame in three at 640 x 360, joined with the sound into a rough cut | `pao/rough/`, `pao/pao_rough.mp4` | some 45 minutes |
| `python film/make.py pao sheet helmet` | a dozen of a shot's rough frames on a sheet, to see it move | `pao/sheets/helmet_rough.png` | seconds |
| `python film/make.py pao draft` | every frame at 960 x 540, joined with the sound | `pao/draft/`, `pao/pao_draft.mp4` | hours |
| `python film/make.py pao final` | every frame at 1280 x 720 (scaled up to 1920 x 1080 in the cut) | `pao/final/` | some 6 hours |
| `python film/make.py pao sound` | the sound alone, and a picture of it | `pao/sound.wav`, `pao/sound.png` | 15 s |
| `python film/make.py pao cut` | the frames there are, and the sound, joined into the film | `pao/pao.mp4` | minutes |
| `python film/make.py pao thumb` | the picture YouTube shows | `pao/thumbnail.png` | a moment |
| `python film/make.py pao all` | check, sound, final, cut and thumb: the film as it is uploaded | all of the above | some 6 hours |

Every step that renders can be given shot names (or the start of one) to work on those shots
alone: `make.py pao final grove helmet`. `--look rough|draft|final` renders in another look,
`--every N` renders one frame in N, and `cut --look rough` joins a look other than the final.

The final render's time is mostly in four shots:

- grove: about 26 seconds a frame, for 135 frames.
- choice and helmet: the longest shots, at 195 and 165 frames.
- wake: about 24 seconds a frame.

The Moon's shots are quickest, at 8 to 10 seconds a frame.

## On GitHub

`.github/` holds two workflows and the setup they share. The setup,
`.github/actions/setup-film/`, installs:

- the system's packages;
- Python 3.13 with `film/requirements.txt`;
- Forma, built at `089f2df` the first time and taken from GitHub's cache after that.

**Checks** (`.github/workflows/checks.yml`) runs:

- when it runs: on every push to `main`, and on every pull request that touches `film/`,
  `characters/` or `.github/`. It can also be started by hand;
- what it runs: the kit's checks, with Blender, Forma and ffmpeg all there so that none is
  skipped, and then the film's check;
- how long: a few minutes, most of them setting up.

**Make the movie** (`.github/workflows/movie.yml`) is started by hand. On GitHub, open Actions,
choose "Make the movie", then "Run workflow", and choose:

- **test**: the rough cut, one frame in three at 640 x 360, with the sound. It is what
  `make.py pao rough` makes. Some 15 to 20 minutes.
- **real**: the film as it goes up to YouTube, and its thumbnail. It is what `make.py pao all`
  makes. Some one and a half hours.

From a terminal with GitHub's CLI:

```bash
gh workflow run movie.yml -f movie=test
```

Use `-f movie=real` for the film itself.

How it runs:

1. **Check the film and list its shots.** `make.py pao check` comes first, so that a broken film
   fails in minutes rather than hours.
2. **Render a shot.** There is one job for each of the 13 shots, all running at once, each on a
   runner of its own. Each job:
   - takes from the cache whatever frames of its shot an earlier run rendered from the same
     files;
   - renders the rest with `make.py pao final <shot>`, adding `--look rough --every 3` for a
     test;
   - keeps its frames in the cache for the next run, even when it fails or is cut short.
3. **Join the film.** This job downloads every shot's frames, then makes the sound, joins the
   cut, makes the thumbnail, and measures the result.

What comes out is on the run's page, under Artifacts: `pao-test` or `pao-real`. It is a zip of:

- the film, `pao_rough.mp4` or `pao.mp4`;
- `thumbnail.png`;
- `sound.png`, a picture of the sound;
- `probe.md`, which is also on the run's page. It holds the film's streams as ffprobe reads them,
  and its loudness as YouTube measures it: the integrated loudness should be -14 LUFS.

Each shot's frames are kept there too for seven days, as `frames-<shot>`.

Things to know:

- **What is rendered again.** A shot's frames are cached under its stamp (see "Stamps"). After a
  change to one shot, a run renders that shot alone; after a change to the kit, it renders every
  shot again.
- **When a shot fails.** The join does not run. On the run's page, "Re-run failed jobs" renders
  the failed shot again, starting from the frames it kept, and then joins the film.
- **Time limit.** A shot's job may run for 6 hours, GitHub's limit, and the longest shot takes
  about an hour.
- **The cache.** GitHub keeps up to 10 GB of cache for a repository and drops what was used least
  recently. The final frames of the whole film come to about 1.2 GB.
- **What it costs.** Nothing, on a public repository's standard runners. On a private one, a
  real run uses about 7 hours of the account's Actions minutes, and a test about 1 to 2 hours.

## How the film is put together

```
film/
  make.py            the one command, with the steps above
  test_kit.py        the kit's checks
  requirements.txt   the Python packages, pinned
  README.md          the kit's manual: read it first
  kit/               the tools, for any film
    film.py          what a film is: its shots in order, and each shot's stamp
    shoot.py         rendering a shot a frame at a time; the looks (final, draft, rough);
                     stills, sheets and tours
    stage.py         Blender, set up for a shot: camera, lights, materials, Panda, the render
    panda.py         Panda as a mesh, from the app's own model of Panda
    acting.py        Panda's moves, and the meshes they make
    sets.py          Forma: finding it, and making a .glb file from a .forma script
    fx.py            dust, sparks, splinters, flickers and shakes, each as a function of time
    sound.py         a small synthesiser, for music and noises
    cut.py           joining the frames and the sound with ffmpeg; titles; the thumbnail
    check.py         what can be wrong with a film before a frame is rendered
  hello/             the smallest film there can be: copy it to start a new one
  pao/               the film
    film.py          the cut: the shots in order, the titles, grain and vignette, the render
                     settings (SHOOT) and the thumbnail
    shots/<shot>.py  one file for each shot: its camera, Panda's acting, its cues, what is put
                     on the set, and what changes from frame to frame
    sets/            the four sets (vault, dome, loft, moon): each a .py file that builds it,
                     and the .forma scripts it brings in
    props/           the props, as .forma scripts: helmet, capsule, cryo-pod, escape pod,
                     lantern, door, hatch, stalk
    props.py         what Pao wears and holds: the helmet and its pack, the capsule and its seed
    moves.py         Pao's acting: what the shots share
    pictures.py      the crayon drawings pinned up in the loft, drawn by code
    sky.py           the Earth and the stars
    world.py         sizes, places and colours, for the whole film
    score.py         the sound: the music and the noises, laid on the film at the shots' cues
    sounds.py        each sound, made by code
    STORY.md         the story, the cut, and every shot in full: the film as it is meant to be
    upload.md        what goes up to YouTube with the film
characters/panda/    Panda, as the desk-pet app has it. kit/panda.py builds Pao from
                     _source/make_frames.py
```

The film keeps a few rules. STORY.md says more, under "Colour" and "What holds it together".

- **Green.** There is no green before S05: the capsule's glow is the film's first green, and
  green belongs to the seed alone.
- **Gold.** There is no warm or gold light before frame 110 of S04, when the lantern comes on.
  Gold is the keepers' colour: the lantern's, and the escape pod's lamp's. The lamp blinks on the
  film's beat, every 30 frames (film frames 907, 937, 967 and so on).
- **The seed at his chest.** After the choice in S07, the seed stays at his chest, and he never
  lets go of it. Food goes up to the mouth; the seed is held at the heart.
- **Length.** The film is exactly 50 seconds. `make.py pao check` fails if the shots add up to
  anything else (SECONDS, in `pao/film.py`).

## Changing a shot

1. Read the shot in STORY.md, and then its file, `film/pao/shots/<shot>.py`. "A shot", in
   `film/README.md`, says what a shot's file may hold.
2. Change it.
3. Look at the change, the quickest way first:
   - `make.py pao stills <shot>` shows the moments the shot names, on a sheet.
   - `make.py pao frames <shot> 40 44 48` renders any frames you name.
   - `make.py pao rough <shot>` renders one frame in three of that shot and joins the rough cut
     of the whole film. Then `make.py pao sheet <shot>` puts a dozen of the shot's frames on a
     sheet.

   Watch the rough cut on a phone, as most people will see the film.
4. Run `make.py pao check`, then commit and push. Checks runs on the push.
5. Make the movie: test, then real.

### Stamps

The frames of a shot are kept, and not rendered again, until a file the shot is made from
changes. Those files are:

- the shot's own file, and its set's;
- every .py, .forma, .png, .json or .npz file that those bring in, from the film and from the
  kit;
- Panda's model.

When one of them changes, all the shot's frames are thrown away and rendered anew. So:

- a change to one shot's file renders that shot again, and no other;
- a change to a set, or to a module the shots share (moves.py, props.py, world.py), renders
  again every shot that uses it;
- a change to anything in `film/kit/`, or to Panda's model, renders the whole film again: some
  6 hours on one computer.

A stamp is the same on any computer for the same files, which is what lets GitHub's cache keep
frames from one run to the next. The stamp does not cover the versions of Blender or Forma:
after changing either, delete `film/.build/` to render everything again. `--keep` keeps a shot's
frames from before a change, to look at work in progress. Never use it for the film.

### Sound

Each shot names its cues (CUES: a name, and the seconds into the shot), and `pao/score.py` lays
the sounds on the film at them. So a shot that is made longer or shorter moves every sound after
it. `make.py pao sound` makes the sound alone, in about 15 seconds; `sound.png` is a picture of
it. When the film is joined, its sound is brought to -14 LUFS, as loud as YouTube plays it.

## How the film was reviewed

Each shot was made, then looked at as an audience would see it, in rounds, until what was wrong
was small. A round went like this:

1. **Critics** each looked through one lens:
   - *story*: does the beat read;
   - *motion*: the acting and its timing;
   - *picture*: the framing, the light and the colour.

   Each looked at the shot's stills, sheets and rough cut at the size of a phone, and listed what
   was wrong. For each problem they gave how bad it was (major or minor), the frames it shows in,
   and a fix in the code's terms.
2. **The director** decided between them: what to fix and how, and what to let stand.
3. **A fixer** worked through the list, worst first, rendering stills after each fix to see it.
4. **A checker** looked at the result cold, without the fixer's report, and said what was fixed
   and what was not. A second fixer took what was left.

Claude agents did each part. The same loop works for people. The rough cut on a phone is the
test that matters: a beat that does not read there does not read.

## Known faults

These were let stand, for this version:

- **S04 grove.** In the lantern's gold, his face is a warm tan-cream rather than white.
- **S06 seed.** The insert is a cheat: the capsule stands upright, though S05 ends with it tipped
  25 degrees.
- **S05 capsule.** The lantern itself is out of the frame. Its swing shows only in its light, and
  faintly.
- **S01 wake.** The frost is a cold blue-white.
- **S13 leap, the titles.** The O of PAO is the same warm white as the P and the A, though the cut
  asked for a faint Earth-blue ring. The director chose to leave it.
- **S08 drawing.** The crayon panda in the keepers' plan stands upright, but in the film's last
  frame he is rolled about 50 degrees. So the drawing and the last frame match only loosely.
- **S11 earth.** The pat slides along the glass more than it lifts and lands.
- **S07 choice.** The jet's ring is bright at the top left of frames 164 to 170.

## What is left to do

1. **The final render**, and the film from it: Make the movie, real (or `make.py pao all`).
2. **Check the film before it goes up.** It should be:
   - 1920 x 1080, at 24 frames a second;
   - 50.0 seconds long;
   - H.264 High, yuv420p;
   - AAC at 48 kHz;
   - -14 LUFS.

   Watch it on a phone, and listen for the silence after the airlock opens.
3. **Upload it to YouTube**, as `film/pao/upload.md` says. It has the title, the description,
   the tags, the settings to choose, and the thumbnail.
4. **Choose a licence** (see "Licences").
5. **The known faults**, if there is time.

## Licences

- **This repository.** It has no licence file, so for now nobody else may reuse its code or its
  film. Choose one.
- **Blender.** Blender is free software under the GNU GPL, and the kit uses it as a Python module
  (bpy). Blender's own licensing FAQ asks that scripts and add-ons written against its Python
  API be shared under a GPL-compatible licence. Giving the code a GPL-compatible licence avoids
  the question.
- **Forma** is under the GPL-3.0-or-later. The kit runs it as a separate program, and none of it
  is in this repository.
- **Inter** is under the SIL Open Font License. The titles are drawn with it, but the font's
  files are not in this repository.
- **Panda** comes from the desk-pet app, which has the same owner as this repository.

## Where this came from

The film and the kit were made in the app's repository,
[FriendlyUser/deskpet_godot](https://github.com/FriendlyUser/deskpet_godot), on its branch
`claude/modest-maxwell-w0zld0`. The history of every change is there. They were copied here from
that branch, as it was at its commit `636bf69`. From here on, the film is worked on in this
repository.
