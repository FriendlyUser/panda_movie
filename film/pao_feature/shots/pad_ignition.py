"""S018 pad_ignition - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act1_earth_and_ark.md. Set tag launch_pad (set module ark_yard), palette gold, amber, slate, black. Transition: ['cut', None, 'S019'].
"""

FRAMES = 240
SET = "ark_yard"
CUES = {"ignition_spark": 2.000, "plume_roar": 4.000, "clamps_snap": 5.000, "ark_lifts": 7.000}
STILLS = (2.00, 4.00, 5.00, 7.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

