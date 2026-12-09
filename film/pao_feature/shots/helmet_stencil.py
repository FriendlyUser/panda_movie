"""S043 helmet_stencil - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act2_sanctuary_and_farewell.md. Set tag loft (set module airlock), palette warm_cream, cyan, black. Transition: ['dissolve', 0.33, 'S044'].
"""

FRAMES = 300
SET = "airlock"
CUES = {"stencil_dabs": 1.250, "letters_complete": 3.750, "tab_fixed": 5.250, "bracket_clamps": 12.000}
STILLS = (1.25, 3.75, 5.25, 12.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

