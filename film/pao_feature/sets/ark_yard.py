"""The Ark yard (Act I): the Project Sanctuary launch complex: pad, the Ark rocket, the
gantry, the capsule rack, tanks and crates.

    ark_yard.sculta   pad and ground, the rocket (one hull for S009-S024), gantry tower and arm,
                      the rack of seed capsules, tanks, crates

Afternoon dust light: the pale Moon hangs in the haze (shots dress the sky), the sun is the
film's SUNLIGHT. Plumes, dust and the crawler are per-shot dressing and tick work.
"""
from kit import sets

from .. import world


def build(stage):
    yard = stage.bring(sets.made("pao_feature/sets/ark_yard.sculta"), name="ark_yard")
    stage.paint("yard_concrete", "#74756f", rough=0.95)
    stage.mottle("yard_concrete", "#5f5e58", scale=2.0, detail=5, bump=0.12, sharp=0.4)
    stage.paint("yard_dirt", "#8a7a5c", rough=1.0)
    stage.paint("rocket_white", "#d2d3d5", rough=0.4, metal=0.35)
    stage.paint("gantry_steel", "#666d78", rough=0.5, metal=0.8)
    stage.paint("yard_dark", "#292a2d", rough=0.6, metal=0.4)
    stage.paint("rack_capsule", "#4a7d55", rough=0.55)  # muted glass green; shots glow the centre capsule only
    stage.paint("yard_crate", "#7a5c3d", rough=0.9)
    stage.sky("#cba671", 1.0)
    stage.sun(at=(0.0, 0.0, 0.0) if False else (-0.55, -0.35, 0.75), strength=3.4, colour=world.SUNLIGHT, soft=1.2, name="YardSun")
    stage.lamp(at=(-10, -9, 15), strength=2400, colour=world.SUNLIGHT)
    stage.air("#bd925f", start=14.0, depth=55.0, thick=0.4)
    stage.bloom(0.3)
    return yard


VIEWS = {
    "pad": dict(at=(14, -16, 4.0), look=(4, 2, 4.0), lens=28),
    "gantry": dict(at=(-6, -4, 3.0), look=(4, 6, 9.0), lens=35, pao=dict(at=(0.0, 0.0, 0.5), heading=40.0)),
    "rack": dict(at=(-7, -3.5, 2.2), look=(-7, 6, 1.8), lens=40),
}
