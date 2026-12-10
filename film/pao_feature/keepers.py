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

HEAD_GROUP = ("head", "face", "beak", "eyes", "eye_l", "eye_r", "ossicones", "ears",
              "neck_upper", "bolts", "flame_core", "flame_tip")
# Twiga's neck chain (metres, rig-local): segment pivots low->high, fold weights sum to 1.
NECK_CHAIN = {"twiga": (((0.0, -0.22, 2.72), 0.75), ((0.0, -0.50, 3.05), 0.18),
                        ((0.0, -0.78, 3.32), 0.07))}
NECK_KEYS = ("neck1", "neck2", "neck3")


class Keeper:
    """One Keeper on the stage: its parts, their base matrices, and its current pose."""

    def __init__(self, stage, name):
        from mathutils import Vector

        self.name = name
        raw = stage.bring(sets.made("pao_feature/props/keeper_%s.sculta" % name))
        # Flatten: unparent every part (keep ALL instances incl. .001 duplicates - dropping
        # instanced parts via _named left e.g. Twiga's spots behind at the origin) and keep
        # their world matrices as base, so place() transforms each part exactly once.
        self.things = {}
        for thing in raw.values():
            mw = thing.matrix_world.copy()
            thing.parent = None
            thing.matrix_world = mw
            if thing.name:
                self.things[thing.name] = thing
        self.base = {key: thing.matrix_world.copy() for key, thing in self.things.items()}
        self.pivot = Vector(HEAD_PIVOT[name])
        self.at, self.heading, self.head_yaw, self.lean, self.bob = (0.0, 0.0, 0.0), 0.0, 0.0, 0.0, 0.0
        self.place()

    def place(self, at=None, heading=None, head_yaw=None, lean=None, bob=None, arm_swing=0.0,
              arm_r_swing=None, arm_l_swing=None, neck_fold=0.0):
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
        # Chained neck fold (Twiga): cumulative X rotations at rising pivots, so the whole
        # neck curls down segment by segment instead of the head tipping on a vertical neck.
        def _spin(piv, deg):
            pv = Vector(piv)
            return Matrix.Translation(pv) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation(-pv)
        chain = NECK_CHAIN.get(self.name, ())
        # FK order: S1 @ S2 @ S3 (each segment rotates about its pivot AS MOVED by the
        # lower segments) - prefix products give each segment's transform.
        fold_spins = []
        _acc = Matrix.Identity(4)
        for _piv, _w in chain:
            _acc = _acc @ _spin(_piv, neck_fold * _w)
            fold_spins.append(_acc.copy())
        fold_spin = fold_spins[-1] if fold_spins else (Matrix.Translation(self.pivot)
                     @ Matrix.Rotation(math.radians(neck_fold), 4, "X")
                     @ Matrix.Translation(-self.pivot))
        arm_pivots = {
            "frankie": {"arm_r": (0.64, -0.05, 1.72), "arm_l": (-0.64, -0.05, 1.72), "wrench": (0.64, -0.05, 1.72), "brush": (-0.64, -0.05, 1.72)},
            "kibo": {"arm_r": (0.37, -0.03, 1.28), "arm_l": (-0.37, -0.03, 1.28)},
            "ember": {"arm_r": (0.44, -0.04, 0.90), "arm_l": (-0.44, -0.04, 0.90)},
            "pebble": {"flip_r": (0.39, 0.02, 0.88), "flip_l": (-0.39, 0.02, 0.88), "tweezers": (0.39, 0.02, 0.88), "crayon": (-0.39, 0.02, 0.88)},
            "twiga": {"arm_r": (0.44, -0.12, 2.30), "arm_l": (-0.44, -0.12, 2.30)},
        }.get(self.name, {})
        eff_r = arm_swing if arm_r_swing is None else arm_r_swing
        eff_l = arm_swing if arm_l_swing is None else arm_l_swing
        for key, thing in self.things.items():
            base_key = key.split(".")[0]
            head_group = base_key in HEAD_GROUP
            if head_group:
                m = fold_spin @ head_spin @ self.base[key]  # yaw about the folded pivot, not the raw one
            elif base_key in NECK_KEYS and chain:
                m = fold_spins[NECK_KEYS.index(base_key)] @ self.base[key]
            else:
                m = self.base[key]
            piv = arm_pivots.get(key) or arm_pivots.get(base_key)
            side_swing = eff_r if (piv is not None and piv[0] > 0) else (eff_l if piv is not None else 0.0)
            if piv is not None and side_swing:
                pv = Vector(piv)
                m = _spin(piv, -side_swing) @ m  # hanging limbs swing forward (-Y), not back
            thing.matrix_world = root @ m
        return self

    def tick(self, t, head_yaw=0.0, lean=0.0, bob=0.0, breath=2.0, arm_swing=0.0,
             arm_r_swing=None, arm_l_swing=None, neck_fold=0.0):
        """Pose for time t: breathing bob (absolute, frame-order independent), head turn,
        lean, optional rigid arm swings (degrees about shoulder pivots; arm_swing drives
        both, arm_r_swing/arm_l_swing override per side) and Twiga's chained neck fold."""
        return self.place(head_yaw=head_yaw, lean=lean,
                          bob=bob * math.sin(2 * math.pi * t / 3.4) if breath else bob,
                          arm_swing=arm_swing, arm_r_swing=arm_r_swing, arm_l_swing=arm_l_swing,
                          neck_fold=neck_fold)


def bring(stage, name):
    """Bring a Keeper rig onto the stage (in a shot's dress()); pose it with place()/tick()."""
    return Keeper(stage, name)
