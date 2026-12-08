# PAO: 5,000 Years Above Earth - Featurette Cut

A 30-minute wordless animated featurette, written as a shooting script for the same film kit and
the same Panda as the finished 50-second short: **1,800.00 seconds**, **43,200 frames** at
**24 fps**, five acts, fifteen sequences, **120 shots**, every cut on a beat of **15 frames**
(**96 bpm**, **2,880 beats**).

## Purpose, and its relation to the short

The finished short is [`../pao/`](../pao/): thirteen shots, 1,200 frames, 50 seconds, rendered
and joined. It stays exactly as it is. Nothing in this folder edits it, and no file in
`../pao/`, `../kit/` or `characters/` is changed by the featurette.

The featurette is the long form of the same story, not a replacement for the short:

- **Everything in the short returns**, expanded and renumbered inside Acts III-V: the wake, the
  dead dome, the grove, the lantern, the capsule, the choice, the shatter, the helmet, the
  airlock, the Moon, the Earth, the beacon and the leap.
- **It restores what fifty seconds had to leave out**: the digging, the spiral-ramp climb, the
  rope bridge, the rack of dead capsules, the rusted maintenance hand wheel, the two-stage
  airlock, the crater run to the pod, and YEAR 0.
- **It adds the backstory the short could only imply**: Acts I and II - the last valley on
  Earth, the five Keepers, the ark, the golden age in Sanctuary Dome-04, the failing sky, the
  farewell and the five-thousand-year sleep.

The short remains the authority for what the finished 50 seconds do; this bible is the
authority for the featurette. Where they tell the same moment differently, the short wins for
the short.

## What is here

| File | What it is |
|---|---|
| [STORY.md](STORY.md) | The master script bible: the story across five acts, the characters, the master cut tables, the mapping to the short, the motifs, the colour rules, the transition design, the sound, the sets and props, the title, and the shot format. |
| [acts/act1_earth_and_ark.md](acts/act1_earth_and_ark.md) | Act I, S001-S024, 00:00.00-06:00.00: Earth & The Ark. |
| [acts/act2_sanctuary_and_farewell.md](acts/act2_sanctuary_and_farewell.md) | Act II, S025-S048, 06:00.00-12:00.00: Sanctuary Dome-04 & The Long Goodnight. |
| [acts/act3_awakening_and_ruin.md](acts/act3_awakening_and_ruin.md) | Act III, S049-S072, 12:00.00-18:00.00: Awakening & The Dead Dome. |
| [acts/act4_the_climb_and_the_choice.md](acts/act4_the_climb_and_the_choice.md) | Act IV, S073-S096, 18:00.00-24:00.00: The Climb, The Seed & The Shatter. |
| [acts/act5_airlock_leap_and_home.md](acts/act5_airlock_leap_and_home.md) | Act V, S097-S120, 24:00.00-30:00.00: Airlock 00, The Leap & Year 0. |
| [validate_script.py](validate_script.py) | The check: the numbers, the beat grid, the action ranges, the cue math, the transitions, the colour and continuity rules. |

Each act file is the shooting script for its act: 24 shots, written to the schema at the end of
[STORY.md](STORY.md). STORY.md is the master. Where an act file and the master disagree, the
master's numbers win and the act file is fixed.

The world's canon numbers are shared with the short and are not restated differently anywhere:
`DOME = 48.0 m` (a floor 96 m across), `TREE = 44.0 m`, `CROWN = 6.7 m`,
`LOFT_FLOOR = 43.0 m`, `PAO_TALL = 1.2 m`; the failing pane is `glass_up8_0`; the airlock is
`00`; the palette is [`../pao/world.py`](../pao/world.py)'s.

## Running the check

From the repository's root:

    python film/pao_feature/validate_script.py

or from this folder:

    python validate_script.py

Add `--summary` for the per-act and per-sequence tables after the report, or `--json` for a
machine-readable report instead of text:

    python film/pao_feature/validate_script.py --summary
    python film/pao_feature/validate_script.py --json

It reads `STORY.md` and the five act files, and prints one line for each check: the count, the
total, or what is wrong and where. It exits 0 when everything is clean, and 1 with a list of
faults when it is not. It writes nothing.

## What it checks

- **The shape.** Five acts, fifteen sequences, 120 shots numbered S001-S120 with no gaps, eight
  shots in every sequence, 43,200 frames in all, 2,880 beats.
- **The beat grid.** Every shot is a whole number of 15-frame beats (`frames % 15 == 0`), so
  every cut falls on a beat; the shots of a sequence add up to exactly 2,880 frames, and each
  act to 8,640.
- **The master table.** `validate_script.py` cross-checks STORY.md: it must reference all five
  act files, mention 43,200 frames and name the 120 shots; its master tables are the authority
  for the numbers.
- **Contiguous action ranges.** In every shot's **Action** bullet, the `fA-fB` ranges tile the
  shot with no gaps and no overlaps: the first begins at f0, the last ends at the shot's last
  frame, and each range begins one frame after the one before. Ranges may be sub-beat - they need
  not begin on a multiple of 15 - but every frame number is inside the shot.
- **Cue math.** `validate_script.py` checks that cue names are unique within each shot, that
  every cue lies inside its shot, and that its frame and seconds agree to within 0.02 s -
  `round(frame / 24, 2)`, so `f90` is `3.75 s` and `f45` is `1.88 s`.
- **Transitions.** Each **Transition** line is `cut -> S0nn`, `dissolve <seconds> s -> S0nn`,
  `dip <seconds> s -> S0nn`, or `fade_out` 0.75 s -> END at the very end. The cut is on a beat; a
  dissolve or dip is laid over it, half at each side, and its half
  (`round(seconds * 24 / 2)` frames, as `film/kit/cut.py` rounds it) fits inside both
  consecutive shots. Durations are positive whole frames written in seconds to two places
  (0.50 s is 12 frames and is legal; one beat is 0.625 s). Each is written so it could become an
  entry in a film's `TRANSITIONS`, with the same meaning cut.py gives it.
- **Colour.** `validate_script.py` enforces the strict palette rules in Acts III-V: no `green`
  tag in S049-S083, no `gold` (or `amber` / `warm_cream`) tag in S049-S070; `gold` must be
  tagged in S071 (the lantern lights) and `green` in S084 (the capsule debut). Every palette
  tag is one of the canonical colours.
- **Continuity is design, not check.** The narrative beats - the twelve-frame frost melt, the
  seed held S090-S114, `glass_up8_0`, YEAR 0 at S118, the lantern dying in S102, right before
  Airlock 00 opens to silence in S103 - are governed against STORY.md, not enforced by the
  script check.

## Render budget

The short is 1,200 frames. This is 43,200: thirty-six times as many. At the kit's measured
speeds on four processor cores (1-3 s for a rough frame, 2-8 s for a draft), one rough pass of
the featurette is 12-36 hours of continuous rendering and one draft pass is 24-96 hours, where
the short is 20-100 minutes at the same rates. A final-quality pass - 8 samples, 1280 x 720
frames scaled up to 1920 x 1080 - is longer again, and the sound is a full half-hour of
synthesized score on top of it.

So the featurette is written and checked first, and rendered sequence by sequence if it is
rendered at all - never as one night's job. The 50-second short remains the finished proof of
the look; this is the blueprint for the long version, and the check, not the renderer, is what
guards it.
