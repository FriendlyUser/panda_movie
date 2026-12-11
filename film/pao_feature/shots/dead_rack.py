"""Dead rack: lateral track along rows of blackened seed capsules in steel cradles; Pao lifts one hollow dead capsule, sets it back with dipping shoulders, nudges his empty Earth vial, dust mote ignored on his nose.

S083. Close 50mm track along the rack (own rack prop below the drawings),
tilting up to his face (loft set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 390
SET = "loft"
CUES = {"rack_revealed": 1.000, "empty_row": 4.000, "dust_puff": 7.500, "shoulders_dip": 12.000}
STILLS = (1.00, 4.00, 7.50, 12.00,)

PAO_AT = np.array([1.57, 0.15, 0.0])  # stepped west: muzzle clears the top shelf west edge (x=2.01)
RACK_X = 2.18


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = [(0.0, 0.0, radii[2])]
    for j in range(1, rings):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    verts.append((0.0, 0.0, -radii[2]))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        tris.append([0, 1 + (i + 1) % segs, 1 + i])
    for j in range(1, rings - 1):
        a0 = 1 + (j - 1) * segs
        b0 = 1 + j * segs
        for i in range(segs):
            ni = (i + 1) % segs
            tris.append([a0 + i, b0 + ni, b0 + i]); tris.append([a0 + i, a0 + ni, b0 + ni])
    lb = 1 + (rings - 2) * segs
    for i in range(segs):
        tris.append([bot, lb + i, lb + (i + 1) % segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Slow lateral track along the rack, then tilting up to his face."""
    f = t * 24.0
    track = fx.smooth(f, 0, 240)
    at = np.array([0.55, -2.0 + 2.6 * track, 1.02])
    up = fx.smooth(f, 240, 45)  # tilt-up COMPLETE by the f288 cue: front-3/4 sad face in frame
    at = at * (1.0 - up) + np.array([1.85, -0.95, 1.05]) * up + np.array([0.0, -0.9, 0.0]) * math.sin(up * math.pi)  # end WEST of shelf west edge (x<2.01): no slice across muzzle
    look0 = np.array([RACK_X, -1.3 + 2.5 * track, 0.66]) * 0.62 + (PAO_AT + np.array([0.0, 0.0, 0.75])) * 0.38
    look1 = PAO_AT + np.array([0.32, -0.15, 0.70])  # aimed at his bowed lips (socket-verified)
    look = look0 * (1.0 - up) + look1 * up
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    steel = stage.paint("s083_steelm", "#5a5e63", rough=0.55, metal=0.7)
    darkm = stage.paint("s083_deadm", "#23252a", rough=0.35)
    greym = stage.paint("s083_greym", "#6a6d72", rough=0.6)
    # steel rack: two uprights + three shelves along the wall below the drawings
    for sx in (RACK_X - 0.16, RACK_X + 0.16):
        _ball(stage, "s083_upright", (sx, -1.55, 0.45), (0.025, 0.025, 0.45), steel)
        _ball(stage, "s083_upright", (sx, 1.75, 0.45), (0.025, 0.025, 0.45), steel)
    for si, sz in enumerate((0.30, 0.52, 0.72)):
        _ball(stage, "s083_shelf%d" % si, (RACK_X, 0.1, sz), (0.17, 1.72, 0.018), steel)
    # rows of dead capsules in cradles; one empty socket top row
    ci = 0
    for si, sz in enumerate((0.30, 0.52, 0.72)):
        for k in range(9):
            yy = -1.35 + k * 0.30
            if si == 2 and k == 5:
                continue  # the empty socket
            _ball(stage, "s083_cap%d" % ci, (RACK_X, yy, sz + 0.048), (0.032, 0.032, 0.048), darkm if (k + si) % 3 else greym)  # slim glass bulbs, not eggs
            ci += 1
    # the loose dead capsule he lifts (ash-grey, hairline crack = pale stripe)
    lift = _ball(stage, "s083_liftcap", (RACK_X, 0.55, 0.79), (0.038, 0.038, 0.052), greym)  # seated cleanly on top shelf (surface 0.738)
    kept["liftcap"] = lift
    kept["lift_home"] = np.array([RACK_X, 0.55, 0.79])
    # the roller that trundles and stops
    roll = _ball(stage, "s083_rollcap", (RACK_X, -0.9, 0.578), (0.034, 0.034, 0.045), darkm)
    kept["rollcap"] = roll
    # his own empty Earth pocket vial, lying by the rack
    vial = _ball(stage, "s083_vial", (RACK_X - 0.05, -1.15, 0.57), (0.028, 0.075, 0.028), stage.paint("s083_vialm", "#7fb2c9", rough=0.2))  # slim, resting ON the middle shelf
    vial.rotation_euler = (0.0, 0.0, 0.4)
    kept["vial"] = vial
    kept["vial_home"] = np.array(vial.location)
    kept["dust"] = fx.burst(18, 84, (RACK_X - 0.2, 0.3, 0.85), speed=0.1, up=0.1, spread=(0.2, 1.4, 0.25), life=(2.0, 3.5), size=(0.02, 0.05))
    stage.lamp(at=(1.55, 0.5, 1.25), strength=50, colour="#ffd9a8", size=0.4, name="s083_key")  # key light on the lifted capsule in his palm
    kept["dust_mat"] = props._chalky(stage.paint("s083_dustm", "#a8a49a", rough=1.0), "#a8a49a", see=0.5, soft=True)
    # the ignored mote that settles on his nose at the end
    kept["nosemote"] = _ball(stage, "s083_nosemote", tuple(PAO_AT + np.array([0.3, 0.35, 1.12])), (0.022, 0.022, 0.014), kept["dust_mat"])
    kept["nosemote"].scale = (0.001, 0.001, 0.001)


def act(t):
    """Face at frame edge: paw hovers, lifts a dead capsule, sets it back, shoulders dip, leans on the rack, nudges the vial."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=83), at=tuple(PAO_AT), heading=88.0)  # facing the rack (+x); SE end camera sees his front 3/4
    hover = fx.smooth(f, 144, 30) * (1.0 - fx.smooth(f, 240, 30))
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(42, 55, 20, 22), hover)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * hover
    dip = fx.smooth(f, 240, 50)
    pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * dip
    pose["bow"] = pose.get("bow", 0.0) + 2.0 * dip  # pitch kept level so the sad face reads from the SE camera
    pose["head_nod"] = pose.get("head_nod", 0.0) + 2.0 * dip
    pose["head_yaw"] = -32.0 * dip  # face turns toward the SE camera at the dip (sign verified in still)
    if dip > 0.01:
        pose = moves.face(pose, "sad", 0.5 * dip)
    lean = fx.smooth(f, 312, 40)
    pose["bow"] = pose.get("bow", 0.0) + 8.0 * lean
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(18, 45, 15, 18), lean)  # nudges the empty vial toward the rack middle
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.85, swing=1.0 * math.sin(2 * math.pi * t / 4.6))
        loftset.capsule(stage, True)
        loftset.dust(stage, t)
    except Exception:
        pass
    # roller trundles along the top shelf and stops (f60-143)
    ru = fx.smooth(f, 60, 80)
    kept["rollcap"].location = (RACK_X - 0.05, -0.9 + 0.42 * ru, 0.578)
    kept["rollcap"].rotation_euler = (ru * 3.0, 0.0, 0.0)
    # lifted dead capsule: rack -> his paw -> back to the cradle
    lift = kept["liftcap"]
    home = kept["lift_home"]
    up = fx.smooth(f, 165, 35) * (1.0 - fx.smooth(f, 240, 35))
    if up > 0.001:
        try:
            palm = np.array(stage.socket("palm_r").translation, float)
        except Exception:
            palm = PAO_AT + np.array([0.45, 0.1, 0.95])
        lift.location = tuple(home * (1.0 - up) + palm * up + np.array([0.0, 0.0, 0.04 * math.sin(up * math.pi)]))  # small arc off the shelf, meets palm timing
    else:
        lift.location = tuple(home)
    # vial nudge toward the rack middle
    nud = fx.smooth(f, 312, 45)
    kept["vial"].location = tuple(kept["vial_home"] + np.array([0.10 * nud, 0.16 * nud, 0.0]))
    # the ignored nose mote settles at f312+
    ms = max(0.001, fx.smooth(f, 272, 24))  # mote settling BEFORE the f288 dip still
    kept["nosemote"].scale = (ms, ms, ms)
    try:
        _lips = np.array(stage.socket("lips").translation, float)
        kept["nosemote"].location = tuple(_lips + np.array([0.02, 0.0, 0.09]))
    except Exception:
        pass
    if f >= 180:
        dtf = (t - 180 / 24.0) % 2.2
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=0.62)
        if np.any(there):
            thing = props._motes(stage, "s083_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 176, 16) * (1.0 - fx.smooth(f, 300, 40)), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
