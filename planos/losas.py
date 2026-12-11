from lib import *
from cimentacion import legend
from shapely.geometry import box

SLAB_RECT = (-T / 2, -T / 2, W + T / 2, D + T / 2)   # contorno exterior de losa (coord. de planta)


def common_frame(msp, titulo, clave, show_wc=True):
    top = sheet(msp, titulo, clave, plan_title=titulo)
    rect(msp, LOT_X0, -LOT_Y1, LOT_X1, -LOT_Y0, 'LOTE')
    axes_grid(msp, XA, YA, y_top=1.0, y_bot=-9.85)
    acotar_planta(msp)
    north_arrow(msp, (8.6, -12.6), 0.35)
    txt(msp, 'JARDIN', (7.1, 1.85), h=0.14, layer='VEGETACION')
    corte_mark(msp)


def draw_bar(msp, a, b, layer='ARMADO', hook=0.08):
    """varilla de muestra con ganchos; a,b en coord. de planta"""
    (x1, y1), (x2, y2) = a, b
    pts = []
    if abs(y1 - y2) < 1e-9:
        pts = [P(x1, y1 - hook), P(x1, y1), P(x2, y2), P(x2, y2 - hook)]
    else:
        pts = [P(x1 - hook, y1), P(x1, y1), P(x2, y2), P(x2 - hook, y2)]
    msp.add_lwpolyline(pts, dxfattribs={'layer': layer})


def draw_baston(msp, a, b):
    (x1, y1), (x2, y2) = a, b
    msp.add_line(P(x1, y1), P(x2, y2), dxfattribs={'layer': 'ARMADO', 'linetype': 'DASHED'})


def beam(msp, seg, b, label, lpos, rot=0):
    g = union_segs([seg], b)
    draw_geom(msp, g, 'TRABE')
    txt(msp, label, P(*lpos), h=0.12, rot=rot, layer='TRABE')


def hueco(msp, x0, y0, x1, y1, label_lines):
    a, b = P(x0, y0), P(x1, y1)
    rect(msp, a[0], a[1], b[0], b[1], 'LOSA')
    line(msp, a, b, 'LOSA')
    line(msp, (a[0], b[1]), (b[0], a[1]), 'LOSA')


def detalle_trabe(msp, ox, oy, k=4.0):
    txt(msp, 'SECCION TRABES T-1/2/3', (ox, 3.3), h=0.14)
    txt(msp, 'S/E', (ox, 3.02), h=0.12)
    d = Det(msp, ox, oy, k)
    d.rect(-0.10, -0.20, 0.10, 0.20, 'TRABE')                      # 20 x 40
    d.rect(-0.45, 0.08, 0.45, 0.20, 'LOSA')                         # losa e=12
    d.line(-0.10, 0.08, -0.10, 0.20, 'LOSA')
    d.stirrup(-0.10, -0.20, 0.10, 0.08, 0.025)
    for x in (-0.065, 0.0, 0.065):
        d.bar(x, -0.165)
    for x in (-0.065, 0.065):
        d.bar(x, 0.045)
    d.hdim(-0.10, 0.10, -0.20, -0.27)
    d.vdim(-0.20, 0.20, -0.10, -0.24)
    d.call(0.0, -0.165, 0.45, -0.12, 1)
    d.call(0.065, 0.045, 0.50, 0.10, 2)
    d.call(0.10, -0.05, 0.55, -0.02, 3)
    legend(msp, ox - 1.7, oy - 0.27 * k - 0.55, [
        (1, 'Lecho inferior 3 #5'),
        (2, 'Lecho superior 2 #4 (porta-estribos)'),
        (3, 'Estribos #2 @ 15 cm'),
    ])


def detalle_losa_muro(msp, ox, oy, k=3.5, roof=False):
    ttl = 'SECCION LOSA-MURO (AZOTEA)' if roof else 'SECCION LOSA-MURO (ENTREPISO)'
    txt(msp, ttl, (ox, 3.3), h=0.14)
    txt(msp, 'S/E', (ox, 3.02), h=0.12)
    d = Det(msp, ox, oy, k)
    # muro inferior 14 cm
    d.rect(-0.07, -0.50, 0.07, 0.0, 'MUROS')
    # cadena de cerramiento 14 x 20 (bajo losa)
    d.rect(-0.07, -0.20, 0.07, 0.0, 'TRABE')
    # losa 12 cm
    d.rect(-0.07, 0.0, 0.80, 0.12, 'LOSA')
    # relleno + acabados
    if roof:
        d.rect(-0.07, 0.12, 0.80, 0.29, 'RELLENO')                 # relleno tezontle (17)
        d.rect(-0.07, 0.29, 0.80, 0.34, 'ACABADOS')                # enladrillado + entortado (5)
        d.rect(-0.07, 0.34, 0.80, 0.35, 'ACABADOS')                # lechada / impermeable (1)
        d.rect(-0.07, 0.12, 0.07, 0.95, 'MUROS')                   # pretil 14 x 60 (a 0.35 -> 0.95)
        d.rect(-0.10, 0.95, 0.10, 0.98, 'ACABADOS')                # albardilla
    else:
        d.rect(-0.07, 0.12, 0.80, 0.32, 'RELLENO')                 # relleno / firme (20)
        d.rect(-0.07, 0.32, 0.80, 0.35, 'ACABADOS')                # piso + mortero (3)
        d.rect(-0.07, 0.12, 0.07, 0.50, 'MUROS')                   # muro superior
    # armado
    d.poly([(0.0, 0.025), (0.74, 0.025)], 'ARMADO')               # lecho inferior
    d.poly([(0.0, 0.10), (0.0, 0.075), (0.45, 0.075)], 'ARMADO')   # bastón
    for x in (-0.04, 0.04):
        d.bar(x, -0.17)
        d.bar(x, -0.03)
    d.hdim(-0.07, 0.07, -0.50, -0.58)
    d.vdim(0.0, 0.12, 0.80, 0.95)
    d.vdim(0.12, 0.35, 0.80, 0.95)
    d.vdim(0.0, 0.35, 0.80, 1.15)
    d.call(0.50, 0.05, 0.45, -0.10, 1)
    d.call(0.20, 0.075, 0.45, 0.10, 2)
    d.call(0.0, -0.10, -0.55, -0.15, 3)
    d.call(0.50, 0.22, 0.45, 0.30, 4)
    if roof:
        d.call(0.50, 0.315, 0.45, 0.55, 5)
        d.call(0.0, 0.70, -0.55, 0.30, 6)
    lines = [
        (1, 'Losa maciza e = 12 cm, lecho inferior #3 @ 15'),
        (2, 'Bastones #3 @ 30 (L = 1/4 del claro)'),
        (3, 'Cadena de cerramiento CC 14x20: 4 #3 + est #2 @ 20'),
    ]
    if roof:
        lines += [(4, 'Relleno de tezontle (pendiente 2%), prom. 17 cm'),
                  (5, 'Enladrillado + entortado + lechada de cemento / impermeabilizante'),
                  (6, 'Pretil de tabique 14 cm, h = 0.60 m sobre losa, con albardilla')]
    else:
        lines += [(4, 'Relleno de tezontle / firme 20 cm'),
                  ('', 'Piso con mortero 3 cm (espesor total entrepiso 0.35 m)')]
    legend(msp, ox - 1.7, oy - 0.58 * k - 0.6, lines)


def tabla_losas(msp, x, y, rows, title='CUADRO DE ARMADO DE LOSAS'):
    txt(msp, title, (x, y), h=0.16, align='LEFT')
    line(msp, (x, y - 0.14), (x + 5.4, y - 0.14), 'MARCO')
    cols = [0.0, 0.7, 1.6, 3.5]
    hdr = ['LOSA', 'CLARO (m)', 'LECHO INFERIOR', 'BASTONES / OBS.']
    cols = [0.0, 0.65, 1.55, 3.45]
    for c, hh in zip(cols, hdr):
        txt(msp, hh, (x + c, y - 0.40), h=0.10, align='LEFT')
    line(msp, (x, y - 0.55), (x + 5.4, y - 0.55), 'MARCO')
    for i, r in enumerate(rows):
        for c, v in zip(cols, r):
            txt(msp, v, (x + c, y - 0.78 - i * 0.30), h=0.10, align='LEFT')


# ===================================================================== ENTREPISO
def entrepiso():
    doc = new_doc()
    msp = doc.modelspace()
    common_frame(msp, 'LOSA DE ENTREPISO', 'E-02')

    # muros de planta baja (apoyo), a trazos
    draw_geom(msp, union_segs(G_WALLS + WC_WALLS), 'MUROS_INF')
    # contorno de losa
    x0, y0, x1, y1 = SLAB_RECT
    rect(msp, x0, -y1, x1, -y0, 'LOSA')
    # losa del baño (nivel +1.35)
    rect(msp, 3.18 - T / 2, -D, 4.43 + T / 2, -(9.25 + T / 2), 'LOSA')
    txt(msp, 'LB-1', P(3.805, 8.55), h=0.14, layer='LOSA')
    txt(msp, 'e=10, N+1.35', P(3.805, 8.30), h=0.09)
    txt(msp, '#3 @ 20 amb. sent.', P(3.805, 8.80), h=0.09)

    # trabes
    beam(msp, (3.18, 0, 3.18, 4.75), 0.20, 'T-1  20x40', (3.18 - 0.28, 3.95), rot=90)
    beam(msp, (4.43, 0, 4.43, 4.75), 0.20, 'T-2  20x40', (4.43 + 0.28, 3.95), rot=90)
    beam(msp, (0, 4.75, 4.43, 4.75), 0.20, 'T-3  20x40', (1.6, 4.75 - 0.22))
    # columna C-1
    c = P(3.18, 4.75)
    solid_rect(msp, c[0] - 0.125, c[1] - 0.125, c[0] + 0.125, c[1] + 0.125, (0, 0, 0), 'CASTILLO')
    leader(msp, (c[0] + 0.1, c[1] - 0.1), P(3.95, 5.35), 'C-1 25x25', h=0.11)

    # muros divisorios de planta alta (sobre losa) -> trazo fino
    for s in [(0, 1.62, 3.18, 1.62), (0, 3.25, 3.18, 3.25), (4.43, 3.25, W, 3.25)]:
        msp.add_line(P(s[0] + 0.07, s[1]), P(s[2] - 0.07, s[3]), dxfattribs={'layer': 'MUROS_INF', 'linetype': 'DASHDOT'})
    txt(msp, 'muro divisorio de planta alta', P(0.15, 3.12), h=0.08, align='MIDDLE_LEFT')
    txt(msp, '(refuerzo 2 #3 L=1.20 bajo muro)', P(0.15, 2.97), h=0.08, align='MIDDLE_LEFT')

    # hueco de escalera
    hueco(msp, 0.07, 5.0, 3.11, 6.0, None)
    txt(msp, 'HUECO DE ESCALERA', P(1.6, 5.60), h=0.14, layer='LOSA')
    txt(msp, '3.04 x 1.00 m', P(1.6, 5.35), h=0.11)
    txt(msp, 'refuerzo perimetral 2 #4', P(1.6, 5.15), h=0.09)

    # paneles: etiquetas y armado
    def label(cx, cy, l1, l2, l3=None, rot=0):
        txt(msp, l1, P(cx, cy), h=0.20, layer='LOSA', rot=rot)
        txt(msp, l2, P(cx, cy - 0.28 if rot == 0 else cy), h=0.11, rot=rot)
        if l3:
            txt(msp, l3, P(cx, cy - 0.50 if rot == 0 else cy), h=0.11, rot=rot)

    label(1.59, 2.50, 'L-1', 'e = 12  #3 @ 15 ambos sentidos')
    label(6.15, 1.45, 'L-3', 'e = 12  #3 @ 15 ambos sentidos')
    txt(msp, 'L-2', P(3.805 + 0.12, 2.375), h=0.20, layer='LOSA', rot=90)
    txt(msp, 'e = 12  #3 @ 20 (x)  #3 @ 30 (y)', P(3.805 - 0.15, 2.375), h=0.10, rot=90)
    label(5.9, 6.3, 'L-4', 'e = 12  #3 @ 15 (dir. y) / #3 @ 25 (dir. x)')

    # varillas de muestra
    draw_bar(msp, (0.2, 0.6), (3.0, 0.6))              # L-1 dir x
    draw_bar(msp, (0.45, 0.25), (0.45, 4.55))          # L-1 dir y
    draw_baston(msp, (2.5, 0.9), (3.18 + 0.4, 0.9))    # bastón sobre T-1
    draw_bar(msp, (4.6, 0.6), (7.7, 0.6))              # L-3 dir x
    draw_bar(msp, (7.45, 0.25), (7.45, 4.55))          # L-3 dir y
    draw_baston(msp, (4.43 - 0.4, 0.9), (4.43 + 0.5, 0.9))
    draw_bar(msp, (3.40, 0.3), (4.27, 0.3))            # L-2 dir x
    draw_bar(msp, (4.8, 5.05), (4.8, 7.65))            # L-4 dir y
    draw_bar(msp, (3.35, 7.2), (7.7, 7.2))             # L-4 dir x
    draw_baston(msp, (0.1, 4.6), (0.1, 4.75 + 0.9))
    leader(msp, P(1.5, 0.6), P(1.5, 1.02), '#3 @ 15', h=0.09)
    leader(msp, P(0.45, 4.2), P(0.9, 4.2), '#3 @ 15', h=0.09)
    leader(msp, P(2.9, 0.9), P(2.9, 1.25), 'bastones #3 @ 30', h=0.09, side='left')

    # CC en perímetro
    txt(msp, 'CC cadena de cerramiento 14x20 sobre todos los muros de carga', P(3.3, -1.75), h=0.10)

    # ----- panel derecho: detalles
    detalle_trabe(msp, 11.6, 1.6, 4.0)
    detalle_losa_muro(msp, 14.6, 0.9, 3.5, roof=False)
    tabla_losas(msp, 10.0, -6.4, [
        ('L-1', '3.18x4.75', '#3 @ 15 ambos sent.', 'bast. #3 @ 30 s/T-1, T-3'),
        ('L-2', '1.25x4.75', '#3 @ 20 (x)', 'temp. #3 @ 30 (y)'),
        ('L-3', '3.43x4.75', '#3 @ 15 ambos sent.', 'bast. #3 @ 30 s/T-2'),
        ('L-4', '7.86x3.00', '#3 @ 15 (y)', '#3 @ 25 (x); hueco 2 #4'),
        ('LB-1', '1.25x1.50', '#3 @ 20 ambos sent.', 'e=10 cm, N+1.35'),
    ])
    notes(msp, [
        '1. Cotas en metros. Espesor total de entrepiso = 0.35 m',
        '    (losa 12 + relleno 20 + piso 3), nivel superior N+2.55.',
        '2. Concreto f\'c = 200 kg/cm2; acero fy = 4200 kg/cm2.',
        '3. Recubrimiento libre: 2 cm en losa, 2.5 cm en trabes.',
        '4. Armado de losas: lecho inferior en todo el tablero;',
        '    bastones sobre apoyos continuos (trabes y muros).',
        '5. T-1, T-2 sostienen los muros de planta alta sobre la',
        '    sala (ejes C y E). C-1 apoya sobre zapata aislada Z-1.',
        '6. Dimensiones propuestas para proyecto escolar; no',
        '    sustituyen el calculo de un ingeniero estructurista.',
    ], 10.0, -9.7)
    return doc


# ===================================================================== AZOTEA
def azotea():
    doc = new_doc()
    msp = doc.modelspace()
    common_frame(msp, 'LOSA DE AZOTEA', 'E-03')

    # muros de planta alta (apoyo), a trazos
    draw_geom(msp, union_segs(U_WALLS), 'MUROS_INF')
    x0, y0, x1, y1 = SLAB_RECT
    # pretil perimetral (14 cm) -> doble línea gruesa sobre el contorno de losa
    rect(msp, x0, -y1, x1, -y0, 'LOSA')
    rect(msp, x0 + T, -(y1 - T), x1 - T, -(y0 + T), 'LOSA')

    # pérgola / cubierta traslúcida sobre escalera y estar (x 0..E, y 4.75..7.75)
    px0, px1, py0, py1 = 0.07, 4.43, 4.75, D - 0.07
    rect(msp, px0, -py1, px1, -py0, 'MOBILIARIO')
    n = int((px1 - px0) / 0.45)
    for i in range(1, n + 1):
        xx = px0 + i * (px1 - px0) / (n + 1)
        line(msp, (xx, -py0), (xx, -py1), 'MOBILIARIO')
    txt(msp, 'PERGOLA / CUBIERTA TRASLUCIDA', P(2.25, 6.55), h=0.13)
    txt(msp, 'sobre escalera y estar (estructura ligera, pend. 2%)', P(2.25, 6.30), h=0.10)

    # trabe TR-1 (x = 4.43, y 4.75 -> 7.75)
    beam(msp, (4.43, 4.75, 4.43, D), 0.14, 'TR-1  14x30', (4.43 + 0.30, 6.9), rot=90)

    # paneles
    def label(cx, cy, l1, l2):
        txt(msp, l1, P(cx, cy), h=0.20, layer='LOSA')
        txt(msp, l2, P(cx, cy - 0.28), h=0.11)
    label(1.59, 2.50, 'R-1', 'e = 12  #3 @ 15 ambos sentidos')
    txt(msp, 'R-2', P(4.08, 2.375), h=0.20, layer='LOSA', rot=90)
    txt(msp, 'e = 12  #3 @ 20 (x)  #3 @ 30 (y)', P(3.86, 2.375), h=0.10, rot=90)
    label(5.65, 1.45, 'R-3', 'e = 12  #3 @ 15 ambos sentidos')
    label(6.3, 6.3, 'R-4', 'e = 12  #3 @ 15 ambos sent.')

    # tinaco
    tc = P(6.95, 3.3)
    rect(msp, tc[0] - 0.65, tc[1] - 0.65, tc[0] + 0.65, tc[1] + 0.65, 'LOSA')
    msp.add_circle(tc, 0.55, dxfattribs={'layer': 'MOBILIARIO'})
    txt(msp, 'TINACO', (tc[0], tc[1] + 0.08), h=0.11)
    txt(msp, '1,100 L', (tc[0], tc[1] - 0.10), h=0.09)
    leader(msp, (tc[0] - 0.40, tc[1] - 0.65), (tc[0] - 1.0, tc[1] - 1.20), 'base de tinaco 1.30x1.30', h=0.09, side='left')

    # bajadas pluviales y pendientes
    def bap(x, y, name):
        c = P(x, y)
        msp.add_circle(c, 0.10, dxfattribs={'layer': 'SIMBOLOS'})
        msp.add_circle(c, 0.05, dxfattribs={'layer': 'SIMBOLOS'})
        txt(msp, name, (c[0], c[1] - 0.25), h=0.09)

    def slope(a, b, pct='2%'):
        msp.add_line(P(*a), P(*b), dxfattribs={'layer': 'SIMBOLOS'})
        # punta de flecha
        ax, ay = P(*a); bx, by = P(*b)
        ang = math.atan2(by - ay, bx - ax)
        l = 0.12
        for s in (+0.45, -0.45):
            msp.add_line((bx, by), (bx - l * math.cos(ang + s), by - l * math.sin(ang + s)),
                         dxfattribs={'layer': 'SIMBOLOS'})
        mx, my = (ax + bx) / 2, (ay + by) / 2
        txt(msp, pct, (mx + 0.16, my + 0.1), h=0.09)

    bap(1.6, 0.35, 'BAP-1 4"')
    bap(6.0, 0.35, 'BAP-2 4"')
    bap(6.2, D - 0.45, 'BAP-3 4"')
    slope((1.6, 3.2), (1.6, 0.6))
    slope((3.42, 4.2), (3.42, 0.6))
    slope((5.0, 3.2), (5.0, 0.6))
    slope((5.0, 5.2), (5.0, D - 0.6))

    # varillas de muestra
    draw_bar(msp, (0.2, 0.9), (3.0, 0.9))
    draw_bar(msp, (0.45, 0.25), (0.45, 4.55))
    draw_bar(msp, (4.6, 0.9), (7.7, 0.9))
    draw_bar(msp, (7.45, 0.25), (7.45, 4.55))
    draw_bar(msp, (4.7, 5.05), (4.7, 7.55))
    draw_bar(msp, (4.7, 7.2), (7.7, 7.2))
    draw_baston(msp, (2.5, 1.2), (3.18 + 0.4, 1.2))
    leader(msp, P(1.2, 0.9), P(1.2, 1.3), '#3 @ 15', h=0.09)

    txt(msp, 'pretil perimetral h = 0.60 m (14 cm) con albardilla', P(3.3, -1.75), h=0.10)

    detalle_losa_muro(msp, 13.6, -0.6, 3.2, roof=True)
    # detalle de relleno / pendiente
    tabla_losas(msp, 10.0, -7.4, [
        ('R-1', '3.18x4.75', '#3 @ 15 ambos sent.', 'bast. #3 @ 30 s/muros'),
        ('R-2', '1.25x4.75', '#3 @ 20 (x)', 'temp. #3 @ 30 (y)'),
        ('R-3', '3.43x4.75', '#3 @ 15 ambos sent.', 'bast. #3 @ 30 s/muros'),
        ('R-4', '3.43x3.00', '#3 @ 15 ambos sent.', 'apoyo en TR-1 y muros'),
    ])
    notes(msp, [
        '1. Cotas en metros. Nivel de losa terminada N+5.10;',
        '    corona de pretil N+5.70; tinaco hasta N+7.20.',
        '2. Pendiente de 2% con relleno de tezontle hacia las',
        '    bajadas pluviales (BAP) de 4" de diametro.',
        '3. Impermeabilizado sobre entortado y enladrillado.',
        '4. Concreto f\'c = 200 kg/cm2; acero fy = 4200 kg/cm2.',
        '5. Losa maciza e = 12 cm apoyada en muros con cadena',
        '    de cerramiento CC 14x20 (4 #3 + est #2 @ 20).',
        '6. Pergola de estructura ligera (no es losa de concreto).',
        '7. Dimensiones propuestas para proyecto escolar; no',
        '    sustituyen el calculo de un ingeniero estructurista.',
    ], 10.0, -9.7)
    return doc
