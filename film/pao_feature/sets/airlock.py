"""Airlock 00 (Acts II, IV-V): the two-stage chamber five metres under the crown hatch,
the eight-blade iris, the yellow button, the DOME AIR gauge, the helmet bracket, the locker.

    airlock.sculta   chamber, iris ring and blades, steps, locker, bracket, button post and
                     button, gauge, the plan board on the locker

Light: cold work light; the button's gold is the one warm note (Keeper gold, lit from S071
in the dome era). The iris blades are separate objects so a shot can turn them in tick().
"""
from kit import sets

from .. import world


def build(stage):
    lock = stage.bring(sets.made("pao_feature/sets/airlock.sculta"), name="airlock")
    stage.paint("airlock_wall", "#6d737c", rough=0.5, metal=0.6)
    stage.mottle("airlock_wall", "#585c62", scale=1.5, detail=5, bump=0.08, sharp=0.4)
    stage.paint("airlock_steel", "#5a5f66", rough=0.4, metal=0.85)
    stage.paint("airlock_dark", "#26282c", rough=0.6, metal=0.4)
    stage.paint("airlock_button", "#ffbf26", rough=0.35)
    stage.glow("airlock_button", world.GOLD, 1.2, lights=False)
    stage.paint("airlock_gauge", "#e0e1dc", rough=0.3)
    stage.sky("#04060a", 0.12)
    stage.lamp(at=(0, -1.5, 3.2), strength=55, colour="#e8f0ff")
    stage.lamp(at=(-1.8, 0.8, 2.4), strength=10, colour=world.CYAN)
    stage.bloom(0.35)
    return lock


VIEWS = {
    "chamber": dict(at=(0, -4.6, 1.9), look=(0, 1.6, 1.8), lens=35, pao=dict(at=(0.0, -0.6, 0.0), heading=180.0)),
    "iris": dict(at=(1.2, -1.2, 2.0), look=(0.0, 1.85, 1.9), lens=50),
}
