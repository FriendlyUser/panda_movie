"""S077 rope_step - stub generated from the act file; real performance to be authored in its sequence pass.

Act file: act4_the_climb_and_the_choice.md. Set tag rope_bridge (set module spiral_bridge), palette sepia, bone, amber. Transition: ['cut', None, 'S078'].
"""

FRAMES = 240
SET = "spiral_bridge"
CUES = {"first_step": 1.000, "bridge_tilts": 2.500, "rope_taut": 4.750, "fiber_pings": 6.000}
STILLS = (1.00, 2.50, 4.75, 6.00,)


def camera(t):
    """Placeholder camera (stub pass): a plain wide view of the set middle. The act
    file's Framing/Camera prose replaces this in the sequence pass.
    """
    return dict(at=(0.0, -8.0, 2.0), look=(0.0, 0.0, 1.0), lens=35.0)

