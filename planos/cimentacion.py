from lib import *
from shapely.geometry import box


def legend(msp, x, y, lines, h=0.11):
    for i, (n, t) in enumerate(lines):
        c = (x + 0.15, y - i * 0.34)
        if n != '':
            msp.add_circle(c, 0.13, dxfattribs={'layer': 'SIMBOLOS'})
            txt(msp, str(n), c, h=0.13, layer='SIMBOLOS')
        txt(msp, t, (x + 0.4, y - i * 0.34), h=h, align='MIDDLE_LEFT')


def detalle_zapata_corrida(msp, ox, oy, k=2.0, b=0.80):
    d = Det(msp, ox, oy, k)
    txt(msp, 'DETALLE ZC-1 / ZC-2 (corte)', (ox, oy + 1.9), h=0.16)
    txt(msp, 'S/E', (ox, oy + 1.62), h=0.12)
    hb = b / 2
    d.rect(-0.60, -0.10, 0.60, 0.0, 'ACABADOS')                 # firme + piso
    d.rect(-0.07, -1.10, 0.07, 0.0, 'MUROS')                    # muro de arranque
    d.rect(-0.07, -1.30, 0.07, -1.10, 'TRABE')                  # dala de desplante
    d.rect(-hb, -1.50, hb, -1.30, 'ZAPATA')                     # zapata
    d.rect(-hb - 0.05, -1.55, hb + 0.05, -1.50, 'ZAPATA')       # plantilla
    d.line(-hb - 0.35, -1.55, hb + 0.35, -1.55, 'FONDO')
    for x in (-hb + 0.075, -hb / 2 + 0.03, hb / 2 - 0.03, hb - 0.075):
        d.bar(x, -1.455)
    d.poly([(-hb + 0.05, -1.34), (-hb + 0.05, -1.47), (hb - 0.05, -1.47), (hb - 0.05, -1.34)], 'ARMADO')
    d.stirrup(-0.07, -1.30, 0.07, -1.10, 0.02)
    d.line(-0.04, -1.28, -0.04, 0.0, 'ARMADO')
    d.line(0.04, -1.28, 0.04, 0.0, 'ARMADO')
    # cotas (a la izquierda)
    d.hdim(-hb, hb, -1.60, -1.80)
    d.vdim(-1.50, -1.30, -hb, -hb - 0.30)
    d.vdim(-1.55, 0.0, -hb, -hb - 0.62)
    # llamadas (a la derecha)
    d.call(0.07, -0.50, 0.55, 0.15, 1)
    d.call(0.07, -1.20, 0.55, 0.10, 2)
    d.call(hb - 0.10, -1.40, 0.45, 0.0, 3)
    d.call(hb + 0.05, -1.525, 0.40, -0.12, 4)
    d.text('N.P.T. +-0.00', -hb - 0.70, 0.07, h=0.10, align='MIDDLE_RIGHT')
    d.text('N.D. -1.50', -hb - 0.70, -1.56, h=0.10, align='MIDDLE_RIGHT')
    legend(msp, ox - 1.9, oy - 3.95, [
        (1, 'Muro de tabique rojo 14 cm'),
        (2, 'DD 14x20: 4 #3 + est. #2 @ 20'),
        (3, 'ZC-1 b=0.80 / ZC-2 b=0.60, h=20:'),
        ('', '4 #3 long. + #3 @ 20 transversal'),
        (4, "Plantilla f'c=100, e=5 cm"),
    ])


def detalle_zapata_aislada(msp, ox, oy, k=2.0):
    d = Det(msp, ox, oy, k)
    txt(msp, 'DETALLE Z-1 / C-1 (corte)', (ox, oy + 1.9), h=0.16)
    txt(msp, 'S/E', (ox, oy + 1.62), h=0.12)
    d.rect(-0.60, -0.10, 0.60, 0.0, 'ACABADOS')
    d.rect(-0.125, -1.25, 0.125, 0.0, 'MUROS')            # columna 25x25
    d.rect(-0.50, -1.50, 0.50, -1.25, 'ZAPATA')
    d.rect(-0.55, -1.55, 0.55, -1.50, 'ZAPATA')
    d.line(-0.55, -1.55, 0.55, -1.55, 'FONDO')
    d.stirrup(-0.125, -1.25, 0.125, -0.10, 0.025)
    d.line(-0.09, -1.45, -0.09, 0.0, 'ARMADO')
    d.line(0.09, -1.45, 0.09, 0.0, 'ARMADO')
    d.poly([(-0.45, -1.30), (-0.45, -1.45), (0.45, -1.45), (0.45, -1.30)], 'ARMADO')
    d.hdim(-0.50, 0.50, -1.60, -1.80)
    d.vdim(-1.50, -1.25, -0.50, -0.80)
    d.vdim(-1.55, 0.0, -0.50, -1.10)
    d.call(0.125, -0.50, 0.55, 0.15, 1)
    d.call(0.40, -1.40, 0.35, 0.0, 2)
    d.call(0.55, -1.525, 0.20, -0.20, 3)
    d.text('N.P.T. +-0.00', -1.15, 0.07, h=0.10, align='MIDDLE_RIGHT')
    legend(msp, ox - 1.5, oy - 3.95, [
        (1, 'C-1: 25x25, 4 #4 + est. #2 @ 15'),
        (2, 'Z-1: 1.00 x 1.00 x 0.25 m'),
        ('', 'parrilla #4 @ 15 ambos sentidos'),
        (3, "Plantilla f'c=100, e=5 cm"),
    ])


def detalle_planta_z1(msp, ox, oy, k=2.0):
    pz = Det(msp, ox, oy, k)
    txt(msp, 'PLANTA Z-1 (armado)', (ox, oy + 1.45), h=0.16)
    txt(msp, 'S/E', (ox, oy + 1.17), h=0.12)
    pz.rect(-0.5, -0.5, 0.5, 0.5, 'ZAPATA')
    for i in range(-3, 4):
        pz.line(-0.45, i * 0.15, 0.45, i * 0.15, 'ARMADO')
        pz.line(i * 0.15, -0.45, i * 0.15, 0.45, 'ARMADO')
    pz.rect(-0.125, -0.125, 0.125, 0.125, 'MUROS', fill=(0, 0, 0))
    pz.hdim(-0.5, 0.5, -0.5, -0.75)
    pz.vdim(-0.5, 0.5, -0.5, -0.75)


def detalle_castillo(msp, ox1, ox2, oy, k=10):
    txt(msp, 'DETALLE K-1 (castillo)', (ox1, oy + 1.55), h=0.14)
    txt(msp, 'S/E', (ox1, oy + 1.30), h=0.12)
    d = Det(msp, ox1, oy, k)
    d.rect(-0.07, -0.07, 0.07, 0.07, 'CASTILLO')
    d.stirrup(-0.07, -0.07, 0.07, 0.07, 0.02)
    for (x, z) in ((-0.045, -0.045), (0.045, -0.045), (-0.045, 0.045), (0.045, 0.045)):
        d.bar(x, z)
    d.hdim(-0.07, 0.07, -0.07, -0.12)
    d.vdim(-0.07, 0.07, -0.07, -0.12)
    d.text('4 #3 + est. #2 @ 20', 0, -0.17, h=0.10)
    txt(msp, 'DETALLE DD / CL (cadena)', (ox2, oy + 1.55), h=0.14)
    txt(msp, 'S/E', (ox2, oy + 1.30), h=0.12)
    d2 = Det(msp, ox2, oy, k)
    d2.rect(-0.07, -0.10, 0.07, 0.10, 'TRABE')
    d2.stirrup(-0.07, -0.10, 0.07, 0.10, 0.02)
    for (x, z) in ((-0.045, -0.075), (0.045, -0.075), (-0.045, 0.075), (0.045, 0.075)):
        d2.bar(x, z)
    d2.hdim(-0.07, 0.07, -0.10, -0.15)
    d2.vdim(-0.10, 0.10, -0.07, -0.12)
    d2.text('4 #3 + est. #2 @ 20', 0, -0.20, h=0.10)


def build():
    doc = new_doc()
    msp = doc.modelspace()
    top = sheet(msp, 'PLANTA DE CIMENTACION', 'E-01', plan_title='PLANTA DE CIMENTACION')

    # ---- lote
    rect(msp, LOT_X0, -LOT_Y1, LOT_X1, -LOT_Y0, 'LOTE')
    txt(msp, 'LIMITE DE PREDIO 8.00 x 14.00', (3.9, -LOT_Y1 + 0.25), h=0.12, layer='LOTE')
    txt(msp, 'JARDIN', (7.1, 1.85), h=0.14, layer='VEGETACION')
    txt(msp, 'PATIO / COCHERA (N -0.80)', (6.3, -9.85), h=0.12, layer='VEGETACION')

    # ---- ejes
    axes_grid(msp, XA, YA, y_top=1.0, y_bot=-9.85)

    # ---- zapatas (primero, quedan debajo de los muros)
    zc1 = union_segs(G_WALLS, 0.80)
    zc2 = union_segs(WC_WALLS, 0.60).difference(zc1)
    draw_geom(msp, zc1, 'ZAPATA')
    draw_geom(msp, zc2, 'ZAPATA')
    # zapata aislada Z-1 bajo columna C-1 en (C, 3)
    cx, cy = XA['C'], YA[3]
    draw_geom(msp, box(cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5), 'ZAPATA')

    # ---- cadena de liga CL-1 (y = 4.75) entre muro A, columna C-1 y muro E
    cl = union_segs([(0, YA[3], XA['E'], YA[3])], 0.14)
    draw_geom(msp, cl, 'CADENA')

    # ---- muros (dala de desplante DD) y castillos
    muros = union_segs(G_WALLS + WC_WALLS)
    draw_geom(msp, muros, 'MUROS')
    for (x, y) in castillo_points(G_WALLS + WC_WALLS):
        c = P(x, y)
        txt(msp, 'K-1', (c[0] + 0.13, c[1] + 0.13), h=0.09, align='LEFT')
        solid_rect(msp, c[0] - 0.07, c[1] - 0.07, c[0] + 0.07, c[1] + 0.07, rgb=(0, 0, 0), layer='CASTILLO')
    # columna C-1
    c = P(cx, cy)
    rect(msp, c[0] - 0.125, c[1] - 0.125, c[0] + 0.125, c[1] + 0.125, 'CASTILLO')
    solid_rect(msp, c[0] - 0.125, c[1] - 0.125, c[0] + 0.125, c[1] + 0.125, rgb=(0, 0, 0), layer='CASTILLO')

    for (x1, y1, x2, y2), lab in [((0, 0, W, 0), 'ZC-1'), ((0, D, W, D), 'ZC-1'), ((0, 0, 0, D), 'ZC-1'),
                                  ((W, 0, W, D), 'ZC-1'), ((4.43, 4.75, 4.43, D), 'ZC-1'), ((4.43, 4.75, W, 4.75), 'ZC-1'),
                                  ((3.18, D, 3.18, 9.25), 'ZC-2')]:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        rot = 90 if x1 == x2 else 0
        off = (0.55, 0) if x1 == x2 else (0, -0.55)
        if x1 == x2 == W:
            off = (-0.55, 0)
        if (x1, y1, x2, y2) == (0, D, W, D):
            off = (0, 0.55)
        q = P(mx, my - 1.2 if (x1 == x2 and x1 in (0, W)) else my)
        txt(msp, lab, (q[0] + off[0], q[1] + off[1]), h=0.11, rot=rot)
    # ---- llamadas
    leader(msp, P(W - 0.38, 2.6), P(6.9, 3.1), 'ZC-1  b=0.80', h=0.12, side='left')
    leader(msp, P(4.43 + 0.3, 8.5), P(5.2, 8.5), 'ZC-2  b=0.60', h=0.12)
    leader(msp, P(cx + 0.35, cy + 0.35), P(2.0, 6.15), 'Z-1  1.00 x 1.00  (columna C-1)', h=0.12, side='left')
    leader(msp, P(1.9, cy), P(1.2, 3.85), 'CL-1 cadena de liga 14x20', h=0.12, side='left')
    leader(msp, P(0.0, 0.0), P(0.6, 0.6), 'K-1', h=0.12)
    leader(msp, P(5.4, 0.0), P(5.9, 0.75), 'DD  dala de desplante 14x20', h=0.12)
    txt(msp, 'CASA HABITACION', (3.9, -3.0), h=0.20, layer='TEXTO')
    txt(msp, '(muros de planta baja sobre zapatas corridas)', (3.9, -3.35), h=0.11)

    # ---- acotación (como la plantilla)
    acotar_planta(msp)

    north_arrow(msp, (8.6, -12.6), 0.35)
    corte_mark(msp)

    # ---- detalles
    detalle_zapata_corrida(msp, 12.4, 1.0, 2.0, 0.80)
    detalle_zapata_aislada(msp, 16.4, 1.0, 2.0)
    detalle_planta_z1(msp, 11.6, -8.0, 2.0)
    detalle_castillo(msp, 14.6, 17.0, -8.0, 10)

    # ---- notas
    bx0 = 10.4
    notes(msp, [
        '1. Cotas en metros; niveles en metros.',
        '2. N.P.T. (+-0.00) = nivel de piso terminado de planta baja.',
        '3. Nivel de desplante (fondo de zapata) N.D. = -1.50 m.',
        "4. Concreto f'c = 200 kg/cm2 (zapatas, dalas, castillos).",
        "    Plantilla f'c = 100 kg/cm2, e = 5 cm.",
        '5. Acero fy = 4200 kg/cm2. Recubrimiento: 5 cm en zapatas,',
        '    2 cm en castillos y cadenas.',
        '6. Muros de tabique rojo recocido de 14 cm de espesor.',
        '7. Capacidad de carga del terreno supuesta: 10 ton/m2.',
        '8. Dimensiones propuestas para proyecto escolar; no',
        '    sustituyen el calculo de un ingeniero estructurista.',
    ], bx0, -10.9)

    # simbología (dentro del recuadro SIMBOLOGIA de la franja de la plantilla)
    sx, sy = STRIP_X0 + 0.15, -2.0
    items = [
        ('zap', 'Zapata corrida ZC-1 / ZC-2'),
        ('mur', 'Muro 14 cm sobre dala DD'),
        ('cas', 'Castillo K-1 14x14'),
        ('col', 'Columna C-1 25x25 / Z-1'),
        ('cad', 'Cadena de liga CL-1 14x20'),
    ]
    for i, (kind, label) in enumerate(items):
        yy = sy - 0.45 - i * 0.42
        if kind == 'zap':
            rect(msp, sx, yy - 0.08, sx + 0.5, yy + 0.08, 'ZAPATA')
        elif kind == 'mur':
            rect(msp, sx, yy - 0.05, sx + 0.5, yy + 0.05, 'MUROS')
        elif kind == 'cas':
            solid_rect(msp, sx + 0.18, yy - 0.07, sx + 0.32, yy + 0.07, (0, 0, 0), 'CASTILLO')
        elif kind == 'col':
            solid_rect(msp, sx + 0.15, yy - 0.125, sx + 0.35, yy + 0.125, (0, 0, 0), 'CASTILLO')
        else:
            rect(msp, sx, yy - 0.05, sx + 0.5, yy + 0.05, 'CADENA')
        txt(msp, label, (sx + 0.65, yy), h=0.1, align='MIDDLE_LEFT')
    return doc
