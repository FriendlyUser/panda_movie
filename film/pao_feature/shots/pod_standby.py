"""S045 pod_standby - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag moon (set module moon), palette gold, starlight, ash. Transition: ['dissolve', 0.75, 'S046'].
"""

FRAMES = 390
SET = "moon"
CUES = {"hatch_opens": 3.500, "standby_prop": 5.000, "beacon_set": 8.750, "salute": 12.500, "heartbeat_blink": 15.000}
STILLS = (3.50, 5.00, 8.75, 12.50, 15.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

