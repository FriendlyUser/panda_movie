"""The escape pod interior (Act V): the cabin with hatch, twin cradle, the counter that
rolls from 5,000 to YEAR 0, and the round window.

    escape_pod_interior.sculta   the shell, cradle with its two rings, counter and screen,
                                 hatch and wheel, window, the two seats

Light: warm cabin light, the counter's cyan screen glowing (Keeper cyan). Exterior and
orbital views are the Moon set dressed for vacuum (shots S119-S120).
"""
from kit import sets

from .. import world


def build(stage):
    pod = stage.bring(sets.made("pao_feature/sets/escape_pod_interior.sculta"), name="escape_pod")
    stage.paint("pod_wall", "#80838a", rough=0.5, metal=0.5)
    stage.paint("pod_steel", "#61656d", rough=0.4, metal=0.85)
    stage.paint("pod_seat", "#525a66", rough=0.8)
    stage.glass("pod_glass", "#cfe6ff", kind="thin")
    stage.glow("pod_screen", world.CYAN, 1.4, lights=False)
    stage.sky("#020308", 0.08)
    stage.lamp(at=(0, -1.0, 2.5), strength=38, colour="#ffe2b8")
    stage.lamp(at=(0, 1.2, 1.8), strength=9, colour=world.CYAN)
    stage.bloom(0.35)
    return pod


VIEWS = {
    "cabin": dict(at=(0, -4.2, 1.7), look=(0, 1.2, 1.3), lens=32, pao=dict(at=(0.4, -0.5, 0.0), heading=180.0)),
    "cradle": dict(at=(1.6, -1.8, 1.6), look=(0.0, 0.9, 0.9), lens=45),
}
