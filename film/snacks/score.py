"""The sound of Free Snacks: its music and its noises, laid on the film where its shots say.

Nothing is recorded: every sound is made by code (sounds.py, from the kit's instruments in
kit/sound.py). Each is laid at a beat: a named moment of a shot (a cue in its CUES), so that
the sound follows the picture when a shot is moved or timed anew.

At 96 beats a minute the film is twenty beats long. The marimba asks the question over a
light bass; the answer is a dry pizzicato shrug, two foot taps and a cartoon snore; the
whisper comes in on a cloud of celesta and harp; and the last shot runs up the scale into a
C9 stinger as Blue finds out.
"""
from kit.sound import Mix, note, pad, room, thud

from . import sounds as s

MASTER = dict(peak=0.89, drive=1.35, fade_in=0.02, fade_out=0.2)

BEAT = 15 / 24                                   # 96 beats a minute


def score(film):
    """The film's sound, as a Mix as long as the film."""
    def at(shot, cue, plus=0.0):
        return film.at(shot, cue) + plus

    mix = Mix(film.seconds)

    # ---- S01 ask: a playful marimba tune, and light bass under it
    start = at("ask", "bounce_in")
    melody = ("C5", "E5", "G5", "A5", "G5", "E5", "C5", "D5", "E5", "G5", "C6", "G5")
    for k, name in enumerate(melody):
        mix.lay(s.marimba(note(name)), start + k * BEAT / 2, 0.34,
                pan=-0.25 + 0.4 * (k % 2), name="marimba")
    for k, name in enumerate(("C2", "G2", "A2", "G2", "C2", "E2")):
        mix.lay(s.bass(note(name)), start + k * BEAT, 0.26, name="bass")
    mix.lay(s.chirp_ask(), at("ask", "bounce_in", 0.08), 0.35, pan=-0.2, name="Pink's chirp")
    mix.lay(s.chirp_ask(), at("ask", "chirp2"), 0.32, pan=-0.2, name="Pink's chirp again")
    mix.lay(s.bubble_pop(), at("ask", "bubble"), 0.5, pan=-0.1, name="the bubble")
    mix.lay(s.chime("E6", 0.9), at("ask", "blink"), 0.18, pan=-0.3, name="a blink")
    mix.lay(s.pizz(note("G2"), 0.2), at("ask", "glance"), 0.22, pan=0.4, name="Blue's glance")

    # ---- S02 fake_sleep: dry pizzicato ticks, taps and a cartoon snore
    mix.lay(s.cloth_rustle(), at("fake_sleep", "cross"), 0.5, pan=-0.2, name="flippers crossing")
    mix.lay(s.pillow_flop(), at("fake_sleep", "shut"), 0.6, pan=0.3, name="Blue flops back")
    for k, name in enumerate(("C2", "B1", "A1", "G1", "C2")):
        mix.lay(s.pizz(note(name), 0.18), at("fake_sleep", "cross") + k * BEAT, 0.30,
                pan=0.15, name="a dry tick")
    for k in range(5):
        mix.lay(s.marimba(note("C4"), 0.12, soft=0.5), at("fake_sleep", "cross") + (k + 0.5) * BEAT,
                0.10, pan=-0.35, name="wood")
    mix.lay(s.foot_tap(), at("fake_sleep", "tap1"), 0.55, pan=-0.15, name="a foot tap")
    mix.lay(s.foot_tap(), at("fake_sleep", "tap2"), 0.55, pan=-0.15, name="a foot tap")
    mix.lay(s.snore(), at("fake_sleep", "snore1"), 0.42, pan=0.3, name="a snore")
    mix.lay(s.snore(down=0.85), at("fake_sleep", "snore2"), 0.42, pan=0.3, name="and another")

    # ---- S03 whisper: a dream of celesta and harp, and the shh
    length = film.shot("whisper").seconds
    mix.lay(pad([note("C4"), note("E4"), note("G4"), note("B4")], length, attack=0.5, release=0.8),
            at("whisper", "cloud"), 0.30, name="a warm cloud")
    for k, name in enumerate(("C5", "E5", "G5", "B5", "C6")):
        mix.lay(room(s.harp(note(name)), 1.3, wet=0.3), at("whisper", "cloud") + 0.25 + k * 0.42,
                0.20, pan=-0.3 + 0.15 * k, name="harp")
    mix.lay(s.whisper_shh(), at("whisper", "whisper"), 0.5, pan=-0.15, name="the whisper")
    mix.lay(s.bubble_soft(), at("whisper", "bubble"), 0.45, pan=-0.1, name="the dotted bubble")
    mix.lay(s.chime("B6", 1.2), at("whisper", "bubble", 0.05), 0.20, pan=-0.2, name="a shimmer")
    mix.lay(s.sneak(), at("whisper", "twitch"), 0.45, pan=0.25, name="Blue gives himself away")
    mix.lay(s.chime("E7", 1.0), at("whisper", "twitch", 0.12), 0.16, pan=0.3, name="a tiny sparkle")

    # ---- S04 where: the boing, the run up the scale, and the C9 stinger
    mix.lay(s.boing(), at("where", "boing"), 0.6, name="BOING")
    mix.lay(thud(0.35, 70.0, drop=0.5, click=0.2), at("where", "boing"), 0.5, name="the launch")
    mix.lay(s.cloth_rustle(0.3, seed=8), at("where", "boing"), 0.35, pan=0.3, name="the air")
    run = ("C5", "D5", "E5", "G5", "A5", "B5", "C6", "D6")
    for k, name in enumerate(run):
        mix.lay(s.marimba(note(name), 0.3), at("where", "sparkle") + k * 0.075, 0.26,
                pan=-0.2 + 0.3 * k / len(run), name="the run")
    mix.lay(s.bubble_bold(), at("where", "bubble"), 0.6, pan=0.1, name="WHERE?")
    mix.lay(s.sparkle_chimes(), at("where", "sparkle"), 0.4, pan=0.25, name="sparkles")
    # the stinger: C9, a dominant chord that has nowhere left to go but the end
    lasts = film.seconds - at("where", "chord") + 0.1
    mix.lay(pad([note("C3"), note("E3"), note("G3"), note("Bb3"), note("D4")], lasts,
                attack=0.02, release=0.4, warm=2600.0, seed=3), at("where", "chord"), 0.34, name="C9")
    mix.lay(s.celesta(note("C6"), 1.6, soft=1.0), at("where", "chord"), 0.32, pan=0.1, name="the sting")
    mix.lay(s.bass(note("C2"), 1.4), at("where", "chord"), 0.4, name="the floor")
    mix.lay(s.marimba(note("C4"), 0.6), at("where", "chord"), 0.25, pan=-0.2, name="and down")
    return mix
