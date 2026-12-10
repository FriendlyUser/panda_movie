"""Thaw: lid hisses up, vapour pours and thins, sits up groggy, huge yawn, looks round, paw to the rim.

S050. Medium shot from the pod foot at Pao's height (Thaw pattern): sitting()
poses, on-heel toe wiggle, stretch yawn, vapour thinned to a veil over the rim
(floor fog timed out), readout hidden, door seam far behind right."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset

FRAMES = 330
SET = "vault"
CUES = {"lid_hiss": 0.250, "vapour_pour": 1.250, "yawn_string_glide": 5.750, "frosty_breath": 9.500, "rim_creak": 12.500}
STILLS = (0.25, 1.25, 5.75, 9.50, 12.50)

SIT_AT = np.array([0.0, -2.9, 0.40])
_SAT_TMPL = dict(mf.sitting(), at=tuple(SIT_AT), heading=0.0, yaw=0.0)
GRIP_ARM = mf.reach(1, mf.in_body(_SAT_TMPL, (0.35, -4.0, 0.95)), bent=6.0)  # paw to the near (south-east) rim
STRETCH = (mf.arm(88, 34, 0, 27, 20), mf.arm(84, 38, 0, 28, 20))


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Lock-off at his height from the pod foot-right (Thaw): pod left, door line far right soft."""
    return dict(at=(1.45, -5.7, 1.2), look=(0.25, -3.05, 0.95), lens=35.0, blur=0.8)


def _sat(t):
    """Sat up in the pod: heavy lids, toes wiggle, huge stretch-yawn, looks round, gaze to door, paw to rim."""
    f = t * 24.0
    pose = dict(mf.sitting(), at=tuple(SIT_AT), heading=0.0, yaw=0.0)
    pose["breath"] = 0.45 + 0.45 * math.sin(2 * math.pi * t / 2.6)
    up, low = 0.5, 0.1  # heavy with sleep (Thaw HEAVY)
    look = [0.0, 0.0]
    nod = tilt = turn = 0.0
    woken = 1 - mf.ramp(t, 5.5, 0.1)
    up, low = 0.5 * woken, 0.1 * woken
    sag = mf.bump(t, 4.6, 0.5)  # sags once up, before the yawn (t~4.85, f116)
    pose["bow"] = pose.get("bow", 0.0) + 7 * sag
    nod += 8 * sag
    wig = mf.hold(t, 3.8, 5.4, 0.15)  # toes wiggle as they thaw, soles lifting over the rim
    lift = mf.hold(t, 3.75, 5.35, 0.22)
    for key, side, w in (("foot_l", -1, math.sin(2 * math.pi * 2.5 * t)), ("foot_r", 1, math.sin(2 * math.pi * 2.5 * t + 2.2))):
        ff = mf.on_heel(side, mf.SOLES[3] + 8 * w * wig, mf.SOLES[4] + 7 * w * wig)
        pose[key] = (ff[0], ff[1] + 34 * lift, ff[2] + 6 * lift, ff[3], ff[4])
    u = t - 5.2  # arms reach full stretch by the f138 cue still (out ramp done), mouth wide
    wide = mf.ramp(u, 0.06, 0.3) * (1 - mf.ramp(u, 0.62, 0.22))
    out = mf.ramp(u, 0.26, 0.2) * (1 - mf.ramp(u, 0.6, 0.14))
    held = mf.ramp(u, 0.42, 0.18) * out
    flop = mf.bump(u, 0.24, 0.26) + mf.bump(u, 0.58, 0.24)
    up = max(up, mf.ramp(u, 0.06, 0.12) * (1 - mf.ramp(u, 0.72, 0.14)))
    low = max(low, 0.45 * wide)
    slump = mf.bump(u, 0.72, 0.4)
    pose.update(mouth=1.0 * wide, squash=-0.04 * out, bow=pose.get("bow", 0.0) - 7 * out + 5 * slump, breath=pose["breath"] + 1.3 * wide)
    nod += -14 * wide + 4 * slump
    tilt += 7 * wide
    for key, stretch in (("arm_l", STRETCH[0]), ("arm_r", STRETCH[1])):
        raised, forward, across, bent, rolled = mf.mix(pose[key], stretch, out)
        raised += held * (6.0 + 2.0 * math.sin(2 * math.pi * 9 * u))
        pose[key] = (raised, forward + 30 * flop, across, min(30.0, bent + 14 * flop), rolled)
    pose["ears"] = ((9 * wide, 7 * wide), (9 * wide, 7 * wide))
    # Looks right, then left, with a blink on the turn (f211-250).
    right, right_head = mf.hold(t, 8.8, 9.5, 0.05), mf.hold(t, 8.83, 9.53, 0.1)
    left, left_head = mf.ramp(t, 9.65, 0.05), mf.ramp(t, 9.67, 0.12)
    up = max(up, mf.bump(t, 9.45, 0.17))
    look[0] += 3.0 * left - 2.6 * right
    turn += 42 * left_head * (1 - mf.ramp(t, 10.4, 0.3)) - 26 * right_head
    # Gaze catches the door line behind him (f251-290), head turned over his shoulder.
    turn += 38 * mf.ramp(t, 10.5, 0.6)
    pk = mf.ramp(t, 12.1, 0.5)  # tentative paw to the near rim, full at the f300 rim-creak still
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(-18, 38, 4, 18), pk)  # LEFT paw (east rim target is his left): forward-down onto the rim
    pose["bow"] = pose.get("bow", 0.0) + 16.0 * pk  # leans over the rim as he reaches (Thaw CLIMBS)
    pose["at"] = tuple(SIT_AT + np.array([0.0, -0.18, 0.0]) * pk)
    pose.update(eyes=mf.lids(min(1.0, up), low), look=tuple(look), head_nod=nod, head_tilt=tilt, head_yaw=turn)
    return pose


def act(t):
    """Lying heavy-lidded under the easing lid (ear flicks), head-first sit-up blend, then sat."""
    f = t * 24.0
    lying = vaultset._lying(head_tilt=-12.0, head_yaw=5.0)
    twitch = mf.bump(t, 2.5, 0.3) + 0.6 * mf.bump(t, 3.05, 0.25)
    lying.update(eyes=mf.lids(0.55, 0.1), pupil=1.1, mouth=0.18,
                 ears=((-8.0, -6.0), (-8.0 - 16.0 * twitch, -6.0 + 12.0 * twitch)))
    lifts = (22 + 8 * mf.ramp(t, 2.47, 0.2)) * (1 - mf.ramp(t, 2.74, 0.35))  # head a little up off the bed first
    k = fx.smooth(f, 61, 50)
    if k <= 0:
        return dict(lying, head_nod=lifts)
    if k >= 1:
        return _sat(t)
    pose = acting.blend(lying, _sat(t), k)
    pose["pivot"] = 120.0
    pose["head_nod"] = pose.get("head_nod", 0.0) + lifts
    pose["bow"] = pose.get("bow", 0.0) + 12 * mf.bump(f, 61, 50)
    return pose


def dress(stage):
    kept = stage.kept
    pod = stage.kept["set"]["pod"]
    for name in ("pod_readout", "pod_readout_hood", "pod_leds", "pod_readout_chin", "pod_readout_arm"):
        try:
            stage.hide(pod[name])
        except Exception:
            pass
    for name in ("ReadoutBig", "ReadoutSmall"):
        try:
            stage.hide(stage.thing(name))
        except Exception:
            pass
    try:
        wall = stage.panel(at=(0.0, vaultset.HY - 1.4, 4.3), look=(0.0, vaultset.HY, 2.6), strength=40, colour="#8ea7c8", size=(4.6, 1.0), name="s050_farwall")
        vaultset._unseen(wall, glints=False)
    except Exception:
        pass
    stub_mat = stage.paint("s050_stubm", "#3a78ff", rough=0.8)
    kept["stub"] = _ball(stage, "s050_stub", (0.30, -3.62, 0.50), (0.04, 0.04, 0.10), stub_mat)  # in the blanket fold beside his toes
    puff_mat = props._chalky(stage.paint("s050_puffm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True)
    kept["puff"] = _ball(stage, "s050_puff", (0.0, -3.45, 1.3), (0.10, 0.08, 0.07), puff_mat)
    kept["puff"].scale = (0.001, 0.001, 0.001)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    openk = fx.smooth(f, 0, 20) + 0.03 * math.sin(f * 0.5) * fx.smooth(f, 0, 14) * (1.0 - fx.smooth(f, 14, 10))
    vaultset.lid(stage, min(1.0, openk))
    vt = min(max(t - 0.25, 0.0) * 1.6, 9.5) if f >= 6 else -1.0  # sped-up vapour clock: floor fog timed out, no whiteout
    vaultset.vapour(stage, vt)
    try:  # thin the pod breath + rim pour to a veil once poured (Thaw _thin)
        kk = 1.0 - (1.0 - 0.18) * fx.smooth(t, 2.0, 1.5)
        sset = stage.kept["set"]
        for sheet in (*sset["tub"], sset["pour"]):
            sheet.active_material.node_tree.nodes["Amount"].outputs[0].default_value *= kk
    except Exception:
        pass
    vaultset.frost(stage, 0.66 - 0.16 * fx.smooth(f, 0, 80))  # continues S049's melt
    vaultset.power(stage, 0.0)  # pod dead (S049); readout hidden here
    vaultset.door(stage, 0.012)  # shut, thin grey line round it
    vaultset.lamp(stage, 0.0)  # amber out: nothing warm yet
    vaultset.dust(stage, t)
    nudge = mf.bump(t, 4.2, 0.5)  # toes nudge Pebble's stub
    kept["stub"].rotation_euler = (0.5 * nudge, 0.0, 0.3 * nudge)
    pk = mf.bump(t, 9.3, 0.35)  # frosty breath puff, peak at f227
    kept["puff"].scale = (max(0.001, pk),) * 3
    kept["puff"].location = (0.0, -3.45 - 0.35 * pk, 1.3 + 0.05 * pk)
