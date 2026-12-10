"""The spiral ramp and the rope bridge (Acts II and IV): the ramp turning up round the
great tree's trunk to the loft door, the rope bridge with its rotten planks.

    spiral_bridge.sculta   the bridge, its posts and ropes, the trunk foot and first steps
    dome_ramp.sculta       the full spiral ramp round the trunk (the dome set's own file)

Default light is the dead era's (Acts III-IV): slate air, Earthlight fill. Lush-era shots
(Act II) re-light it in dress(), as the dome set is dressed lush there.
"""
from kit import sets

from .. import world


def build(stage):
    bridge = stage.bring(sets.made("pao_feature/sets/spiral_bridge.sculta"), name="spiral_bridge")
    ramp = stage.bring(sets.made("pao_feature/sets/dome_ramp.sculta"), name="spiral_ramp", at=(0.0, 3.5, 0.0))
    stage.paint("bridge_bark", "#5b4a3c", rough=1.0)
    stage.paint("bridge_plank", "#6b5440", rough=1.0)
    stage.paint("bridge_rope", "#857052", rough=1.0)
    stage.paint("bridge_rock", "#666462", rough=1.0)
    stage.sky("#2c3040", 0.45)
    stage.lamp(at=(0, -8, 12), strength=700, colour=world.EARTHLIGHT)
    stage.air("#3e3c4c", start=8.0, depth=100.0, thick=0.5)
    stage.bloom(0.25)
    return bridge


VIEWS = {
    "bridge": dict(at=(0, -10, 4.5), look=(0, 0.5, 3.0), lens=32),
    "high": dict(at=(7, -6, 14.0), look=(0, 3.5, 8.0), lens=35),
}
