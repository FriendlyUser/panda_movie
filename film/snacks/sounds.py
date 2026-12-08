"""The sounds of Free Snacks, each made by code from the kit's few instruments.

Every one is a function that gives the sound (see kit/sound.py: one row of numbers, or two
for left and right, 48,000 a second). score.py lays them on the film. Nothing is recorded,
and nothing is random that is not seeded: the film sounds the same every time.

The music is in C: a playful marimba tune over a light plucked bass, dry pizzicato ticks
while Blue fakes his nap, a dreamy celesta and harp shimmer in the cloud, and a run up to a
C9 stinger when the truth lands.
"""
import math

import numpy as np

from kit.sound import (band, bell, chorus, clock, count, hiss, low, note, pluck, room,
                       shaped, slide, swell, thud, tone)


def _two(sound):
    return sound if np.ndim(sound) == 2 else np.stack([sound, sound], axis=1)


# ---------------------------------------------------------------- the instruments

def marimba(pitch, seconds=0.8, soft=1.0):
    """A marimba bar: a warm wooden knock, hollow under it, that dies quickly."""
    t = clock(seconds)
    body = np.sin(2 * math.pi * pitch * t) * np.exp(-t / 0.16)
    body += 0.40 * np.sin(2 * math.pi * pitch * 4.0 * t + 0.3) * np.exp(-t / 0.04)
    body += 0.18 * np.sin(2 * math.pi * pitch * 9.7 * t) * np.exp(-t / 0.015)
    return shaped(body, 0.001, seconds, 0.06) * 0.5 * soft


def celesta(pitch, seconds=1.6, soft=1.0):
    """A small bell struck softly, with its octave above, faint."""
    out = bell(pitch, seconds, bright=0.45)
    above = bell(pitch * 2, seconds * 0.6, bright=0.25, seed=3)
    out[:len(above)] += 0.20 * above
    return out * soft


def pizz(pitch, seconds=0.35, soft=1.0):
    """A dry plucked string, short: the comedy bass."""
    return pluck(pitch, seconds, bright=0.35) * soft


def harp(pitch, seconds=1.4, soft=1.0):
    """A plucked string, longer and brighter: the dream."""
    return pluck(pitch, seconds, bright=0.55) * soft


def bass(pitch, seconds=1.0):
    """A low plucked bass note, muted."""
    return low(pluck(pitch, seconds, bright=0.2), 520)


# ---------------------------------------------------------------- the noises

def chirp_ask(seed=0):
    """Pink's cheerful penguin chirp: a quick rising syllable and a falling answer."""
    out = np.zeros(count(0.22))
    for k, (a, b, when, lasts) in enumerate(((note("E6"), note("B6"), 0.0, 0.08),
                                             (note("C7"), note("G6"), 0.09, 0.11))):
        t = clock(lasts)
        f = slide(a, b, lasts, 0.7) * (1 + 0.02 * np.sin(2 * math.pi * 32 * t))
        one = tone(f, lasts, "triangle", top=9000) * np.exp(-t / (lasts * 0.7))
        start = count(when)
        out[start:start + len(one)] += one[:len(out) - start] * (0.9 - 0.2 * k)
    return shaped(out, 0.004, 0.22, 0.06) * 0.5


def bubble_pop():
    """A comic speech bubble popping in: a small hollow pop with a click."""
    t = clock(0.12)
    pop = np.sin(2 * math.pi * slide(900.0, 300.0, 0.12, 0.5) * t) * np.exp(-t / 0.03)
    click = band(hiss(0.12, 12), 1200, 6000) * np.exp(-t / 0.006)
    return shaped(pop * 0.7 + click * 0.4, 0.001, 0.12, 0.03)


def bubble_soft():
    """A rounder, slower bubble: something said quietly."""
    t = clock(0.2)
    return shaped(np.sin(2 * math.pi * slide(700.0, 260.0, 0.2, 0.7) * t) * np.exp(-t / 0.06),
                  0.002, 0.2, 0.06) * 0.7


def bubble_bold():
    """A big, punchy bubble: a low pop and a snap."""
    t = clock(0.16)
    pop = np.sin(2 * math.pi * slide(500.0, 120.0, 0.16, 0.4) * t) * np.exp(-t / 0.05)
    snap = band(hiss(0.16, 13), 800, 7000) * np.exp(-t / 0.01)
    return shaped(pop + 0.5 * snap, 0.001, 0.16, 0.05)


def pillow_flop():
    """Blue flops back into the pillow: a soft, heavy pat."""
    return low(thud(0.32, 90.0, drop=0.5, click=0.08), 700) * 0.9


def cloth_rustle(seconds=0.35, seed=4):
    """Flippers crossing: a short rustle of cloth."""
    t = clock(seconds)
    air = band(hiss(seconds, seed), 800, 5000) * (0.4 + 0.6 * np.sin(2 * math.pi * 13 * t) ** 2)
    return shaped(air, 0.01, seconds, 0.12) * 0.35


def foot_tap():
    """A comedic soft tap of an orange foot."""
    t = clock(0.12)
    tap = thud(0.12, 160.0, drop=0.6, click=0.4)
    tick = band(hiss(0.12, 3), 1500, 5000) * np.exp(-t / 0.01)
    return tap * 0.7 + tick * 0.3


def snore(seconds=0.9, down=1.0):
    """A warm, comic cartoon snore: a rasping breath in, and a sigh out."""
    t = clock(seconds)
    u = t / seconds
    breath = np.sin(math.pi * np.clip(u, 0, 1)) ** 1.6
    rasp = band(hiss(seconds, 6), 180, 1400) * breath
    voice = tone(slide(120.0 * down, 70.0 * down, seconds, 0.7), seconds) * breath ** 2 * 0.5
    return shaped(low(rasp * 0.5 + voice, 900), 0.05, seconds, 0.25)


def whisper_shh(seconds=0.7, seed=9):
    """A hushed, airy whisper: breath shaped into a long shh."""
    t = clock(seconds)
    air = band(hiss(seconds, seed), 1300, 5200) * (0.45 + 0.55 * np.sin(2 * math.pi * 2.6 * t) ** 2)
    return shaped(swell(air, [(0, 0.0), (0.03, 1.0), (seconds * 0.55, 0.45), (seconds, 0.0)]),
                  0.01, seconds, 0.12) * 0.45


def boing(seconds=0.6):
    """A cartoon spring: a pitch that wobbles as it springs up and settles."""
    t = clock(seconds)
    wobble = 1 + 0.5 * np.exp(-t * 8) + 0.4 * np.sin(2 * math.pi * 11 * t) * np.exp(-t * 2.4)
    spring = tone(185.0 * wobble, seconds, "triangle", top=5200) * np.exp(-t / 0.28)
    spring += 0.4 * tone(370.0 * wobble, seconds) * np.exp(-t / 0.18)
    return shaped(spring, 0.002, seconds, 0.1) * 0.55


def sparkle_chimes(seconds=1.0):
    """Glittering high sparkles: little bells, rising."""
    notes = ("C7", "E7", "G7", "C8", "E8")
    played = chorus([(note(n), 0.5) for n in notes], lambda p, s_: bell(p, s_, bright=0.9), gap=0.06)
    return room(played, 1.4, wet=0.4, dark=10000) * 0.45


def chime(pitch="C6", seconds=1.2):
    """One soft, high chime: a shimmer in the cloud."""
    return bell(note(pitch), seconds, bright=0.3) * 0.55


def sneak():
    """A sneaky rising pluck, as a face gives itself away."""
    played = chorus([(note("A4"), 0.12), (note("C#5"), 0.12), (note("E5"), 0.18)],
                    lambda p, s_: pluck(p, s_, bright=0.6), gap=0.07)
    return room(played, 0.8, wet=0.3) * 0.5
