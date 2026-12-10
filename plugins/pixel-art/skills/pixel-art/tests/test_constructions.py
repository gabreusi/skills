"""Constructions: the tutorial head (pixkit/head.py), hair (pixkit/hair.py) and curves (pixkit/curves.py)."""
import numpy as np
import pytest

from pixkit import Roles, curves, hair as hairkit, head as headkit


def test_classic_head_follows_the_thirds():
    h = headkit.construct("classic", r=30, chin_row=110, W=128, H=128)
    r = h.r
    assert h.chin - h.brow_line == pytest.approx(4 / 3 * r)
    assert h.brow_line - h.hairline == pytest.approx(2 / 3 * r)
    assert (h.nose[1] + 1) - h.brow_line == pytest.approx(2 / 3 * r, abs=1)
    assert h.cut == pytest.approx(0.745 * r)
    eye_centre = (h.eye_top + h.eye_bottom + 1) / 2
    assert 0.48 < (eye_centre - h.skull_top) / (h.chin - h.skull_top) < 0.56      # eyes at about half the head
    assert 2 * h.cut / h.eye_l[2] == pytest.approx(5, abs=0.4)                    # five eyes wide


def test_anime_head_hangs_the_eyes_below_the_half_line():
    h = headkit.construct("anime")
    assert h.eye_top == round(h.half_line)
    assert h.nose[1] + 1 == pytest.approx((h.half_line + h.chin) / 2, abs=1)
    assert h.eye_l[2:] == (14, 12)
    assert h.half_width[h.chin] <= 3 and h.half_width[h.eye_top] == round(h.cut)  # a small chin under full cheeks
    widths = [h.half_width[y] for y in range(h.eye_top, h.chin + 1)]
    assert widths == sorted(widths, reverse=True)                                 # the jaw only narrows


@pytest.mark.parametrize("preset", ["classic", "anime"])
def test_head_neck_and_torso_are_mirrored(preset):
    h = headkit.construct(preset)
    for m in (h.head, h.neck, h.torso):
        assert np.array_equal(m, m[:, ::-1])
    assert h.eye_l[0] + h.eye_l[2] - 1 == h.W - 1 - h.eye_r[0]


def test_a_named_ratio_changes_only_what_it_names():
    a, b = headkit.construct("anime"), headkit.construct("anime", cut=0.78)
    assert b.cut < a.cut and b.chin == a.chin and b.eye_top == a.eye_top


def _face_roles():
    roles = Roles()
    roles.ramp("skin", L=[0.6, 0.75, 0.87]); roles.ramp("iris", L=[0.3, 0.42, 0.55, 0.7])
    for i, n in enumerate(("ink", "lashtip", "sclera", "eyewhite", "brow", "mouth", "lip", "blush")):
        roles.add(n, L=0.2 + 0.08 * i)
    return roles


def test_features_are_mirrored_except_the_catchlights():
    h = headkit.construct("anime")
    roles = _face_roles()
    buf = np.zeros((h.H, h.W), np.int32)
    headkit.stamp(buf, headkit.features(h), roles)
    diff = buf != buf[:, ::-1]
    assert 0 < diff.sum() <= 28                         # the nose mark and five catchlights per eye, nothing else
    ey = h.eye_l[1]
    assert not diff[:ey + 4].any() and not diff[ey + 10:h.nose[1] - 1].any()
    white = roles.id("eyewhite")
    assert buf[ey + 4, h.eye_l[0] + 4] == white and buf[ey + 4, h.eye_r[0] + 4] == white   # both on the light's side


def test_features_refuse_an_eye_box_of_another_size():
    with pytest.raises(ValueError):
        headkit.features(headkit.construct("anime", r=20))


def test_leaf_profiles():
    t = np.linspace(0, 1, 101)
    w = hairkit.leaf(t, root=0.45, peak=0.42, blunt=0.85)
    assert w[0] == pytest.approx(0.45) and w.max() == pytest.approx(1.0) and w[-1] == pytest.approx(0.0, abs=1e-6)
    clump, wisp = hairkit.leaf(np.array([0.9]), blunt=0.5)[0], hairkit.leaf(np.array([0.9]), blunt=1.2)[0]
    assert clump > wisp                                 # a clump stays wide near its end, a wisp thins early


def test_lock_tapers_to_a_tip_and_knows_its_place():
    hr = hairkit.Hair(64, 64)
    k, m = hr.add_lock([(30, 5), (28, 30), (33, 55)], 10)
    rows = np.where(m.any(1))[0]
    widths = m.sum(1)
    assert widths[rows[-1]] <= 2 and widths.max() >= 9
    assert hr.t[m].min() < 0.1 and hr.t[m].max() > 0.9
    row = 30                                                     # the lock runs straight down here, centred near x = 28
    xs = np.where(m[row])[0]
    assert hr.u[row, xs[-1]] > 0.5 and hr.u[row, xs[0]] < -0.5   # u grows towards +x on screen


@pytest.mark.parametrize("fringe", ["swept", "straight", "curtain"])
def test_long_hair_is_structured_lit_and_repeatable(fringe):
    h = headkit.construct("anime")
    a, front = hairkit.long_hair(h, fringe=fringe)
    b, _ = hairkit.long_hair(h, fringe=fringe)
    assert np.array_equal(a.tone, b.tone)               # nothing random
    hair = a.lock > 0
    assert set(np.unique(a.tone[hair])) <= {hairkit.SH, hairkit.BASE, hairkit.HL, hairkit.CORE}
    assert (a.tone == hairkit.HL).sum() > 60 and (a.tone == hairkit.CORE).sum() > 10
    ys, xs = np.nonzero(a.tone >= hairkit.HL)
    assert ys.min() >= h.crown and np.median(ys) < h.eye_top      # the sheen sits on the dome, above the eyes
    assert xs.mean() < h.cx + 2                                    # and leans to the light's side
    cols = np.where(hair.any(0))[0]
    assert cols.max() - cols.min() + 1 <= 2 * h.cut + 40          # the sides follow the face
    top = np.where(hair.any(1))[0].min()
    assert h.crown - 2 <= top <= h.crown and h.crown < h.skull_top               # hair stands off the skull
    for tv in (hairkit.SH, hairkit.HL):                            # no specks
        m = a.tone == tv
        nb = sum(np.roll(np.roll(m, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
        assert not (m & (nb == 0)).any()
    pupil_l = (h.eye_l[0] + 6, h.eye_l[1] + 6)
    assert not front[pupil_l[1], pupil_l[0]] and not front[pupil_l[1], h.W - 1 - pupil_l[0]]   # the fringe leaves the pupils free


def test_curves_shape_passes_through_its_points_and_shadows_stay_on_their_form():
    pts = [(10, 10), (30, 8), (36, 24), (22, 34), (8, 26)]
    m = curves.shape(48, 48, pts)
    assert m[20, 20] and not m[2, 2]
    edge = m & ~(curves.shift(m, 1, 0) & curves.shift(m, -1, 0) & curves.shift(m, 0, 1) & curves.shift(m, 0, -1))
    ey, ex = np.nonzero(edge)
    for x, y in pts:
        assert np.hypot(ex - x, ey - y).min() <= 1.5
    onto = np.zeros((48, 48), bool); onto[30:44, 5:40] = True
    sh = curves.cast_down(m, onto, dy=5)
    assert sh.any() and not (sh & ~onto).any() and not (sh & m).any()
    assert curves.far_side(m, "left", width=3).sum() < m.sum() / 2


def test_hair_keeps_its_own_bookkeeping():
    h = headkit.construct("anime")
    for style in (hairkit.long_hair, hairkit.bob_hair):
        hr, front = style(h)
        assert np.array_equal(front, hr.front)
        assert hr.back.any() and hr.ends.any() and hr.front.any()
        assert not (hr.back & hr.ends).any() and not (hr.ends & hr.front).any()
        assert np.array_equal(hr.back | hr.ends | hr.front, hr.lock > 0)


def test_bob_ends_at_the_jaw():
    h = headkit.construct("anime")
    bob, _ = hairkit.bob_hair(h)
    long_, _ = hairkit.long_hair(h)
    assert np.where((bob.lock > 0).any(1))[0].max() <= h.chin + 8 < np.where((long_.lock > 0).any(1))[0].max()


def test_neck_len_lowers_the_shoulders_and_nothing_else():
    a, b = headkit.construct("anime"), headkit.construct("anime", neck_len=0.2)
    top = lambda h: np.where(h.torso.any(1))[0].min()
    assert top(b) == top(a) + round(0.2 * a.r) and np.array_equal(a.head, b.head)
    assert b.neck[top(b) - 1].any()                      # the neck fills the gap


def test_stamp_warns_when_lashes_sit_on_a_hair_tone(capsys):
    h = headkit.construct("anime")
    roles = _face_roles()
    roles.add("hair.0", L=0.2)                           # the same value as ink
    headkit.stamp(np.zeros((h.H, h.W), np.int32), headkit.features(h), roles)
    assert "almost 'hair.0'" in capsys.readouterr().out


def test_body_landmarks_are_mirrored_and_ordered():
    h = headkit.construct("anime")
    assert h.shoulder_l[0] + h.shoulder_r[0] == h.W - 1 and h.armpit_l[0] + h.armpit_r[0] == h.W - 1
    assert h.chin < h.pit[1] < h.shoulder_l[1] + 4 and h.shoulder_l[1] < h.armpit_l[1]      # notch, shoulder tops, armpits, going down
    assert h.shoulder_l[0] < h.armpit_l[0] < h.pit[0] - h.neck_hw                         # the armpit lies inside the shoulder, outside the neck
    assert h.arm_l.any() and np.array_equal(h.arm_l, h.arm_r[:, ::-1]) and not (h.arm_l & h.chest).any()
    assert np.array_equal(h.arm_l | h.arm_r | h.chest, h.torso)
    assert h.torso[h.shoulder_l[1], h.shoulder_l[0]] and "armpits" in h.describe()
