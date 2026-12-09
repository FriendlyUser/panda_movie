"""S042 last_seed - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag loft (set module loft), palette green, cyan, amber. Transition: ['dissolve', 0.33, 'S043'].
"""

FRAMES = 300
SET = "loft"
CUES = {"rack_dark": 1.000, "seed_lifted": 4.500, "lid_sealed": 8.500, "readout_5000": 12.000}
STILLS = (1.00, 4.50, 8.50, 12.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

