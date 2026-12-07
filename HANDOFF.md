# Handing over

Where the work on *PAO: 5,000 Years Above Earth* stands, and what someone needs to carry it on:
how to set up a computer for it, how to make the film there or on GitHub, how it is put
together, how to change it, and what is left to do.

Three other files say more:

- `film/README.md` is the kit's manual.
- `film/pao/STORY.md` is the film itself, shot by shot.
- `film/pao/upload.md` is what goes up to YouTube with the film.

## The repository, and who to ask

The repository is [FriendlyUser/panda_movie](https://github.com/FriendlyUser/panda_movie):

```bash
git clone https://github.com/FriendlyUser/panda_movie
```

FriendlyUser owns it. To push to it, or to run "Make the movie" there, ask the owner to add you
as a collaborator. A fork works too: turn Actions on under the fork's Actions tab first, and its
cache starts empty. The owner decides where the film goes up on YouTube.

## Where it stands

As of 7 December 2026.

**Done**

- **The film itself**, made on GitHub by "Make the movie" (real) on 7 December 2026.
  [Run 47873115461](https://github.com/FriendlyUser/panda_movie/actions/runs/47873115461)
  rendered its 1,200 frames, in 1 hour 52 minutes. Then
  [run 47895685304](https://github.com/FriendlyUser/panda_movie/actions/runs/47895685304), with
  the workflows as they are now, took those frames from the cache, checked that every one was
  there, and joined them again, in 9 minutes. As that run's `probe.md` measures it, the film is
  1920 x 1080 at 24 frames a second, 1,200 frames and 50.0 seconds long, H.264 High in yuv420p,
  with stereo AAC sound at 48 kHz, at -14.0 LUFS with a true peak of -1.2 dBFS, and 129 MB. It
  is on both runs' pages, as the artifact `pao-real`, until 7 March 2027.
- **The story and the cut** (`film/pao/STORY.md`): 13 shots and 1,200 frames, exactly 50 seconds
  at 24 frames a second.
- **The making of it**: every shot, set, prop and move, and the sound. Each shot went through
  rounds of review and fixes (see "How the film was reviewed").
- **The checks pass**:
  - `film/test_kit.py`: 37 checks, none skipped.
  - `make.py pao check`: "nothing wrong".
- **What goes up to YouTube with it** (`film/pao/upload.md`): the title, description, tags,
  settings and thumbnail.
- **Making the movie on GitHub** (see "On GitHub"). A test run made the rough cut from start to
  end in 12 minutes: 50.0 seconds at 640 x 360, at -14.0 LUFS
  ([run 47887510264](https://github.com/FriendlyUser/panda_movie/actions/runs/47887510264)).

**Not done**

- Nobody has watched the film GitHub made. Its shots were reviewed as they were made (see "How
  the film was reviewed"), and the film was measured (above), but it has not been played
  through as it will go up.
- The film has not been uploaded to YouTube.
- A few small faults were let stand (see "Known faults").

## Setting up a computer

The film was made on Ubuntu 24.04, on 4 processor cores with 16 GB of memory. It needs no
graphics card: Blender's Cycles renders on the processor. Other systems that bpy 5.3.0 is made
for (see the table) should work, but only Ubuntu 24.04 has been tried. It was made with these
versions:

| What | Version | For |
|---|---|---|
| Python | 3.13 (3.13.18) | all of it. bpy 5.3.0 runs on Python 3.13 only |
| bpy (Blender as a Python module) | 5.3.0 | rendering. About 900 MB installed. It is made for Linux on x86-64, macOS 13 or later on Apple silicon, and Windows; not for Intel Macs or Linux on ARM |
| numpy, scipy, scikit-image, Pillow | 2.5.3, 1.18.1, 0.26.0, 13.0.0 | the kit, the sound, Panda's model |
| Forma | 0.4.5: commit `089f2df` of [wrong-nebula/forma](https://github.com/wrong-nebula/forma) | the sets and props. Built with Rust: it needs 1.82 or later, and was built with 1.97 |
| ffmpeg | 6.1.1 (Ubuntu's package) | joining the film, and measuring how loud it is |
| Inter typeface | 4.0 (Ubuntu's `fonts-inter`) | the titles: PAO in InterDisplay-ExtraLight, the line under it in Inter-Light. Without it the titles are set in another typeface and look different |

`film/requirements.txt` pins the Python packages. On Ubuntu 24.04, from the repository's folder,
first the system's packages:

- ffmpeg;
- the Inter typeface;
- what Blender needs: the libraries it links against, and something to start its graphics on.
  Blender needs graphics even though Cycles renders on the processor. Mesa's Vulkan driver
  draws on the processor too. A desktop has these already; a server may not.

They are the same packages the GitHub workflows install:

```bash
sudo apt-get update
```

```bash
sudo apt-get install ffmpeg fonts-inter libgl1 libglx0 libx11-6 libxext6 libxfixes3 libxi6 libxrender1 libxkbcommon0 libsm6 libice6 mesa-vulkan-drivers libegl1 libegl-mesa0
```

If neither Vulkan nor EGL is there, Blender stops at the first frame it renders: "Couldn't open
libEGL.so.1", then "Aborted (core dumped)".

Then Python 3.13. Ubuntu 24.04's own Python is 3.12, and bpy 5.3.0 has no build for it. uv,
pyenv or the deadsnakes PPA give 3.13; from deadsnakes, install both `python3.13` and
`python3.13-venv`. Then, in the repository's folder, a virtual environment with the film's
packages:

```bash
python3.13 -m venv .venv && . .venv/bin/activate && pip install -r film/requirements.txt
```

In each new terminal, run `. .venv/bin/activate` again: `python` is then the one with bpy.

Then Forma, at the commit the film was made with. It is built with Rust 1.82 or later, and
Ubuntu's own `cargo` (1.75) is too old: install Rust with [rustup](https://rustup.rs), and
`sudo apt-get install build-essential` for the linker it needs. Then, from the repository's
folder, build Forma beside it:

```bash
git clone https://github.com/wrong-nebula/forma ../wrong-nebula/forma
git -C ../wrong-nebula/forma checkout 089f2dfd8d71e30730d143599926aa9b2fb90e79
cargo build --release --locked -p forma-cli --manifest-path ../wrong-nebula/forma/Cargo.toml
```

The kit looks for Forma in four places, in this order:

1. where the `FORMA` environment variable says;
2. `forma` on the `PATH`;
3. `~/.cargo/bin/forma`;
4. `wrong-nebula/forma/target/release/forma` in the folder that holds this repository, which is
   where the lines above build it.

A Forma on the `PATH` or in `~/.cargo/bin` comes before the one beside the repository, so if
another version of Forma is there, set `FORMA`. If `FORMA` names a file that is not there, the
kit goes on to the next place without saying so.
When it finds no Forma at all, `make.py pao check` says to install it with
`cargo install --git https://github.com/wrong-nebula/forma`. That builds Forma's newest commit,
not the one the film was made with: build `089f2df` as above instead.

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

On a Mac with Apple silicon, which has not been tried: Homebrew's `ffmpeg` and `rust`, Python
3.13 from python.org or uv, and Inter's .otf files installed for the user. The kit looks for
InterDisplay-ExtraLight.otf and Inter-Light.otf by name, so Inter's variable font alone will
not do.

## Making the film

From the repository's folder, with the Python that has bpy. Everything made goes into
`film/.build/`. The times are for one 4-core computer. In the rest of this file, `make.py` is
short for `python film/make.py`.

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
| `python film/make.py pao final` | every frame at 1280 x 720 (scaled up to 1920 x 1080 in the cut) | `pao/final/` | some 7 hours |
| `python film/make.py pao sound` | the sound alone, and a picture of it | `pao/sound.wav`, `pao/sound.png` | 15 s |
| `python film/make.py pao cut` | the frames there are, and the sound, joined into the film | `pao/pao.mp4` | minutes |
| `python film/make.py pao thumb` | the picture YouTube shows | `pao/thumbnail.png` | a moment |
| `python film/make.py pao all` | check, sound, final, cut and thumb: the film as it is uploaded | `pao/final/`, `pao/sound.wav`, `pao/sound.png`, `pao/pao.mp4`, `pao/thumbnail.png` | some 7 hours |

`rough`, `draft`, `final`, `stills`, `sheet` and `all` can be given shot names (or the start of
one) to work on those shots alone: `make.py pao final grove helmet`. `frames` takes one shot and
the numbers of its frames, and `tour` takes a set's name. `--look rough|draft|final` renders in
another look, `--every N` renders one frame in N, and `cut --look rough` joins a look other than
the final.

`rough` and `draft` make the sound only if there is none yet: see "Sound".

Where the final render's time goes, as GitHub took it in the real run of 7 December 2026, each
shot on a runner of its own:

| Shot | Frames | A frame | The shot |
|---|---|---|---|
| S01 wake | 75 | 25 s | 32 min |
| S02 thaw | 75 | 28 s | 35 min |
| S03 dome | 75 | 23 s | 29 min |
| S04 grove | 135 | 13 s | 28 min |
| S05 capsule | 90 | 36 s | 53 min |
| S06 seed | 60 | 27 s | 27 min |
| S07 choice | 195 | 32 s | 104 min |
| S08 drawing | 30 | 28 s | 14 min |
| S09 helmet | 165 | 24 s | 66 min |
| S10 ridge | 75 | 9 s | 11 min |
| S11 earth | 90 | 8 s | 12 min |
| S12 pod | 45 | 13 s | 10 min |
| S13 leap | 90 | 6 s | 8 min |

One after another, that is about 7 hours. The shots in the loft and the vault take 24 to 36
seconds a frame; the Moon's take 6 to 13.

## On GitHub

`.github/` holds three workflows and the setup two of them share. The setup,
`.github/actions/setup-film/`, installs:

- the system's packages;
- Python 3.13 with `film/requirements.txt`;
- Forma, built at `089f2df` the first time and taken from GitHub's cache after that.

**Checks** (`.github/workflows/checks.yml`) runs:

- when it runs: on a push to `main`, or a pull request, that changes something in `film/`,
  `characters/` or `.github/`. It can also be started by hand, under Actions;
- what it runs: the kit's checks, with Blender, Forma and ffmpeg all there so that none is
  skipped, and then the film's check;
- how long: a few minutes, most of them setting up.

**Make the movie** (`.github/workflows/movie.yml`) is started by hand. On GitHub, open Actions,
choose "Make the movie", then "Run workflow", and choose:

- **test**: the rough cut, one frame in three at 640 x 360, with the sound. It is what
  `make.py pao rough` makes. About 12 minutes.
- **real**: the film as it goes up to YouTube, and its thumbnail. It is what `make.py pao all`
  makes. About two hours, most of them for its longest shot, S07 choice.

A run whose frames are all in the cache renders none of them, and takes under 10 minutes.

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
   cut, makes the thumbnail, and measures the result. A real run first checks that every frame
   is there, and stops if one is not: the cut would stand in for it with the frame before, which
   a test wants and the real film does not. A test makes a thumbnail only if the frame
   it shows is one of those the test rendered (one in three); THUMBNAIL, in `pao/film.py`, names
   that frame. If not, the test goes on without one.

What comes out is on the run's page, under Artifacts: `pao-test` or `pao-real`. It is a zip of:

- the film, `pao_rough.mp4` or `pao.mp4`;
- `thumbnail.png`;
- `sound.png`, a picture of the sound;
- `probe.md`, which is also on the run's page and in the join's log. It holds the film's streams
  as ffprobe reads them, and its loudness as YouTube measures it: the integrated loudness should
  be -14 LUFS.

GitHub keeps it there for 90 days. Each shot's frames are kept there too, for seven days, as
`frames-<shot>`.

**Keep the film** (`.github/workflows/keep.yml`), started by hand, puts the film a run made on a
release of this repository, where it is not deleted: the film, its thumbnail, the picture of its
sound and `probe.md`, under a tag at the commit the film was made from. Give it the run's number
(the last part of its page's address) and a tag:

```bash
gh workflow run keep.yml -f run=<run number> -f tag=pao-<date>
```

Things to know:

- **What is rendered again.** A shot's frames are kept in GitHub's cache under its stamp (see
  "Stamps"), and under the versions in `film/requirements.txt` and Forma's commit. A run renders
  again only the shots whose stamp, or those versions, have changed since an earlier run; the
  other shots' frames come from the cache.
- **Branches.** Checks runs on a push to `main` and on a pull request. "Make the movie" runs on
  the branch chosen under "Use workflow from"; from a terminal,
  `gh workflow run movie.yml --ref <branch> -f movie=test`. A run on a branch takes frames from
  `main`'s cache as well as its own, but a run on `main` does not take frames rendered on
  another branch.
- **When a shot fails.** The join does not run. On the run's page, "Re-run failed jobs" renders
  the failed shot again, starting from the frames it kept, and then joins the film.
- **Time limit.** GitHub stops a job after 6 hours. So that a shot that runs long keeps what it
  rendered, its render is stopped after 335 minutes, and its job after 355: the frames it made
  go to the cache, the shot fails, and "Re-run failed jobs" carries on from them. The longest
  shot, S07 choice, takes about 1 hour 45 minutes.
- **The cache.** GitHub keeps up to 10 GB of cache for a repository. It drops what was used
  least recently when that is full, and anything not used for 7 days. The final frames of the
  whole film come to about 1.2 GB.
- **What it costs.** Nothing, on a public repository's standard runners. On a private one, the
  runs count against the account's Actions minutes: here a real run's jobs came to about 7.5
  hours in all, and a test's to about 1 hour. A private repository's runners can be slower,
  which makes both longer.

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
    props.py         what Pao wears and holds: the helmet and its pack, the capsule and its
                     seed, the stalk of dead bamboo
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
  Gold is the keepers' colour: the lantern's, and the escape pod's lamp's. The lamp blinks every
  30 frames, two of the music's beats (film frames 907, 937, 967 and so on).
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
     sheet. If the change moved the shot's cues, changed its length or changed the sound, run
     `make.py pao sound` first: rough makes the sound only when there is none, and would join
     the old one.

   Watch the rough cut on a phone, as most people will see the film.
4. If the change alters what the shot shows, or when, change its part of STORY.md to match.
5. Run `make.py pao check`, then commit and push. Checks runs on the push to `main`, or on the
   pull request.
6. Make the movie: test, then real.

### Stamps

The frames of a shot are kept, and not rendered again, until something the shot is made from
changes. Its stamp covers:

- the shot's own file, and its set's;
- every .py file of the film or the kit that those import, and every .forma, .png, .json or .npz
  file they name;
- Panda's model (`characters/panda/_source/make_frames.py`);
- the look's settings: the size, the samples and so on.

When one of them changes, all the shot's frames are thrown away and rendered anew. So:

- a change to one shot's file renders that shot again, and any shot that imports it.
  `capsule.py` (S05) is imported by `seed.py` and `choice.py`, so a change to it renders S05,
  S06 and S07;
- a change to a set, or to a module the shots share (moves.py, props.py, world.py), renders
  again every shot that uses it;
- a change to the kit's modules that render (`film.py`, `shoot.py`, `stage.py`, `panda.py`,
  `acting.py`, `sets.py`, `fx.py`), or to Panda's model, renders the whole film again: some 6
  hours on one computer;
- a change to SHOOT, in `pao/film.py`, renders every final frame again, and a change to SIZE
  every draft and rough frame.

Nothing else is in a stamp. `kit/check.py`, `kit/cut.py`, `kit/sound.py`, `pao/score.py`,
`pao/sounds.py` and the rest of `pao/film.py` (the titles, grain and vignette) are used only
after the frames are made, so a change to them renders nothing again.

Two more things are kept between runs on a computer, and not covered by a stamp:

- **The versions of Blender and Forma.** After changing either, delete `film/.build/` to render
  everything again. GitHub's cache already tells the versions apart.
- **Panda's meshes**, in `film/.build/pao/meshes/`, one for each pose. They are not made again
  when Panda's model changes, so after a change to `make_frames.py` or `kit/panda.py`, delete
  that folder. On GitHub they are made afresh on every run.

A stamp is the same on any computer for the same files, which is what lets GitHub's cache keep
frames from one run to the next. `--keep` keeps a shot's frames from before a change, to look at
work in progress. Never use it for the film.

### Sound

Each shot names its cues (CUES: a name, and the seconds into the shot), and `pao/score.py` lays
the sounds on the film at them. So a shot that is made longer or shorter moves every sound after
it. `make.py pao sound` makes the sound alone, in about 15 seconds; `sound.png` is a picture of
it. Make it again after any change to a shot's length or cues: the rough and draft cuts make it
only when there is none. When the film is joined, its sound is brought to -14 LUFS, as loud as
YouTube plays it.

A few things are set in the film's time, not a shot's, and do not move with the shots:

- the escape pod's gold lamp: FIRST_BLINK and BLINK_EVERY (907 and 30), in `pao/sets/moon.py`;
- the titles: `at` (47.25 and 47.5 seconds), in TITLES in `pao/film.py`.

Some cues were set by hand to meet them: the lamp's blinks in ridge, the glint in earth (film
frame 1057) and the ping in pod (1087), and the sounds in `score.py` that go with them. A change
to the length of a shot before them means setting these again by hand.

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

- **S04 grove.** In the lantern's gold, the lit half of his face and belly is a warm cream that
  can read as tan fur beside the cold white of the other half.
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

1. **Download the film, keep it, and watch it.** It is the artifact `pao-real` on the page of
   [run 47895685304](https://github.com/FriendlyUser/panda_movie/actions/runs/47895685304), and
   GitHub deletes it on 7 March 2027. From a terminal:

   ```bash
   gh run download 47895685304 -R FriendlyUser/panda_movie -n pao-real
   ```

   Watch it on a phone, as most people will see it, and listen for the silence after the
   airlock opens.
2. **Check a film made again before it goes up**, after a change. It should be:
   - 1920 x 1080, at 24 frames a second;
   - 50.0 seconds long;
   - H.264 High, yuv420p;
   - AAC at 48 kHz;
   - -14 LUFS.

   A film made on GitHub has all of this in its `probe.md`. For a film made on your own
   computer:

   ```bash
   ffprobe -v error -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,sample_rate:format=duration -of default=noprint_wrappers=1 film/.build/pao/pao.mp4
   ```

   ```bash
   ffmpeg -hide_banner -nostats -i film/.build/pao/pao.mp4 -vn -af ebur128 -f null - 2>&1 | sed -n '/Summary:/,$p'
   ```

   The second gives the loudness: its line `I:` should say -14.0 LUFS. Then watch it, as above.
3. **Upload it to YouTube**, as `film/pao/upload.md` says. It has the title, the description,
   the tags, the settings to choose, and the thumbnail.
4. **The known faults**, if there is time.

## Licences

- **This repository.** The code is under the GNU GPL, version 3 or any later version
  (`LICENSE`): the kit, the films' scripts (the shots, sets, props and sounds, and the code that
  draws the pictures), and the workflows. The films as they are rendered, the story
  (`film/pao/STORY.md`), the text for YouTube (`film/pao/upload.md`), Panda
  (`characters/panda/`) and the characters the film draws are not: all rights in them are
  reserved. The README's "Licence" says exactly which is which. `film/` has its own copy of
  the licence (`film/LICENSE`), and its manual says the same in its own "Licence", so that the
  folder keeps its terms wherever it is copied.
- **Blender.** Blender is free software under the GNU GPL, and the kit uses it as a Python module
  (bpy). Blender's own licensing FAQ asks that scripts and add-ons written against its Python
  API be shared under a GPL-compatible licence. The code here is under the GPL itself, which
  settles that.
- **Forma** is under the GPL-3.0-or-later. The kit runs it as a separate program, and none of it
  is in this repository.
- **Inter** is under the SIL Open Font License. The titles are drawn with it, but the font's
  files are not in this repository.
- **Panda** comes from the desk-pet app, which has the same owner as this repository. Its
  pictures and its model are not under the GPL here.

## Where this came from

The film and the kit were made in the app's repository,
[FriendlyUser/deskpet_godot](https://github.com/FriendlyUser/deskpet_godot), on its branch
`claude/modest-maxwell-w0zld0`. The history of every change is there. They were copied here from
that branch, as it was at its commit `636bf69`. From here on, the film is worked on in this
repository.

The app's repository still has its own `film/`, the same as this one file for file on
7 December 2026, and under the same licence; the app itself is under none. A change made
here is not made there by itself: copy it across if the two are to stay alike.
