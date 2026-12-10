"""The Ark cabin (Act I, Sequence 1.3): harness seats in a row, the porthole with Earth
shrinking beyond it, the floating leaf is per-shot dressing.

    ark_cabin.sculta   the cabin shell, the five seats, porthole ring and glass, harness rail, console

Interior light: one warm working lamp overhead, a cool kiss of Earthlight through the porthole.
"""
from kit import sets

from .. import world


def build(stage):
    cabin = stage.bring(sets.made("pao_feature/sets/ark_cabin.sculta"), name="ark_cabin")
    stage.paint("cabin_wall", "#8f8672", rough=0.9)
    stage.mottle("cabin_wall", "#776f5c", scale=2.0, detail=5, bump=0.1, sharp=0.4)
    stage.paint("cabin_seat", "#566774", rough=0.8)
    stage.paint("cabin_steel", "#6d737c", rough=0.45, metal=0.8)
    stage.glass("cabin_glass", "#cfe6ff", kind="thin")
    stage.paint("cabin_strap", "#b86b2e", rough=0.8)
    stage.paint("cabin_pad", "#706a5c", rough=0.95)
    stage.glow("cabin_screen", "#33ccff", 1.2, lights=False)  # countdown screen; shots pulse it
    stage.sky("#05070c", 0.3)
    stage.lamp(at=(1.2, -1.2, 3.1), strength=95, colour="#ffd9a8")  # off-axis: no specular orb in the porthole
    stage.lamp(at=(1.4, 1.2, 2.4), strength=32, colour="#bcd2ff")
    stage.bloom(0.25)
    return cabin


VIEWS = {
    "seats": dict(at=(0, -3.4, 1.7), look=(0, 1.6, 1.3), lens=32, pao=dict(at=(0.0, 0.6, 0.0), heading=180.0)),
    "porthole": dict(at=(1.8, -1.5, 2.0), look=(0.0, 2.1, 2.05), lens=45),
}
