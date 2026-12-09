"""S112 heartbeat_sync_nod - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag moon_crown_rim (set module moon), palette green, gold, earth_blue, black. Transition: ['dissolve', 1.0, 'S113'].
"""

FRAMES = 270
SET = "moon"
CUES = {"beacon_ping_close": 2.500, "heartbeat_locks_30": 3.000, "resolute_nod": 4.500, "crouch_spring": 8.750}
STILLS = (2.50, 3.00, 4.50, 8.75,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

