"""S101 visor_readout_breath - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act5_airlock_leap_and_home.md. Set tag airlock_mouth (set module airlock), palette cyan, green, frost, black. Transition: ['cut', None, 'S102'].
"""

FRAMES = 390
SET = "airlock"
CUES = {"visor_readout_wakes": 2.500, "oxygen_hiss": 5.000, "wind_lowpass_muffle": 7.500, "heartbeat_fast_15": 10.000}
STILLS = (2.50, 5.00, 7.50, 10.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

