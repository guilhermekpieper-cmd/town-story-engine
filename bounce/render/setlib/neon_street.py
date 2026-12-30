"""neon_street: rua a noite, chao molhado, postes quentes, janelas acesas e rastros de pegadas que brilham."""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat, plane, point


def _oval(vs, fs, cx, cy, rx, ry, z):
    o, n = len(vs), 14
    vs += [(cx + rx * math.cos(6.2832 * i / n), cy + ry * math.sin(6.2832 * i / n), z) for i in range(n)]
    fs.append(tuple(range(o, o + n)))


def _print_shape(vs, fs, x, y, side, z=0.19):
    """Uma pegada apontando para +x: sola + calcanhar arredondados."""
    yy = y + 0.42 * side
    _oval(vs, fs, x + 0.22, yy, 0.40, 0.23, z)
    _oval(vs, fs, x - 0.34, yy, 0.20, 0.17, z)


def build(rng, lk):
    road = mat("ns_wet_road", "#10121c", 0.07, spec=0.8)
    walk = mat("ns_wet_walk", "#232a3d", 0.22, spec=0.7)
    joint = mat("ns_joint", "#0c0f1a", 0.8)
    plane("ns_road", -900, -900, 900, 900, 0.0, road)
    G = Batch("ns_ground")
    G.box((0, 0.25, 0.08), (900.0, 9.5, 0.16), walk)
    for k in range(-60, 61):
        G.box((k * 5.0, 0.25, 0.165), (0.1, 9.5, 0.012), joint)
    G.box((0, 5.2, 0.14), (900.0, 0.45, 0.28), mat("ns_curb", "#4a5170", 0.4))
    G.build()

    for name, color, y, x0, step, power in (("blue", "#35e6ff", 0.9, -60.0, 1.7, 3.2),
                                            ("green", "#45ff7a", -2.3, -59.2, 1.9, 2.6),
                                            ("red", "#ff3355", 3.4, -58.4, 2.1, 2.8)):
        m = emit_mat("ns_print_" + name, color, power)
        x, side, vs, fs = x0, 1, [], []
        while x < 60.0:
            _print_shape(vs, fs, x, y + 0.18 * math.sin(x * 0.21), side)
            x, side = x + step, -side
        me = bpy.data.meshes.new("ns_prints_" + name)
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))

    walls = [mat("ns_wall%d" % i, c, 0.75) for i, c in enumerate(("#2a2440", "#3a2a3c", "#1f2c44", "#33253a"))]
    beam = mat("ns_beam", "#0d0b16", 0.8)
    roof = mat("ns_roof", "#141022", 0.8)
    warm = emit_mat("ns_win_warm", "#ffb35c", 2.4)
    cool = emit_mat("ns_win_cool", "#6fb8ff", 1.8)
    pink = emit_mat("ns_win_pink", "#ff6fae", 1.6)
    H = Batch("ns_houses")
    for i, x in enumerate(range(-112, 113, 16)):
        h = 14.0 + rng.uniform(-2, 5)
        y0 = -12.0
        H.box((x, y0 - 6, h / 2), (15.0, 12.0, h), walls[i % 4])
        H.box((x, y0 - 6, h + 0.5), (16.0, 13.0, 1.0), roof)
        H.box((x, y0 + 0.1, 6.4), (15.0, 0.3, 0.5), beam)
        for dx in (-7.4, -2.5, 2.5, 7.4):
            H.box((x + dx, y0 + 0.1, h / 2), (0.35, 0.3, h), beam)
        for row, z in enumerate((3.4, 9.4)):
            for dx in (-5.0, 0.0, 5.0):
                lit = rng.random()
                if lit < 0.6:
                    H.box((x + dx, y0 + 0.2, z), (2.6, 0.15, 2.8 if row else 3.4), warm if lit < 0.42 else (cool if lit < 0.52 else pink))
                    H.box((x + dx, y0 + 0.32, z), (0.18, 0.1, 3.4), beam)
                    H.box((x + dx, y0 + 0.32, z), (2.6, 0.1, 0.18), beam)
    H.build()

    pole = mat("ns_pole", "#0e0f18", 0.35)
    lamp = emit_mat("ns_lamp", "#ffd79a", 7.0)
    L = Batch("ns_lamps")
    for x in range(-78, 79, 13):
        L.box((x, -3.9, 4.5), (0.4, 0.4, 9.0), pole)
        L.box((x, -3.9, 9.6), (1.0, 1.0, 1.4), lamp)
        L.box((x, -3.9, 10.45), (1.5, 1.5, 0.3), pole)
        if abs(x) <= 40:
            point((x, -3.2, 9.2), "#ffb860", energy=900.0, radius=0.6)
    L.build()
    for x, color in ((-12.0, "#35e6ff"), (8.0, "#35e6ff"), (-2.0, "#45ff7a")):
        point((x, 0.8, 0.8), color, energy=120.0, radius=2.0)      # as pegadas iluminam quem passa

    trunk = mat("ns_trunk", "#241622", 0.9)
    leaf = mat("ns_blossom", "#d965b8", 0.7, emit=0.35)
    T = Batch("ns_trees")
    for x in range(-72, 73, 24):
        T.box((x + 6, -7.0, 3.0), (0.8, 0.8, 6.0), trunk)
        for _ in range(14):
            T.box((x + 6 + rng.uniform(-2.2, 2.2), -7.0 + rng.uniform(-1.6, 1.6), 7.0 + rng.uniform(-1.4, 1.8)),
                  (1.9, 1.9, 1.7), leaf, yaw=rng.uniform(0, 90))
    T.build()

    dots = [emit_mat("ns_dot_b", "#8ff3ff", 6.0), emit_mat("ns_dot_w", "#ffe6b0", 5.0)]
    D = Batch("ns_dots")                                             # poeira de luz no ar
    for i in range(260):
        D.box((rng.uniform(-45, 45), rng.uniform(-6, 4), rng.uniform(0.4, 7.0) ** 1.0), (0.07, 0.07, 0.07), dots[i % 2])
    D.build()
