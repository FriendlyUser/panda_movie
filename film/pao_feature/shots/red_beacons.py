"""S094 red_beacons - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag loft (set module loft), palette red, green, gold, black. Transition: ['cut', None, 'S095'].
"""

FRAMES = 270
SET = "loft"
CUES = {"beacons_pulse": 1.000, "alarm_two_tone": 3.000, "mist_rips": 6.000, "pao_crouches": 9.000}
STILLS = (1.00, 3.00, 6.00, 9.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

