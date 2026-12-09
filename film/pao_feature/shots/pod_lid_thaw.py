"""S050 pod_lid_thaw - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act3_awakening_and_ruin.md. Set tag vault (set module vault), palette frost, cyan, slate, black. Transition: ['cut', None, 'S051'].
"""

FRAMES = 330
SET = "vault"
CUES = {"lid_hiss": 0.250, "vapour_pour": 1.250, "yawn_string_glide": 5.750, "frosty_breath": 9.500, "rim_creak": 12.500}
STILLS = (0.25, 1.25, 5.75, 9.50, 12.50,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

