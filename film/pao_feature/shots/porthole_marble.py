"""S022 porthole_marble - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag ark_cabin_porthole (set module ark_cabin), palette earth_blue, black, starlight, warm_cream. Transition: ['dissolve', 0.75, 'S023'].
"""

FRAMES = 480
SET = "ark_cabin"
CUES = {"porthole_earth": 0.000, "twiga_bends": 4.000, "crayon_circle": 11.000, "paw_through": 14.000}
STILLS = (0.00, 4.00, 11.00, 14.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

