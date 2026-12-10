"""The code mannequin: a jointed figure of capsules, posed by joint angles and rendered by sdf.py.
It is the licence-free pose reference of the reference-trace method (DESIGN.md section 13).

    man = Mannequin(height=80, heads=6.5)
    pose = dict(lean=10, shoulder_n=60, elbow_n=40, shoulder_f=-30, elbow_f=70,
                hip_n=35, knee_n=20, hip_f=-25, knee_f=50, head=5)
    sc, keys = man.scene(pose, materials={"head": "skin", "hand": "skin"})
    res = sc.render(W=96, H=96, k=6, view="side", anchor=(48, 92))
    keys2d = man.project(keys, view="side", anchor=(48, 92))     # joints in target pixels

Angles in degrees. Model faces +x; near side limbs ("_n") are toward the camera in side view.
  lean, twist: torso bend forward at the hip / rotation about the spine.
  shoulder_*, hip_*: flexion, 0 = hanging down, positive = forward (up to 180 = overhead).
  abduct_* (arms and legs): out to the side, positive = away from the body.
  elbow_*: flexion, positive = forearm forward/up. knee_*: flexion, positive = shin back.
  ankle_*: foot pitch, positive = toes up. head: tilt forward.
Proportions: `heads` = total height in head heights (7.5 realistic adult, 6-6.5 heroic game
figure, 4-5 stylised, 2.5-3 chibi). Fractions follow standard figure-drawing canons.
"""
import numpy as np
from .sdf import Scene, _rot, VIEWS

PARTS = ["head", "neck", "torso", "pelvis", "upper_arm", "forearm", "hand", "thigh", "shin", "foot"]


def _rz(v, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])


def _rx(v, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([v[0], c * v[1] - s * v[2], s * v[1] + c * v[2]])


def _ry(v, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]])


class Mannequin:
    def __init__(self, height=64.0, heads=6.5, build=1.0, x=0.0, z=0.0):
        self.T, self.heads, self.build, self.x, self.z = float(height), float(heads), float(build), x, z
        hh = self.T / self.heads
        self.hh = hh
        chin = self.T - hh
        self.shoulder_y = chin - 0.32 * hh
        sy = self.shoulder_y
        # leg share grows with the head count (chibi figures have short legs)
        leg_share = np.interp(self.heads, [2.5, 4, 6, 7.5], [0.42, 0.52, 0.58, 0.61])
        self.hip_y = sy * leg_share
        self.L = {"upper_arm": 0.23 * sy, "forearm": 0.19 * sy, "hand": 0.10 * sy,
                  "thigh": self.hip_y * 0.50, "shin": self.hip_y * 0.44, "foot": 0.55 * hh}
        b = self.build
        self.R = {"upper_arm": (0.21 * hh * b, 0.17 * hh * b), "forearm": (0.17 * hh * b, 0.13 * hh * b),
                  "hand": 0.15 * hh * b, "thigh": (0.30 * hh * b, 0.22 * hh * b), "shin": (0.22 * hh * b, 0.15 * hh * b),
                  "foot": 0.12 * hh * b, "neck": 0.17 * hh * b}
        self.half_sh = 0.95 * hh * b
        self.half_hip = 0.50 * hh * b

    def joints(self, pose):
        g = lambda k, d=0.0: float(pose.get(k, d))
        down = np.array([0.0, -1.0, 0.0])
        root = np.array([self.x + g("x"), self.hip_y + g("y"), self.z])
        tw = g("twist")
        spine = _rz(np.array([0.0, 1.0, 0.0]), -g("lean"))
        spine_len = self.shoulder_y - self.hip_y
        sh_c = root + spine * spine_len
        lat = _ry(np.array([0.0, 0.0, 1.0]), tw)                 # near side = +z
        lat_hip = _ry(np.array([0.0, 0.0, 1.0]), -tw * 0.3)
        J = {"pelvis": root, "chest": sh_c}
        neck_top = sh_c + spine * 0.32 * self.hh
        head_dir = _rz(spine, -g("head"))
        J["neck"] = neck_top
        J["head"] = neck_top + head_dir * 0.5 * self.hh
        for side, sgn in (("n", 1.0), ("f", -1.0)):
            sh = sh_c + lat * self.half_sh * sgn
            d = _rx(down, -g(f"abduct_{side}") * sgn)       # out to the side
            d = _rz(d, g(f"shoulder_{side}") - g("lean"))      # forward flexion relative to torso
            el = sh + d * self.L["upper_arm"]
            d2 = _rz(d, g(f"elbow_{side}"))
            wr = el + d2 * self.L["forearm"]
            hd = wr + _rz(d2, g(f"wrist_{side}")) * self.L["hand"]
            J[f"shoulder_{side}"], J[f"elbow_{side}"], J[f"wrist_{side}"], J[f"hand_{side}"] = sh, el, wr, hd
            hp = root + lat_hip * self.half_hip * sgn
            d = _rx(down, -g(f"abduct_leg_{side}") * sgn)
            d = _rz(d, g(f"hip_{side}"))
            kn = hp + d * self.L["thigh"]
            d2 = _rz(d, -g(f"knee_{side}"))
            an = kn + d2 * self.L["shin"]
            foot_dir = _rz(_rz(d2, 90), g(f"ankle_{side}"))
            toe = an + foot_dir * self.L["foot"]
            J[f"hip_{side}"], J[f"knee_{side}"], J[f"ankle_{side}"], J[f"toe_{side}"] = hp, kn, an, toe
        if pose.get("ground", True):
            low = min(J[k][1] - self.R["foot"] for k in ("ankle_n", "ankle_f", "toe_n", "toe_f"))
            for k in J:
                J[k] = J[k] - np.array([0.0, low, 0.0])
        return J

    def scene(self, pose, materials=None, scene=None):
        """Scene of capsules for the pose. materials maps part names (PARTS, or part_n / part_f)
        to material names; default material is the part name."""
        mat = materials or {}
        m = lambda part, side="": mat.get(f"{part}_{side}", mat.get(part, part)) if side else mat.get(part, part)
        J = self.joints(pose)
        sc = scene or Scene()
        hh, b = self.hh, self.build
        sc.ellipsoid(J["head"], (0.42 * hh, 0.5 * hh, 0.40 * hh), m("head"))
        sc.capsule(J["chest"], J["neck"], self.R["neck"], m("neck"))
        # torso: a tapered capsule pair (chest wide, waist narrower), plus pelvis
        spine_mid = (J["chest"] * 0.55 + J["pelvis"] * 0.45)
        for sgn in (1, -1):
            off = np.array([0, 0, 1.0]) * sgn
            sc.capsule(J["chest"] + off * 0.45 * hh * b - (J["chest"] - spine_mid) * 0.15,
                       spine_mid + off * 0.30 * hh * b, 0.42 * hh * b, m("torso"), 0.34 * hh * b)
        sc.capsule(spine_mid, J["pelvis"] + np.array([0, 0.1 * hh, 0]), 0.40 * hh * b, m("torso"), 0.38 * hh * b)
        sc.capsule(J["hip_n"], J["hip_f"], 0.36 * hh * b, m("pelvis"))
        for side in ("n", "f"):
            sc.capsule(J[f"shoulder_{side}"], J[f"elbow_{side}"], *self.R["upper_arm"][:1], m("upper_arm", side), self.R["upper_arm"][1])
            sc.capsule(J[f"elbow_{side}"], J[f"wrist_{side}"], self.R["forearm"][0], m("forearm", side), self.R["forearm"][1])
            sc.capsule(J[f"wrist_{side}"], J[f"hand_{side}"], self.R["hand"], m("hand", side), self.R["hand"] * 0.8)
            sc.capsule(J[f"hip_{side}"], J[f"knee_{side}"], self.R["thigh"][0], m("thigh", side), self.R["thigh"][1])
            sc.capsule(J[f"knee_{side}"], J[f"ankle_{side}"], self.R["shin"][0], m("shin", side), self.R["shin"][1])
            sc.capsule(J[f"ankle_{side}"], J[f"toe_{side}"], self.R["foot"], m("foot", side), self.R["foot"] * 0.8)
        return sc, J

    @staticmethod
    def project(J, view="side", anchor=(0, 0)):
        yaw, pitch = VIEWS[view] if isinstance(view, str) else view
        R = _rot(yaw, pitch)
        ax, ay = anchor
        out = {}
        for k, p in J.items():
            c = R @ p
            out[k] = (round(float(ax + c[0]), 1), round(float(ay - c[1]), 1))
        return out
