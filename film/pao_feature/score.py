"""STUB SCORE (skeleton pass): a 1800 s beat-grid bed so the film checks end to end.

This is not the film's sound. The real score (Gate 4: score.py + sounds.py laid on the
492 cues, the G-C-D theme, the 5,000 bell at the title, the S103 silence) replaces this
stub wholesale. A Mix of film.seconds, non-silent: a soft pad swell every 30 s, a tick
on every 96 bpm beat, and one bell at the title (1790.0 s, the S120 cue).
"""
import numpy as np

from kit.sound import RATE, Mix, bell, note, pad

BEAT = 15 / 24


def score(film):
    mix = Mix(film.seconds)
    bed = pad([note(n) for n in ("G3", "C4", "D4")], 30.0)
    for k in range(int(film.seconds // 30)):
        mix.lay(bed, 30.0 * k, 0.09, name="stub pad")
    tick = bell(note("A5"), 0.06)
    for beat in range(int(round(film.seconds / BEAT))):
        mix.lay(tick, beat * BEAT, 0.035, name="stub tick")
    mix.lay(bell(note("C5"), 4.0), 1790.0, 0.3, name="stub title bell")
    return mix
