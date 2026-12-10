"""The five Keepers (Acts I-II): rigid Sculta rigs, driven from a shot's tick().

Only Pao uses the Panda rig (STORY.md, Characters). The Keepers are Sculta character
props (props/keeper_<name>.sculta), brought in once by a shot's dress() and posed every
frame by tick(): bold silhouettes, head turns about a neck pivot, whole-body lean and
bob. Pao stays the sole soft-rigged expressive lead beside them.

    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=(1.2, 0.4, 0.0), heading=-25)          # in dress(), or first tick
    # in tick(stage, t):
    pebble.tick(t, head_yaw=20 * sin(...), lean=3, bob=0.02)

Everything is a function of t: place() recomputes every matrix from the stored base
matrices, so frames may be rendered in any order.
"""
import math

from kit import sets

from .props import _named

HEAD_PIVOT = {                      # where each rig's head turns, in its own coordinates (metres)
    "twiga": (0.0, -0.78, 3.32),
    "frankie": (0.0, 0.0, 1.95),
    "kibo": (0.0, -0.05, 1.42),
    "ember": (0.0, 0.0, 1.02),
    "pebble": (0.0, 0.0, 0.92),
}
RIGS = tuple(HEAD_PIVOT)


class Keeper:
    """One Keeper on the stage: its parts, their base matrices, and its current pose."""

    def __init__(self, stage, name):
        from mathutils import Vector

        self.name = name
        self.things = _named(stage.bring(sets.made("pao_feature/props/keeper_%s.sculta" % name)))
        self.base = {key: thing.matrix_world.copy() for key, thing in self.things.items()}
        self.pivot = Vector(HEAD_PIVOT[name])
        self.at, self.heading, self.head_yaw, self.lean, self.bob = (0.0, 0.0, 0.0), 0.0, 0.0, 0.0, 0.0
        self.place()

    def place(self, at=None, heading=None, head_yaw=None, lean=None, bob=None, arm_swing=0.0, neck_fold=0.0):
        """Put the rig at `at` (metres, z up), facing `heading` degrees (0 towards -y, as
        Pao's), with its head turned `head_yaw` degrees in its own frame, leaning `lean`
        degrees forwards, and bobbing `bob` metres. Unnamed values keep their last ones."""
        from mathutils import Matrix, Vector

        if at is not None:
            self.at = tuple(at)
        if heading is not None:
            self.heading = heading
        if head_yaw is not None:
            self.head_yaw = head_yaw
        if lean is not None:
            self.lean = lean
        if bob is not None:
            self.bob = bob
        root = (Matrix.Translation(Vector(self.at) + Vector((0.0, 0.0, self.bob)))
                @ Matrix.Rotation(math.radians(self.heading), 4, "Z")
                @ Matrix.Rotation(math.radians(self.lean), 4, "X"))
        head_spin = (Matrix.Translation(self.pivot)
                     @ Matrix.Rotation(math.radians(self.head_yaw), 4, "Z")
                     @ Matrix.Translation(-self.pivot))
        fold_spin = (Matrix.Translation(self.pivot)
                     @ Matrix.Rotation(math.radians(neck_fold), 4, "X")
                     @ Matrix.Translation(-self.pivot))
        arm_pivots = {
            "frankie": {"arm_r": (0.64, -0.05, 1.72), "arm_l": (-0.64, -0.05, 1.72), "wrench": (0.64, -0.05, 1.72), "brush": (-0.64, -0.05, 1.72)},
            "kibo": {"arm_r": (0.37, -0.03, 1.28), "arm_l": (-0.37, -0.03, 1.28)},
            "ember": {"arm_r": (0.44, -0.04, 0.90), "arm_l": (-0.44, -0.04, 0.90)},
            "pebble": {"flip_r": (0.39, 0.02, 0.88), "flip_l": (-0.39, 0.02, 0.88), "tweezers": (0.39, 0.02, 0.88), "crayon": (-0.39, 0.02, 0.88)},
            "twiga": {"arm_r": (0.44, -0.12, 2.30), "arm_l": (-0.44, -0.12, 2.30)},
        }.get(self.name, {})
        for key, thing in self.things.items():
            head_group = key in ("head", "face", "beak", "eyes", "eye_l", "eye_r", "ossicones", "ears", "neck_upper", "bolts", "flame_core", "flame_tip")
            m = head_spin @ fold_spin @ self.base[key] if head_group else self.base[key]
            piv = arm_pivots.get(key)
            if piv is not None and arm_swing:
                pv = Vector(piv)
                m = (Matrix.Translation(pv) @ Matrix.Rotation(math.radians(arm_swing), 4, "X")
                     @ Matrix.Translation(-pv) @ m)
            thing.matrix_world = root @ m
        return self

    def tick(self, t, head_yaw=0.0, lean=0.0, bob=0.0, breath=2.0, arm_swing=0.0, neck_fold=0.0):
        """Pose for time t: breathing bob (absolute, frame-order independent), head turn,
        lean, optional rigid arm swing (degrees about shoulder pivots) and Twiga neck fold."""
        return self.place(head_yaw=head_yaw, lean=lean,
                          bob=bob * math.sin(2 * math.pi * t / 3.4) if breath else bob,
                          arm_swing=arm_swing, neck_fold=neck_fold)


def bring(stage, name):
    """Bring a Keeper rig onto the stage (in a shot's dress()); pose it with place()/tick()."""
    return Keeper(stage, name)
