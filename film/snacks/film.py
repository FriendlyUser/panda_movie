"""Free Snacks: a four-panel penguin comic, animated at 24 fps.

Two penguins, one bag of snacks, and the oldest trick in the book.
"""
TITLE = "Free Snacks"
SECONDS = 12.5
SIZE = (1920, 1080)
SHOTS = ("ask", "fake_sleep", "whisper", "where")
TRANSITIONS = [dict(between=("ask", "fake_sleep"), kind="dissolve", duration=0.25), dict(between=("fake_sleep", "whisper"), kind="dissolve", duration=0.33)]
FADES = (0.0, 0.25)
GRAIN = 0
VIGNETTE = 0
THUMBNAIL = dict(shot="where", t=2.2)
