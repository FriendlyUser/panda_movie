"""The Earth valley (Act I): the last green valley under an ochre sky, quietly failing.

    earth_valley.sculta   the valley floor and green bowl, the stream, the ridge rocks, living bamboo

Warm era light: low sun through mist, ochre air. Mist planes, dust sheets and the skittering
leaf are dressed per shot (fx), not built here: the set is the valley itself.
"""
from kit import sets

from .. import world


def build(stage):
    valley = stage.bring(sets.made("pao_feature/sets/earth_valley.sculta"), name="earth_valley")
    stage.paint("valley_floor", "#6b5a43", rough=1.0)
    stage.mottle("valley_floor", "#57452f", scale=3.0, detail=5, bump=0.15, sharp=0.4)
    stage.paint("valley_green", "#3da355", rough=0.95)
    stage.paint("valley_bamboo", "#2e9e4f", rough=0.85)
    stage.paint("valley_rock", "#73716c", rough=1.0)
    stage.mottle("valley_rock", "#5d5a54", scale=1.5, detail=5, bump=0.3, sharp=0.5)
    stage.paint("valley_stream", "#5fa39b", rough=0.2)
    stage.sky("#caa26e", 1.0)
    stage.lamp(at=(-9, -7, 11), strength=2000, colour=world.SUNLIGHT)
    stage.air("#b98f5e", start=12.0, depth=45.0, thick=0.45)
    stage.bloom(0.3)
    return valley
