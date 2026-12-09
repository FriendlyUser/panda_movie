"""S047 lights_out - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag vault (set module vault), palette black, gold, ash. Transition: ['dissolve', 0.75, 'S048'].
"""

FRAMES = 360
SET = "vault"
CUES = {"door_pulled": 1.250, "wheel_locked": 5.000, "first_lamp_off": 9.000, "standby_spark": 14.500}
STILLS = (1.25, 5.00, 9.00, 14.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

