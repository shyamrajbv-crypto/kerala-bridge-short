"""Kerala River Bridge — Hardest shot test (`collapse`, 35.0s -> 45.8s).

Matches stories/kerala-bridge/brief.md against the locked voice.mp3 + words.json.
"""

from math import cos, pi, sin
from pathlib import Path

import numpy as np

from engine.animation import gesture, steps, turn
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, align, ease, eye3, lerp, normals, roll, rot, sat, tilt, unit, up
from engine.effects import chunks, slab
from engine.environments import lantern, terrain
from engine.scene import Scene

AUDIO_START = 35.0
LENGTH = 10.8  # 324 frames @ 30 fps (35.000s -> 45.800s)

# Exact local cue times (narration_time - 35.000s) from locked words.json
T_LOUDER = 1.270     # 36.270s "Louder!"
T_LEAP = 3.066       # 38.066s "start leaping off the boards."
T_CRACK = 4.573      # 39.573s "Crack!"
T_SNAP = 5.556       # 40.556s "snaps sky-high"
T_DROP = 7.431       # 42.431s "drop"
T_EMERALD = 7.927    # 42.927s "emerald"
T_SPLASH = 8.450     # ~43.450s impact just before "squad splashes down" (44.325s)

# Bridge geometry constants
SPAN_HALF = 12.6
DECK_Y = 4.55
DECK_HALF_Z = 2.05
PYLON_X = 13.0
PYLON_TOP_Y = 12.2

# Cast (max 18 (spec, expression) slots per frame — keep compact & distinctive)
rajan = CharacterSpec(
    "Rajan",
    style="swept",
    skin="#c6855c",
    body="#faf5ea",
    clothes="#e4b434",
    hair="#18121a",
    hat="#e4b434",
    cheek="#de7166",
    eyes="#18101c",
    mouth="#2b141a",
    ratio=1.07,
    band=(1.03, 1.11),
    expression="smile",
)
drummer_a = CharacterSpec(
    "DrummerA",
    style="swept",
    skin="#b26f48",
    body="#faf5ea",
    clothes="#8f2535",
    hair="#1a1218",
    cheek="#cf665e",
    ratio=1.06,
    band=(1.02, 1.10),
    expression="determined",
)
drummer_b = CharacterSpec(
    "DrummerB",
    style="knit",
    skin="#a4643f",
    body="#faf5ea",
    clothes="#1d7a4c",
    hair="#1b1318",
    hat="#d97724",
    cheek="#c76058",
    ratio=1.06,
    band=(1.02, 1.10),
    expression="determined",
)


def river_half_width(z):
    return 11.8 + 1.4 * np.sin(z * 0.09) + 0.7 * np.cos(z * 0.21)


def ground_height(x, z):
    rw = river_half_width(z)
    ax = np.abs(x)
    # Deep channel under emerald river (y=-2.8), rising steeply to level banks at y=4.55
    bank = np.clip((ax - (rw - 1.6)) / 3.8, 0.0, 1.0)
    bank = bank * bank * (3.0 - 2.0 * bank)
    h = -2.8 + (DECK_Y + 2.8) * bank
    # Rolling lush Kerala hills further back and on outer edges
    hill = np.maximum(0.0, ax - 19.5) * (0.28 + 0.14 * np.sin(z * 0.08 + x * 0.04))
    back_hill = np.maximum(0.0, -z - 22.0) * (0.26 + 0.11 * np.cos(x * 0.09))
    # Keep bridge approach corridors smooth and flat
    corridor = np.exp(-((z) ** 2) / 16.0) + np.exp(-((z + 18.0) ** 2) / 16.0)
    corridor = np.clip(corridor, 0.0, 1.0) * np.clip(1.0 - np.maximum(0.0, ax - 24.0) / 8.0, 0.0, 1.0)
    return h + (hill + back_hill) * (1.0 - 0.85 * corridor)


def coconut_palm(m, base, height=11.0, lean_yaw=0.4, lean_amt=2.2, seed=0):
    """Curved ringed Kerala coconut palm with coconuts & 10 arched fronds."""
    n_seg = 12
    n_ring = 9
    angles = np.linspace(0, 2 * pi, n_ring)
    rings = []
    dir_x, dir_z = cos(lean_yaw), sin(lean_yaw)
    for i in range(n_seg):
        u = i / (n_seg - 1)
        curve = lean_amt * (u**1.65)
        cx = base[0] + dir_x * curve
        cy = base[1] + height * u
        cz = base[2] + dir_z * curve
        r = 0.36 * (1.0 - 0.56 * u) + 0.05 * (1.0 - u) ** 3
        rings.append(np.stack([cx + r * np.cos(angles), np.full(n_ring, cy), cz + r * np.sin(angles)], axis=1))
    q = np.stack(rings, axis=0)
    m.add(q, 22, seed * 0.17, n=normals(q, closed=True), uv=q)
    top = V(base[0] + dir_x * lean_amt, base[1] + height, base[2] + dir_z * lean_amt)
    # Cluster of green/gold coconuts under the crown
    for j in range(5):
        a = seed + j * 2 * pi / 5
        m.ball(top + V(0.38 * cos(a), -0.32, 0.38 * sin(a)), 0.22, 23, 0.3, n=8, m=6)
    # Arching coconut palm fronds
    n_fronds = 10
    for j in range(n_fronds):
        fa = seed * 0.7 + j * (2 * pi / n_fronds) + 0.18 * sin(j * 3.1)
        lift = 0.55 if j % 2 == 0 else -0.10
        flen = height * (0.40 + 0.05 * sin(j * 2.3 + seed))
        dx, dz = cos(fa), sin(fa)
        px, pz = -dz, dx
        strip = []
        for s_i in range(7):
            u = s_i / 6.0
            dist = flen * u
            fy = top[1] + flen * (lift * u - 0.62 * u * u) + 0.22 * (1.0 - u)
            fw = flen * 0.17 * sin(pi * min(1.0, u * 0.92 + 0.06))
            cx, cz = top[0] + dx * dist, top[2] + dz * dist
            strip.append(
                [
                    V(cx - px * fw, fy - 0.18 * fw, cz - pz * fw),
                    V(cx, fy + 0.12 * fw, cz),
                    V(cx + px * fw, fy - 0.18 * fw, cz + pz * fw),
                ]
            )
        fr = np.array(strip, dtype=float)
        m.add(fr, 23, (j % 3) * 0.25, n=-normals(fr, closed=False), uv=np.broadcast_to(np.linspace(0, 1, 7)[:, None, None], fr.shape))


def kerala_house(m, base, yaw=0.0, w=6.8, d=5.6, h=4.2):
    """Kerala tiled-roof house with cream lime walls, teak veranda & brass lanterns."""
    R = rot(yaw)

    def place_box(lx, ly, lz, sx, sy, sz, k, c=0.0, lr=eye3):
        m.box(base + R @ V(lx, ly, lz), V(sx, sy, sz), k, c, R @ lr)

    # Raised laterite plinth
    place_box(0, 0.35, 0, w + 1.2, 0.7, d + 1.2, 25)
    # Warm ivory lime-washed walls
    place_box(0, 0.7 + h * 0.5, 0, w, h, d, 47)
    # Dark teak fascia & door
    place_box(0, 0.7 + 1.5, d * 0.5 + 0.08, 1.5, 3.0, 0.22, 44)
    # Glowing brass windows on front
    for sx in (-w * 0.30, w * 0.30):
        place_box(sx, 0.7 + h * 0.56, d * 0.5 + 0.09, 1.35, 1.45, 0.18, 44)
        place_box(sx, 0.7 + h * 0.56, d * 0.5 + 0.16, 1.05, 1.15, 0.08, 46)
    # Veranda teak pillars
    for sx in (-w * 0.44, -w * 0.16, w * 0.16, w * 0.44):
        place_box(sx, 0.7 + h * 0.46, d * 0.5 + 0.85, 0.24, h * 0.92, 0.24, 44)
    # Steep overhanging Mangalore-tile pitched roof
    ridge_y = 0.7 + h + 2.15
    for side in (-1, 1):
        pitch = tilt(side * 0.58)
        place_box(0, 0.7 + h + 1.05, side * d * 0.36, w + 2.2, 0.28, d * 0.92, 38, 0.0, pitch)
    # Ridge cap in terracotta + brass finials
    place_box(0, ridge_y + 0.12, 0, w + 2.35, 0.32, 0.42, 38)
    for sx in (-w * 0.5 - 0.8, w * 0.5 + 0.8):
        m.ball(base + R @ V(sx, ridge_y + 0.42, 0), 0.18, 48)
    # Warm veranda lantern
    lantern(m, base + R @ V(0, 0.7 + 2.8, d * 0.5 + 0.92))


def pylon(m, x, z, side_sign):
    """Kerala laterite plinth + teak suspension bridge portal tower."""
    # Laterite pier base plunging deep into riverbank, top flush with DECK_Y (4.55)
    m.box(V(x, (DECK_Y - 3.0) * 0.5, z), V(3.2, DECK_Y + 3.0, 5.8), 25)
    # Two tall teak portal posts
    for dz in (-DECK_HALF_Z - 0.32, DECK_HALF_Z + 0.32):
        m.box(V(x, (DECK_Y + PYLON_TOP_Y) * 0.5, z + dz), V(0.72, PYLON_TOP_Y - DECK_Y + 0.8, 0.72), 44)
        # Decorative brass cap ring & finial
        m.ball(V(x, PYLON_TOP_Y + 0.55, z + dz), 0.28, 48)
        lantern(m, V(x - side_sign * 0.65, DECK_Y + 3.4, z + dz))
    # Crossbeams
    m.box(V(x, PYLON_TOP_Y - 0.55, z), V(0.82, 0.62, DECK_HALF_Z * 2 + 1.55), 44)
    # Sloped terracotta mini-roof cap over the portal gate (classic Kerala touch!)
    for s in (-1, 1):
        m.box(
            V(x + s * 0.58, PYLON_TOP_Y + 0.22, z),
            V(1.48, 0.22, DECK_HALF_Z * 2 + 2.3),
            38,
            0.0,
            roll(-s * 0.48),
        )


def world(m):
    # High-detail lush Kerala terrain
    xs = np.linspace(-58, 58, 96)
    zs = np.linspace(-62, 36, 86)
    terrain(m, xs, zs, ground_height)

    # Shimmering emerald river surface at y=0
    rx = np.linspace(-16.5, 16.5, 36)
    rz = np.linspace(-62, 36, 56)
    gx, gz = np.meshgrid(rx, rz)
    water = np.stack([gx, np.zeros_like(gx), gz], axis=2)
    m.add(water, 49, n=np.broadcast_to(up, water.shape))

    # Rival foreground bridge pylons (z = 0)
    pylon(m, -PYLON_X, 0.0, -1)
    pylon(m, PYLON_X, 0.0, 1)

    # Background safe bridge (Kunju's bridge at z = -18.0) so valley feels alive & complete
    bz = -18.0
    pylon(m, -PYLON_X, bz, -1)
    pylon(m, PYLON_X, bz, 1)
    for j in range(28):
        u = (j + 0.5) / 28.0
        px = lerp(-SPAN_HALF, SPAN_HALF, u)
        sag = -0.35 * sin(pi * u)
        m.box(V(px, DECK_Y + sag - 0.14, bz), V(0.84, 0.26, 3.8), 44, (j * 0.37) % 1.0)
    for dz in (-1.9, 1.9):
        pts = [V(lerp(-PYLON_X, PYLON_X, i / 20), DECK_Y + 0.4 + 6.9 * ((2 * i / 20 - 1) ** 2), bz + dz) for i in range(21)]
        for i in range(20):
            m.rod(pts[i], pts[i + 1], 0.09, 44)

    # Authentic Kerala houses flanking both riverbanks
    kerala_house(m, V(-21.0, ground_height(-21.0, -9.5), -9.5), yaw=1.35, w=6.8, d=5.4, h=4.2)
    kerala_house(m, V(21.5, ground_height(21.5, -10.5), -10.5), yaw=-1.45, w=7.2, d=5.6, h=4.4)
    kerala_house(m, V(22.0, ground_height(22.0, 8.5), 8.5), yaw=-1.85, w=6.4, d=5.2, h=4.0)
    kerala_house(m, V(-22.5, ground_height(-22.5, 9.0), 9.0), yaw=1.70, w=6.2, d=5.0, h=3.9)

    # Lush coconut palm groves along both banks & hills
    palm_spots = [
        (-16.2, -5.5, 11.4, -0.45, 2.3, 1),
        (-17.8, 5.8, 12.2, 0.35, 2.5, 2),
        (-25.0, -2.5, 13.0, 0.20, 2.0, 3),
        (-19.5, -15.0, 11.8, -0.15, 2.4, 4),
        (-16.5, -26.0, 12.6, 0.50, 2.2, 5),
        (-24.0, -23.0, 13.6, -0.60, 2.1, 6),
        (16.0, -5.8, 11.8, 2.75, 2.5, 7),
        (17.5, 5.6, 10.8, -2.65, 2.2, 8),
        (24.5, -3.0, 13.2, 2.95, 2.1, 9),
        (18.5, -16.5, 12.4, 2.60, 2.4, 10),
        (16.8, -26.5, 12.8, -2.85, 2.1, 11),
        (24.8, -24.0, 14.0, 3.05, 2.0, 12),
        (-8.0, -34.0, 14.5, 0.4, 1.9, 13),
        (4.5, -36.0, 15.2, 2.2, 2.0, 14),
        (12.0, -33.0, 13.8, -2.4, 1.8, 15),
        (-28.0, -14.0, 14.0, 0.1, 2.2, 16),
    ]
    for x, z, h, ly, la, s in palm_spots:
        coconut_palm(m, V(x, ground_height(x, z) - 0.3, z), h, ly, la, s)

    # Stone approach deck strip on left bank for solid stationary footing reference
    m.box(V(-14.8, DECK_Y - 0.18, 0.0), V(3.2, 0.36, 4.4), 25)


def chenda_drum(m, center, R):
    """Traditional Kerala brass-hooped cylindrical chenda festival drum."""
    # Cream tensioned drum body with closed drumheads
    m.shape(center, [0.01, 0.34, 0.36, 0.36, 0.34, 0.01], [-0.42, -0.42, -0.28, 0.28, 0.42, 0.42], 53, 0.0, R, 16, 1.0)
    # Two gleaming brass rim hoops
    for dy in (-0.34, 0.34):
        m.shape(center + R @ V(0, dy, 0), [0.38, 0.39, 0.38], [-0.07, 0.0, 0.07], 48, 0.0, R, 16, 1.0)
    # Red cross-lacing strap bands
    for j in range(6):
        a = j * pi / 3
        p0 = center + R @ V(0.37 * cos(a), -0.32, 0.37 * sin(a))
        p1 = center + R @ V(0.37 * cos(a + 0.35), 0.32, 0.37 * sin(a + 0.35))
        m.rod(p0, p1, 0.025, 32, 0, 6)


def bridge_state(t, x):
    """Return vertical deck position y and slope dy/dx for the rival suspension bridge."""
    u = np.clip((x + SPAN_HALF) / (2.0 * SPAN_HALF), 0.0, 1.0)
    arch = sin(pi * u)

    if t < T_CRACK:
        # Resonant lockstep bounce growing steadily after "Louder!"
        grow = 0.28 + 0.62 * ease(0.0, T_DROP - 1.5, t)
        if t > T_LOUDER:
            grow += 0.45 * ease(T_LOUDER, T_CRACK, t)
        bounce = grow * sin(2.0 * pi * 2.0 * t) * arch
        sag = -0.32 * arch
        return DECK_Y + sag + bounce, grow * sin(2.0 * pi * 2.0 * t) * (pi / (2.0 * SPAN_HALF)) * cos(pi * u)

    # After "Crack!", deck hangs briefly then drops violently from the right/center!
    dt = max(0.0, t - (T_DROP - 1.15))
    # Right side releases sharply downward while left side stays loosely hinged
    release = min(1.0, (u**0.75) * 1.25)
    drop_raw = 0.5 * 5.8 * dt * dt * release
    # Soft cushion bob on hitting river surface (y = -0.55 underwater deck)
    y_hit = -0.55
    target = DECK_Y - 0.32 * arch - drop_raw
    if target < y_hit:
        over = y_hit - target
        target = y_hit + 0.14 * sin(min(over, 2.5) * 3.2) * np.exp(-max(0.0, t - T_SPLASH) * 0.7)
    slope = -0.05 * release * min(1.0, dt)
    return float(target), float(slope)


def cable_point(t, side_z, u):
    """Parametric catenary rope position; front (+Z) right cable snaps at T_CRACK!"""
    x = lerp(-PYLON_X, PYLON_X, u)
    base_y = DECK_Y + 0.7 + 6.9 * ((2.0 * u - 1.0) ** 2)
    if t < T_CRACK:
        grow = 0.25 + 0.7 * ease(0.0, T_CRACK, t)
        sway_z = 0.26 * grow * sin(2.0 * pi * 2.0 * t) * sin(pi * u) * side_z
        bounce_y = 0.35 * grow * sin(2.0 * pi * 2.0 * t) * sin(pi * u)
        return V(x, base_y + bounce_y, side_z * (DECK_HALF_Z + 0.32) + sway_z)

    dt = t - T_CRACK
    if side_z > 0:
        # FRONT cable snaps at u = 1.0 (right pylon anchor) and WHIPS in a dramatic high arc right in frame!
        whip = ease(0.0, 1.05, dt)
        recoil = sin(min(dt * 3.2, pi * 2.2)) * np.exp(-dt * 0.45)
        free_u = u**1.35
        wx = x - whip * 6.8 * free_u
        wy = base_y + whip * (5.8 * (u**1.2) * max(0.2, 1.0 - 0.65 * ease(1.6, 4.5, dt))) + recoil * 2.8 * free_u
        if dt > 2.2:
            droop = ease(2.2, 4.6, dt)
            wy = lerp(wy, -0.35 + 5.4 * (1.0 - u) ** 2.2, droop)
        wz = side_z * (DECK_HALF_Z + 0.32) + whip * 1.1 * free_u * sin(dt * 3.0) - (ease(2.2, 4.6, dt) * 1.4 * free_u if dt > 2.2 else 0.0)
        return V(wx, wy, wz)
    else:
        # Back cable sags dramatically downward after shock load
        sag = ease(0.0, 2.8, dt) * 4.2 * sin(pi * u)
        return V(x, base_y - sag, side_z * (DECK_HALF_Z + 0.32))


def animate(m, t):
    # Shader uniforms for water splash rings & crack glint flash
    m.uniforms["splashT"] = t - T_SPLASH if t >= T_SPLASH else -1.0
    m.uniforms["tm"] = t + AUDIO_START
    if T_CRACK <= t < T_CRACK + 0.45:
        u = (t - T_CRACK) / 0.45
        m.uniforms["flash"] = 2.6 * (1.0 - u) ** 2
        m.uniforms["burst"] = V(PYLON_X - 0.4, PYLON_TOP_Y - 0.2, DECK_HALF_Z + 0.32)
    else:
        m.uniforms["flash"] = 0.0

    # 1. Dynamic suspension bridge wooden planks
    n_planks = 28
    for j in range(n_planks):
        u = (j + 0.5) / n_planks
        px = lerp(-SPAN_HALF, SPAN_HALF, u)
        py, slope = bridge_state(t, px)
        # Jitter broken planks slightly as they tumble down
        jitter_z = 0.0
        tilt_x = 0.0
        if t >= T_CRACK + 2.2:
            fall = ease(T_CRACK + 2.2, T_DROP + 0.5, t) * (u**0.6)
            tilt_x = 0.14 * fall * sin(j * 1.9 + t * 2.5)
            jitter_z = 0.16 * fall * cos(j * 2.3)
        R = roll(slope * 0.65) @ tilt(tilt_x)
        m.box(V(px, py - 0.14, jitter_z), V(0.84, 0.26, DECK_HALF_Z * 2.0), 44, (j * 0.31) % 1.0, R)

    # 2. Main catenary suspension cables + vertical hangers + swinging lanterns
    n_seg = 22
    for side_z in (-1, 1):
        pts = [cable_point(t, side_z, i / n_seg) for i in range(n_seg + 1)]
        for i in range(n_seg):
            m.rod(pts[i], pts[i + 1], 0.115, 44, 0.2, 8)
            if i % 2 == 0 and 1 <= i <= n_seg - 1:
                u = i / n_seg
                px = lerp(-PYLON_X, PYLON_X, u)
                py, _ = bridge_state(t, px)
                if (side_z < 0 and t < T_SPLASH - 0.2) or t < T_CRACK + 0.15:
                    m.rod(pts[i], V(px, py, side_z * DECK_HALF_Z), 0.032, 44, 0.0, 6)
        # Hanging brass lanterns swinging violently during resonance (hide dangling underwater clutter post-splash)
        if t < T_SPLASH - 0.1:
            swing_ang = (0.18 + 0.55 * ease(0.0, T_CRACK, t)) * sin(2.0 * pi * 2.0 * t + side_z * 0.3)
            for li in (5, 11, 17):
                anchor = pts[li]
                lpos = anchor + V(0.55 * sin(swing_ang), -1.15 * cos(swing_ang), 0.25 * side_z * sin(swing_ang))
                m.rod(anchor, lpos + up * 0.35, 0.025, 35, 0, 5)
                lantern(m, lpos)

    # 3. Flying wooden splinters at the snapped anchor ("Crack!")
    if T_CRACK <= t < T_CRACK + 3.2:
        dt = t - T_CRACK
        n_chunks = len(chunks())
        origin = V(PYLON_X - 0.5, PYLON_TOP_Y - 0.2, DECK_HALF_Z + 0.32)
        for j in range(10):
            ang = j * 0.71 - 1.2
            vel = V(-3.8 - 2.6 * (j % 3), 5.2 + 1.8 * sin(j * 1.7), 1.8 * cos(ang))
            pos = origin + vel * dt + V(0, -4.9 * dt * dt, 0)
            if pos[1] > 0.05:
                slab(m, j % n_chunks, pos, V(0.32, 0.12, 0.18), rot(dt * 4.5 + j) @ tilt(dt * 3.1))

    # 4. Marching squad + Rajan!
    # Lockstep phase synced to 2 steps/sec resonance frequency
    march_freq = 2.0
    if t < T_CRACK + 0.5:
        stride_t = t
    else:
        stride_t = T_CRACK + 0.5

    def actor_pos(x_offset, z_offset):
        x = x_offset
        y, _ = bridge_state(t, x)
        if t >= T_SPLASH - 0.15:
            # Submerged waist-deep in emerald river (y=-1.45 hides legs naturally underwater!)
            sub = ease(T_SPLASH - 0.15, T_SPLASH + 0.35, t)
            bob = 0.09 * sin((t - T_SPLASH) * 3.6 + x_offset)
            y = lerp(y, -1.42 + bob, sub)
        return V(x, y, z_offset)

    # Rajan leads center-front!
    rajan_o = actor_pos(0.85, 0.45)
    rajan_shout = gesture(t, T_LOUDER - 0.35, T_LOUDER + 0.95)
    rajan_alarm = t >= T_CRACK - 0.1
    rajan_expr = "surprised" if rajan_alarm else "determined" if t >= T_LOUDER - 0.3 else "smile"
    # Properly proportioned raised hands (shoulder height in bean rig is ~o.y + 1.92!)
    if rajan_shout > 0.1 or (T_CRACK <= t < T_SPLASH + 0.1):
        lift = max(rajan_shout, 1.0 if T_CRACK <= t < T_SPLASH + 0.1 else 0.0)
        rajan_hands = (
            rajan_o + V(-0.64, 1.95 + 0.55 * lift, 0.32),
            rajan_o + V(0.64, 1.95 + 0.55 * lift, 0.32),
        )
    else:
        # Use engine's natural arm length & swing after splash (fixes stretched noodle arm!)
        rajan_hands = None

    # Keep feet airborne/dynamic (plant_id=None) while bridge is oscillating/falling/splashing
    def march_feet(o, freq, phase_off=0.0):
        s = sin(2 * pi * freq * t + phase_off)
        lift_l = max(0.0, s) * 0.28 if t < T_CRACK else 0.0
        lift_r = max(0.0, -s) * 0.28 if t < T_CRACK else 0.0
        return (
            (o + V(-0.19, lift_l, 0.06 * s), None),
            (o + V(0.19, lift_r, -0.06 * s), None),
        )

    rajan_bob = 0.06 * abs(sin(2 * pi * march_freq * t)) if t < T_CRACK else 0.0
    rajan_h, rajan_H = pose(
        m,
        t,
        rajan,
        rajan_o,
        yaw=0.25 if t < T_SPLASH else 0.08,
        turn=turn(t, 0.0, 1.2, -0.22, -0.05) if t < T_CRACK else 0.0,
        nod=-0.12 * rajan_shout + (0.22 if t >= T_SPLASH else 0.0),
        lean=0.14 * rajan_shout if t < T_CRACK else (-0.18 if t < T_SPLASH else 0.05),
        bank=0.06 * sin(2 * pi * march_freq * t) if t < T_CRACK else 0.0,
        feet=march_feet(rajan_o, march_freq),
        bob=rajan_bob,
        hands=rajan_hands,
        id="rajan",
        expression=rajan_expr,
    )

    # Squadmates marching in crisp lockstep behind Rajan
    for idx, (spec, ox, oz) in enumerate([(drummer_a, -1.35, -0.55), (drummer_b, -3.1, 0.55)]):
        so = actor_pos(ox, oz)
        expr = "surprised" if t >= T_CRACK - 0.05 else "determined"
        pose(
            m,
            t,
            spec,
            so,
            yaw=0.35 if t < T_SPLASH else 0.15,
            nod=0.18 if t >= T_SPLASH else 0.0,
            lean=0.08 if t < T_CRACK else -0.15,
            feet=march_feet(so, march_freq),
            bob=rajan_bob,
            id=f"squad_{idx}",
            expression=expr,
        )

    # 5. Brass chenda festival drums — leap clearly HIGH on "start leaping" (T_LEAP..T_CRACK) and bob in the river!
    drum_spots = [(2.15, 0.95), (-0.20, 0.72), (-2.15, 0.95)]
    for j, (dx, dz) in enumerate(drum_spots):
        by, _ = bridge_state(t, dx)
        if t < T_LEAP:
            dy = by + 0.44 + 0.12 * abs(sin(2 * pi * march_freq * t))
            dr = tilt(0.1 * sin(2 * pi * march_freq * t + j))
        elif t < T_CRACK + 0.8:
            # Drums visibly leap HIGH above the railing off the bouncing planks!
            leap_env = ease(T_LEAP, T_LEAP + 0.30, t)
            hop = abs(sin(2 * pi * 2.0 * (t - T_LEAP) + j * 0.22))
            dy = by + 0.50 + leap_env * (1.85 * hop + 0.45)
            dr = tilt(0.42 * sin(t * 7.0 + j)) @ roll(0.28 * cos(t * 6.0))
        elif t < T_SPLASH:
            dt = t - (T_CRACK + 0.8)
            dy = max(0.32, (DECK_Y + 0.9) - 0.5 * 5.2 * dt * dt + 0.4 * sin(j * 2.1))
            dr = tilt(dt * 2.5 + j) @ roll(dt * 1.9)
        else:
            # Bobbing cheerfully in foaming emerald water right next to Rajan!
            dy = 0.22 + 0.14 * sin((t - T_SPLASH) * 3.8 + j * 1.7)
            dr = tilt(0.95 + 0.22 * sin((t - T_SPLASH) * 2.9 + j)) @ rot(j * 0.9 + 0.3 * sin(t))
        chenda_drum(m, V(dx, dy, dz), dr)

    # 6. Stationary right-bank bridge watcher on flush laterite pier (clean sightline, 0px planted feet!)
    obs_o = V(PYLON_X + 0.25, DECK_Y, -0.55)
    pose(
        m,
        t,
        drummer_b,
        obs_o,
        yaw=-1.35,
        feet=((obs_o + V(-0.14, 0.0, 0.16), 10), (obs_o + V(0.14, 0.0, -0.16), 11)),
        id="bank_watcher",
        expression="surprised" if t >= T_CRACK - 0.1 else "determined",
    )

    # 7. River spray, mist & splash powder effects (NO snow!)
    fx = m.air
    # Subtle golden tropical mist drifting above the emerald river
    rng = np.random.default_rng(17)
    mist_x = rng.uniform(-11, 11, 28)
    mist_z = rng.uniform(-22, 10, 28)
    mist_y = 0.5 + 0.35 * np.sin(t * 0.7 + mist_x)
    fx.emit(np.column_stack([mist_x, mist_y, mist_z]), 1.6, 0.08, 2, rng.random(28))

    # Big comic splash plume erupting when squad & planks slam into emerald water!
    if T_SPLASH <= t < T_SPLASH + 2.8:
        age = (t - T_SPLASH) / 2.2
        if age < 1.0:
            fx.powder(V(0.8, 0.45, 0.3), age, 3.8)
            fx.powder(V(-1.4, 0.35, -0.2), max(0.0, age - 0.08), 3.1)
            fx.powder(V(2.5, 0.35, 0.6), max(0.0, age - 0.12), 2.8)
        # Sparkling water spray arcs
        dt = t - T_SPLASH
        n_sp = 44
        sr = np.random.default_rng(99)
        ang = sr.uniform(0, 2 * pi, n_sp)
        spd = sr.uniform(2.2, 6.4, n_sp)
        vy = sr.uniform(4.5, 8.8, n_sp)
        sx = 0.6 + np.cos(ang) * spd * dt
        sz = 0.2 + np.sin(ang) * spd * dt * 0.65
        sy = np.maximum(-1.0, 0.2 + vy * dt - 4.9 * dt * dt)
        alive = sy > 0.0
        if alive.any():
            fx.emit(np.column_stack([sx[alive], sy[alive], sz[alive]]), 0.16, 0.75 * max(0.0, 1.0 - dt / 2.2), 1, sr.random(int(alive.sum())))


# Smooth cinematic camera tracking brief.md cues exactly!
collapse = Shot(
    "collapse",
    0.0,
    [
        # Start wide-ish 3/4 on swaying deck; Rajan + squad + palms + bridge clearly readable
        (-0.5, (4.8, 6.5, 11.4), (0.2, 5.7, 0.1), 46, 0.0),
        (0.0, (4.6, 6.4, 10.6), (0.3, 5.65, 0.2), 45, 0.0),
        # "Louder!" (1.270s) — push closer, slight energetic bank
        (1.27, (3.4, 6.0, 7.6), (0.7, 5.95, 0.4), 43, -2.0),
        # "start leaping" (3.066s) — tilt down slightly to show hopping brass drums clearly
        (3.15, (3.9, 6.1, 8.8), (0.6, 5.5, 0.3), 46, 1.8),
        # "Crack!" (4.573s) — whip right-up toward snapping right pylon anchor
        (4.57, (5.8, 7.6, 13.0), (10.6, 10.2, 1.8), 46, -2.0),
        # "snaps sky-high" (5.556s) — frame the heroic recoiling rope whip cleanly center-screen!
        (5.75, (5.4, 8.2, 16.2), (7.6, 10.8, 1.6), 52, -1.0),
        # "drop into the emerald river" (7.431 -> 7.927s) — sweep down beside plunging deck
        (7.55, (5.2, 5.4, 12.6), (0.8, 2.7, 0.2), 48, 1.0),
        # "splashes down drum-first." (8.450 -> 10.800s) — waist-deep Rajan & bobbing brass drums cleanly framed!
        (9.20, (4.8, 2.4, 9.6), (0.95, 0.95, 0.35), 46, 0.0),
        (10.80, (4.5, 2.25, 9.2), (0.95, 0.90, 0.35), 45, 0.0),
        (11.30, (4.4, 2.2, 9.0), (0.95, 0.88, 0.35), 45, 0.0),
    ],
    light="dawn",
    shadow=((0.0, 3.5, 0.0), 22.0),
    sd=0.22,
    fast=((4.2, 6.8),),
    rush=((4.4, 5.4),),
    rim=1,
)

shader = (Path(__file__).resolve().parent / "kerala.glsl").read_text(encoding="utf-8")

scene = Scene(
    length=LENGTH,
    fps=30,
    shots=[collapse],
    world=world,
    animate=animate,
    cast=(rajan, drummer_a, drummer_b),
    cues=[
        (0.0, "rumble"),
        (0.5, "thump"),
        (1.0, "thump"),
        (1.5, "thump"),
        (2.0, "thump"),
        (2.5, "thump"),
        (3.0, "thump"),
        (3.5, "thump"),
        (4.0, "thump"),
        (T_CRACK, "crack"),
        (T_SNAP, "wind"),
        (T_DROP, "rumble"),
        (T_SPLASH, "thump"),
        (T_SPLASH + 0.15, "wind"),
    ],
    audio_start=AUDIO_START,
    shader=shader,
    signs=("BREAK STEP", "CHAYAKADA", "TEMPLE"),
)
