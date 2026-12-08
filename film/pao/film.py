"""PAO: 5,000 Years Above Earth. The cut: its shots in order, its titles, and how it is finished.

The story, the cut shot by shot and why it is told this way are in STORY.md; what goes on
YouTube with it is in upload.md. Every cut falls on a beat of 15 frames (96 a minute).
"""
TITLE = "PAO: 5,000 Years Above Earth"
SECONDS = 50
SIZE = (1920, 1080)
SHOTS = (
    "wake",       # S01   75  the counter rolls over to 5,000, and he wakes
    "thaw",       # S02   75  the lid opens; a yawn; his tummy rumbles, and he pats it
    "dome",       # S03   75  the dead dome, and the cracked panel bleeding air
    "grove",      # S04  135  the bamboo turns to stone ash; a gold light comes on in the tree
    "capsule",    # S05   90  panting from the climb, he finds the capsule and lifts it to his mouth
    "seed",       # S06   60  his breath clears the frost: a seed, asleep for 5,000 years
    "choice",     # S07  195  he closes his mouth and hugs it; the panel bursts
    "drawing",    # S08   30  the caretakers' plan, in crayon
    "helmet",     # S09  165  the helmet, one-pawed; the airlock opens; silence
    "ridge",      # S10   75  the dead Moon, the Earth, and one gold light left blinking
    "earth",      # S11   90  he pats the seed instead of his belly
    "pod",        # S12   45  the little ship from the drawing, its door open
    "leap",       # S13   90  he leaps across the face of the Earth
)

# How the finished frames are rendered: see the timings in film/README.md. They are scaled up
# to SIZE when the film is joined. Eight samples look the same as twelve once denoised, and
# cost seven tenths as much.
SHOOT = {"final": dict(size=(1280, 720), samples=8, bounces=3)}

# The title comes up over the last shot, in the black sky at the left, on the 5,000 bell, and
# holds to the last frame.
TITLES = [
    dict(text="PAO", at=47.25, lasts=2.75, fade=(0.75, 0), font="InterDisplay-ExtraLight.otf",
         size=0.15, spaced=0.62, x=0.25, y=0.36, colour=(246, 244, 238)),
    dict(text="5,000 YEARS ABOVE EARTH", at=47.5, lasts=2.5, fade=(0.75, 0), font="Inter-Light.otf",
         size=0.03, spaced=0.36, x=0.25, y=0.49, colour=(232, 236, 240)),
]
# Smooth changes across the cuts that carry him from one place to another; the action cuts
# (choice -> drawing -> helmet) stay crisp. Each is split evenly over its cut, so every shot
# keeps its exact length and its cues stay on the 96 bpm grid.
TRANSITIONS = [
    dict(between=("wake", "thaw"), kind="dissolve", duration=0.25),        # waking in the vault
    dict(between=("thaw", "dome"), kind="dip", duration=0.42),             # leaving the vault for the dead dome
    dict(between=("dome", "grove"), kind="dissolve", duration=0.33),       # moving into the bamboo grove
    dict(between=("grove", "capsule"), kind="dip", duration=0.42),         # elliptical climb up to the warm loft
    dict(between=("capsule", "seed"), kind="dissolve", duration=0.25),     # into the frosted capsule insert
    dict(between=("seed", "choice"), kind="dissolve", duration=0.25),      # back from insert to Pao's choice
    dict(between=("helmet", "ridge"), kind="dip", duration=0.42),          # floating out through the airlock into Moon vacuum
    dict(between=("ridge", "earth"), kind="dissolve", duration=0.33),      # Moon reveal to close-up
    dict(between=("earth", "pod"), kind="dissolve", duration=0.25),        # beacon glint to escape pod
    dict(between=("pod", "leap"), kind="dissolve", duration=0.25),         # crouch into the final leap
]
FADES = (0.0, 0.25)              # a hard open on frame one, and a gentle fade at the end, in step with the score
GRAIN = 2
VIGNETTE = 0.3
THUMBNAIL = dict(shot="earth", t=0.75)
