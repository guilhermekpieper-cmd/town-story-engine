"""neon_street: rua a noite, chao molhado, postes quentes, janelas acesas e rastros de pegadas que brilham."""
import math

import bpy

import sets as S
import sets_school as K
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

    # ---- lojas no terreo: vitrine, toldo listrado e placa luminosa
    shops = (("SWEET TOOTH", "#ff4f9a"), ("BOOK NOOK", "#35e6ff"), ("NOODLES", "#ffb02e"), ("TOY BOX", "#7dff6a"),
             ("BAKERY", "#ff7a45"), ("ARCADE", "#b56bff"), ("PET SHOP", "#45d9ff"), ("FLOWERS", "#ff5d6c"))
    F = Batch("ns_shops")
    white = mat("ns_awn_white", "#e9e6f5", 0.6)
    frame = mat("ns_shop_frame", "#0d0b16", 0.6)
    glass = emit_mat("ns_glass", "#ffd9a0", 1.25)
    goods = [mat("ns_item%d" % i, c, 0.6) for i, c in enumerate(("#c2417a", "#2f7fb5", "#d98a2b", "#4d9e4a", "#7a4ab8"))]
    for i, x in enumerate(range(-56, 57, 16)):
        name, color = shops[i % len(shops)]
        glow, sign = emit_mat("ns_shop%d" % i, color, 3.0), mat("ns_sign%d" % i, "#0b0a14", 0.5)
        awn = mat("ns_awn%d" % i, color, 0.6)
        F.box((x, -11.55, 2.6), (11.0, 0.3, 4.6), frame)
        F.box((x, -11.35, 2.6), (10.2, 0.1, 4.0), glass)
        for dx in (-3.4, 0.0, 3.4):
            F.box((x + dx, -11.25, 2.6), (0.2, 0.1, 4.0), frame)
        for j in range(12):                                    # mercadoria na vitrine
            F.box((x - 4.6 + j * 0.84, -11.22, 1.0 + 0.3 * rng.random()), (0.5, 0.1, 0.5 + 0.7 * rng.random()),
                  rng.choice(goods))
        for j in range(12):                                    # toldo
            F.box((x - 5.0 + j * 0.91, -10.75, 5.2), (0.91, 1.7, 0.35), awn if j % 2 else white)
        F.box((x, -11.3, 6.55), (10.6, 0.4, 1.8), sign)
        for z in (5.62, 7.48):
            F.box((x, -11.05, z), (10.6, 0.12, 0.14), glow)
        K.text(name, (x, -10.98, 6.55), 1.15, color, emit=4.0)
    F.build()
    # ---- carros estacionados, bancos, caixas de correio
    tyre, win = mat("ns_tyre", "#08080c", 0.6), mat("ns_carwin", "#0e1830", 0.05, spec=0.9)
    head, tail = emit_mat("ns_head", "#fff2c4", 6.0), emit_mat("ns_tail", "#ff2f45", 5.0)
    for i, (x, c) in enumerate(((-34.0, "#b0233a"), (-15.0, "#1f5fbf"), (19.0, "#c98a1a"), (37.0, "#2f8f6a"))):
        body = mat("ns_car%d" % i, c, 0.18, spec=0.8)
        V = Batch("ns_car%d" % i)
        V.box((x, -6.2, 1.25), (7.6, 3.4, 1.4), body)
        V.box((x - 0.5, -6.2, 2.55), (4.2, 3.2, 1.3), body)
        V.box((x - 0.5, -4.57, 2.6), (3.6, 0.1, 0.9), win)
        for dx in (-2.5, 2.5):
            V.box((x + dx, -4.55, 0.65), (1.4, 0.5, 1.3), tyre)
        V.box((x + 3.85, -5.2, 1.4), (0.1, 0.7, 0.4), head)
        V.box((x - 3.85, -5.2, 1.4), (0.1, 0.7, 0.4), tail)
        S.occluder(list(V.build() or []))
    V = Batch("ns_street_things")
    wood = mat("ns_wood", "#6b3f2a", 0.7)
    for x in (-24.0, 27.0):
        V.box((x, -4.0, 1.1), (4.0, 1.0, 0.25), wood)
        V.box((x, -4.45, 2.0), (4.0, 0.2, 0.9), wood)
        for dx in (-1.7, 1.7):
            V.box((x + dx, -4.0, 0.6), (0.2, 0.9, 1.0), frame)
    mail = mat("ns_mail", "#2456c9", 0.3)
    for x in (-46.0, 45.0):
        V.box((x, -4.1, 1.5), (1.2, 1.0, 1.8), mail)
        V.box((x, -4.1, 0.45), (0.25, 0.25, 0.5), frame)
    V.build()
    # ---- lua e predios ao fundo
    M = Batch("ns_far")
    M.box((-70.0, -80.0, 62.0), (11.0, 0.5, 11.0), emit_mat("ns_moon", "#dfe8ff", 4.0))
    far = mat("ns_far_wall", "#171a3d", 0.9)
    dot = emit_mat("ns_far_win", "#ffcf7a", 2.0)
    for x in range(-150, 151, 13):
        h = rng.uniform(18, 46)
        M.box((x + rng.uniform(-3, 3), -48.0, h / 2), (10.0, 6.0, h), far)
        for _ in range(12):
            M.box((x + rng.uniform(-4, 4), -44.8, rng.uniform(12, h - 1)), (0.9, 0.1, 1.2), dot)
    M.build()

    lines = Batch("ns_road_lines")                                   # faixas e faixa de pedestre no asfalto
    yellow, chalk = emit_mat("ns_line_y", "#e8b92e", 0.7), emit_mat("ns_line_w", "#aeb9e8", 0.55)
    for x in range(-150, 151, 7):
        lines.box((x, 13.0, 0.02), (3.8, 0.35, 0.02), yellow)
        lines.box((x, 21.0, 0.02), (7.0, 0.25, 0.02), chalk)
    for k in range(9):
        lines.box((10.0, 6.6 + k * 1.5, 0.02), (5.0, 0.75, 0.02), chalk)
    lines.box((0.0, 26.0, 0.2), (900.0, 7.0, 0.3), mat("ns_far_walk", "#232a3d", 0.25, spec=0.7))
    lines.build()
