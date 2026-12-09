"""S071 sensor_pad_awakens - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act3_awakening_and_ruin.md. Set tag grove (set module dome), palette cyan, ash, slate, gold. Transition: ['cut', None, 'S072'].
"""

FRAMES = 360
SET = "dome"
CUES = {"sensor_tick": 4.500, "electric_pulse": 6.000, "lantern_blink_one": 9.750, "lantern_blink_two": 11.000, "lantern_holds": 13.250}
STILLS = (4.50, 6.00, 9.75, 11.00, 13.25,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

