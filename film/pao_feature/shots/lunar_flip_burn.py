"""S023 lunar_flip_burn - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag moon_approach (set module moon), palette bone, starlight, cyan, black. Transition: ['dissolve', 0.5, 'S024'].
"""

FRAMES = 420
SET = "moon"
CUES = {"moon_fill": 0.000, "flip_jets": 3.000, "brake_burn": 6.250, "beacons_on": 13.000}
STILLS = (0.00, 3.00, 6.25, 13.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

