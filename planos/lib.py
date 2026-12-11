"""Utilidades comunes para generar los planos en DXF (unidades: metros)."""
import math
import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import box
from shapely.ops import unary_union

# ---------------------------------------------------------------- geometría
T = 0.14                      # espesor de muro (tabique 14 cm) -> 8.00 m de frente
XA = {'A': 0.0, 'B': 1.43, 'C': 3.18, 'D': 3.805, 'E': 4.43, 'F': 7.86}
YA = {1: 0.0, 2: 4.25, 3: 4.75, 4: 5.75, 5: 6.75, 6: 7.75, 7: 9.25}
W = XA['F']                   # 7.86 entre ejes A-F
D = YA[6]                     # 7.75 entre ejes 1-6
LOT_X0, LOT_X1 = -0.07, 7.93  # 8.00 m
LOT_Y0, LOT_Y1 = -2.27, 11.73 # 14.00 m  (coordenadas de planta, y hacia el frente)

# muros de planta baja (ejes, en coordenadas de planta: x, y hacia el frente)
G_WALLS = [
    (0, 0, W, 0), (0, 0, 0, D), (W, 0, W, D), (0, D, W, D),      # perímetro
    (4.43, 4.75, 4.43, D), (4.43, 4.75, W, 4.75),                # cocina / lavado
]
WC_WALLS = [(3.18, D, 3.18, 9.25), (4.43, D, 4.43, 9.25), (3.18, 9.25, 4.43, 9.25)]
# muros de planta alta
U_WALLS = [
    (0, 0, W, 0), (0, 0, 0, D), (W, 0, W, D), (0, D, W, D),
    (3.18, 0, 3.18, 4.75), (4.43, 0, 4.43, 4.75),
    (0, 3.25, 3.18, 3.25), (4.43, 3.25, W, 3.25),
    (0, 4.75, 3.18, 4.75), (4.43, 4.75, W, 4.75),
    (0, 1.62, 3.18, 1.62),
]


def P(x, y):
    """coordenadas de planta -> CAD (y hacia arriba)"""
    return (x, -y)


# ---------------------------------------------------------------- documento
LAYERS = {
    'EJES':       (2, 'CENTER', 13),
    'MUROS':      (7, 'Continuous', 50),
    'MUROS_INF':  (8, 'DASHED', 25),
    'LOTE':       (8, 'DASHED', 25),
    'ZAPATA':     (3, 'Continuous', 35),
    'CADENA':     (200, 'DASHED', 35),
    'CASTILLO':   (7, 'Continuous', 35),
    'TRABE':      (200, 'Continuous', 35),
    'ARMADO':     (40, 'Continuous', 25),
    'LOSA':       (4, 'Continuous', 35),
    'COTAS':      (9, 'Continuous', 13),
    'TEXTO':      (7, 'Continuous', 18),
    'SIMBOLOS':   (6, 'Continuous', 25),
    'MARCO':      (7, 'Continuous', 70),
    'RELLENO':    (8, 'Continuous', 13),
    'ACABADOS':   (9, 'Continuous', 13),
    'MOBILIARIO': (9, 'Continuous', 13),
    'VEGETACION': (3, 'Continuous', 13),
    'CORTE':      (7, 'Continuous', 70),
    'FONDO':      (30, 'Continuous', 25),
    'BOYA':       (7, 'Continuous', 18),
    'TITULO':     (7, 'Continuous', 35),
}


LAYER_RGB = {}


def new_doc():
    doc = ezdxf.new('R2010', setup=True)
    doc.units = units.M
    doc.header['$LTSCALE'] = 0.35
    doc.header['$MEASUREMENT'] = 1
    if 'ACAD_ISO04W100' not in doc.linetypes:
        doc.linetypes.add('ACAD_ISO04W100', pattern=[30.0, 24.0, -3.0, 0.0, -3.0],
                          description='ISO long-dash dot __ . __ . __')
    for name, (color, lt, lw) in LAYERS.items():
        lay = doc.layers.add(name, color=color, linetype=lt, lineweight=lw)
        if name in LAYER_RGB:
            lay.rgb = LAYER_RGB[name]
    doc.styles.get('Standard').dxf.font = 'arial.ttf'
    if 'ROMANS' not in doc.styles:
        doc.styles.add('ROMANS', font='arialbd.ttf')
    ds = doc.dimstyles.new('ISO-25') if 'ISO-25' not in doc.dimstyles else doc.dimstyles.get('ISO-25')
    # estilo de cotas ISO-25 (coma decimal, marca diagonal, sin líneas de extensión)
    vals = {'dimse1': 1, 'dimse2': 1, 'dimexo': 0.625, 'dimexe': 1.25, 'dimtxt': 0.15, 'dimasz': 0.15,
            'dimtad': 1, 'dimgap': 0.1, 'dimtih': 1, 'dimtoh': 1, 'dimclrd': 0, 'dimclre': 0, 'dimclrt': 6,
            'dimdec': 2, 'dimzin': 8, 'dimdsep': 44, 'dimtxsty': 'Standard', 'dimtmove': 0, 'dimatfit': 3,
            'dimtix': 0, 'dimsoxd': 0, 'dimdle': 0.0, 'dimtofl': 1, 'dimjust': 0, 'dimscale': 1.0, 'dimtsz': 0.0}
    for k, v in vals.items():
        ds.dxf.set(k, v)
    ds.set_arrows(blk='ARCHTICK')
    return doc


def txt(msp, text, pos, h=0.12, layer='TEXTO', align='MIDDLE_CENTER', rot=0, bold=False):
    t = msp.add_text(text, height=h, rotation=rot,
                     dxfattribs={'layer': layer, 'style': 'Standard'})
    t.set_placement(pos, align=getattr(TA, align))
    return t


def mtxt(msp, lines, pos, h=0.12, layer='TEXTO', gap=1.5):
    """varias líneas de texto, alineadas a la izquierda, de arriba hacia abajo"""
    x, y = pos
    for i, l in enumerate(lines):
        txt(msp, l, (x, y - i * h * gap), h=h, layer=layer, align='LEFT')


def line(msp, a, b, layer='MUROS'):
    return msp.add_line(a, b, dxfattribs={'layer': layer})


def rect(msp, x0, y0, x1, y1, layer='MUROS'):
    return msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True,
                              dxfattribs={'layer': layer})


def solid(msp, pts, rgb=(200, 200, 200), layer='RELLENO'):
    h = msp.add_hatch(dxfattribs={'layer': layer})
    if tuple(rgb) == (0, 0, 0):
        h.set_solid_fill(color=7)
    else:
        h.set_solid_fill(rgb=rgb)
    h.paths.add_polyline_path(pts, is_closed=True)
    return h


def solid_rect(msp, x0, y0, x1, y1, rgb=(200, 200, 200), layer='RELLENO'):
    return solid(msp, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb, layer)


# ------------------------------------------------------- muros por unión
def seg_poly(x1, y1, x2, y2, t=T):
    h = t / 2
    if abs(y1 - y2) < 1e-9:
        xa, xb = sorted((x1, x2))
        return box(xa - h, y1 - h, xb + h, y1 + h)
    ya, yb = sorted((y1, y2))
    return box(x1 - h, ya - h, x1 + h, yb + h)


def union_segs(segs, t=T):
    return unary_union([seg_poly(*s, t=t) for s in segs])


def draw_geom(msp, g, layer, fill=None, to_cad=True):
    polys = list(g.geoms) if hasattr(g, 'geoms') else [g]
    for p in polys:
        rings = [p.exterior] + list(p.interiors)
        cad = []
        for r in rings:
            pts = [P(x, y) if to_cad else (x, y) for x, y in r.coords[:-1]]
            cad.append(pts)
            msp.add_lwpolyline(pts, close=True, dxfattribs={'layer': layer})
        if fill:
            h = msp.add_hatch(dxfattribs={'layer': 'RELLENO'})
            h.set_solid_fill(rgb=fill) if tuple(fill) != (0, 0, 0) else h.set_solid_fill(color=7)
            for pts in cad:
                h.paths.add_polyline_path(pts, is_closed=True)


def castillo_points(segs, max_gap=3.0):
    """castillos en extremos, cruces y cada <= max_gap m"""
    pts = set()
    for (x1, y1, x2, y2) in segs:
        pts.add((round(x1, 3), round(y1, 3)))
        pts.add((round(x2, 3), round(y2, 3)))
    # cruces T
    for (a1, b1, a2, b2) in segs:
        for (c1, d1, c2, d2) in segs:
            if (a1, b1, a2, b2) == (c1, d1, c2, d2):
                continue
            for (px, py) in ((c1, d1), (c2, d2)):
                if min(a1, a2) - 1e-6 <= px <= max(a1, a2) + 1e-6 and \
                        min(b1, b2) - 1e-6 <= py <= max(b1, b2) + 1e-6:
                    pts.add((round(px, 3), round(py, 3)))
    # intermedios
    extra = set()
    for (x1, y1, x2, y2) in segs:
        on = sorted([p for p in pts
                     if min(x1, x2) - 1e-6 <= p[0] <= max(x1, x2) + 1e-6 and
                     min(y1, y2) - 1e-6 <= p[1] <= max(y1, y2) + 1e-6],
                    key=lambda p: (p[0], p[1]))
        for p, q in zip(on, on[1:]):
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            if d > max_gap:
                n = math.ceil(d / max_gap)
                for i in range(1, n):
                    extra.add((round(p[0] + (q[0] - p[0]) * i / n, 3),
                               round(p[1] + (q[1] - p[1]) * i / n, 3)))
    return sorted(pts | extra)


# ------------------------------------------------------------- símbolos
BOYA_R = 0.38      # boya: circulo d=0.76 + 4 marcas de 0.17, letra h=0.5


def bubble(msp, cx, cy, label, r=None, h=None):
    """boya de eje: polilínea circular + marcas en cruz"""
    r = BOYA_R
    w = {'layer': 'BOYA', 'const_width': 0.01}
    msp.add_lwpolyline([(cx - r - 0.17, cy, 0, 0, 0), (cx - r, cy, 0, 0, 1.0), (cx + r, cy, 0, 0, 0),
                        (cx + r + 0.17, cy, 0, 0, 0)], format='xyseb', dxfattribs=w)
    msp.add_lwpolyline([(cx - r - 0.17, cy, 0, 0, 0), (cx - r, cy, 0, 0, -1.0), (cx + r, cy, 0, 0, 0),
                        (cx + r + 0.17, cy, 0, 0, 0)], format='xyseb', dxfattribs=w)
    msp.add_lwpolyline([(cx, cy + r), (cx, cy + r + 0.17)], dxfattribs=w)
    msp.add_lwpolyline([(cx, cy - r), (cx, cy - r - 0.17)], dxfattribs=w)
    t = msp.add_mtext(str(label), dxfattribs={'layer': 'BOYA', 'char_height': 0.5, 'style': 'Standard',
                                              'attachment_point': 5, 'insert': (cx, cy)})
    return t


def axes_grid(msp, xs, ys, y_top=None, y_bot=None, x_left=None, x_right=None, bub_r=None,
              top_off=3.0, left_off=2.18, stagger_x=('D',), stagger_y=(2,)):
    """ejes como en la plantilla: boyas solo arriba (letras) e izquierda (numeros).
    xs: {'A':x}, ys: {1:y} (y de planta, CAD = -y)."""
    ytop_ax = max(-y for y in ys.values())
    ybot_ax = min(-y for y in ys.values())
    xl_ax, xr_ax = min(xs.values()), max(xs.values())
    for k, x in xs.items():
        cy = ytop_ax + top_off + (0.9 if k in stagger_x else 0.0)
        msp.add_line((x, cy - BOYA_R - 0.17), (x, ybot_ax - 1.3), dxfattribs={'layer': 'EJES', 'ltscale': 0.1})
        bubble(msp, x, cy, k)
    for k, y in ys.items():
        cx = xl_ax - left_off - (0.9 if k in stagger_y else 0.0)
        msp.add_line((cx + BOYA_R + 0.17, -y), (xr_ax + 0.87, -y), dxfattribs={'layer': 'EJES', 'ltscale': 0.1})
        bubble(msp, cx, -y, k)


def acotar_planta(msp, wc=True):
    """cotas como la plantilla: parcial eje a eje + total a paños exteriores, en los 4 lados"""
    t2 = T / 2
    yt, yb6, yb7 = 0.0, -YA[6], -YA[7]
    # arriba
    for a, b in [('A', 'B'), ('B', 'C'), ('C', 'E'), ('E', 'F')]:
        dim_h(msp, (XA[a], yt), (XA[b], yt), yt + 0.58)
    dim_h(msp, (XA['A'] - t2, yt), (XA['F'] + t2, yt), yt + 1.13)
    # izquierda
    for a, b in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)]:
        dim_v(msp, (0, -YA[a]), (0, -YA[b]), XA['A'] - 0.63)
    dim_v(msp, (0, t2), (0, yb7 - t2), XA['A'] - 1.13)
    # derecha
    for a, b in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]:
        dim_v(msp, (XA['F'], -YA[a]), (XA['F'], -YA[b]), XA['F'] + 0.61)
    dim_v(msp, (XA['F'], t2), (XA['F'], yb6 - t2), XA['F'] + 1.29)
    # abajo
    for a, b in [('A', 'C'), ('C', 'E'), ('E', 'F')]:
        dim_h(msp, (XA[a], yb7), (XA[b], yb7), yb7 - 1.2)
    dim_h(msp, (XA['A'] - t2, yb7), (XA['F'] + t2, yb7), yb7 - 1.78)


def dim_h(msp, p1, p2, base_y, scale_k=1.0, **ov):
    o = {'dimlfac': 1.0 / scale_k}
    o.update(ov)
    d = msp.add_linear_dim(base=(p1[0], base_y), p1=p1, p2=p2, angle=0,
                           dimstyle='ISO-25', override=o, dxfattribs={'layer': 'COTAS'})
    d.render()


def dim_v(msp, p1, p2, base_x, scale_k=1.0, **ov):
    o = {'dimlfac': 1.0 / scale_k}
    o.update(ov)
    d = msp.add_linear_dim(base=(base_x, p1[1]), p1=p1, p2=p2, angle=90,
                           dimstyle='ISO-25', override=o, dxfattribs={'layer': 'COTAS'})
    d.render()


def leader(msp, tip, tail, text, h=0.12, side='right'):
    line(msp, tip, tail, 'SIMBOLOS')
    msp.add_circle(tip, 0.03, dxfattribs={'layer': 'SIMBOLOS'})
    if side == 'right':
        txt(msp, text, (tail[0] + 0.05, tail[1]), h=h, align='MIDDLE_LEFT')
    else:
        txt(msp, text, (tail[0] - 0.05, tail[1]), h=h, align='MIDDLE_RIGHT')


def north_arrow(msp, c, r=0.5):
    return            # la plantilla lleva el norte en la franja de datos
    msp.add_circle(c, r, dxfattribs={'layer': 'SIMBOLOS'})
    solid(msp, [(c[0], c[1] + r), (c[0] - r * 0.35, c[1] - r * 0.6), (c[0] + r * 0.35, c[1] - r * 0.6)],
          rgb=(0, 0, 0), layer='SIMBOLOS')
    txt(msp, 'N', (c[0], c[1] + r + 0.2), h=0.2)


# ---------------------------------------------------------------- hoja
SHEET_X0, SHEET_Y0, SHEET_W, SHEET_H = -4.5, -17.6, 31.5, 22.275   # A3 a 1:75 (como la plantilla)
STRIP_X0 = SHEET_X0 + 26.23          # franja de datos (columna derecha de la hoja)
NOTES_POS = {}


def sheet(msp, titulo, clave, escala='1:75', extra=None, plan_title=None):
    x0, y0 = SHEET_X0, SHEET_Y0
    msp.add_lwpolyline([(x0, y0), (x0 + SHEET_W, y0), (x0 + SHEET_W, y0 + SHEET_H), (x0, y0 + SHEET_H)],
                       close=True, dxfattribs={'layer': '0'})
    if plan_title:
        txt(msp, plan_title, (3.9, -13.7), h=0.8, layer='TITULO')
    return (STRIP_X0, 0)


def notes(msp, lines, x, y, h=0.12, title='NOTAS GENERALES'):
    txt(msp, title, (x, y), h=0.16, align='LEFT')
    line(msp, (x, y - 0.14), (x + 5.4, y - 0.14), 'MARCO')
    for i, l in enumerate(lines):
        txt(msp, l, (x, y - 0.45 - i * 0.26), h=h, align='LEFT')


def tree(msp, c, r=0.45):
    msp.add_circle(c, r, dxfattribs={'layer': 'VEGETACION'})
    for a in range(0, 360, 45):
        ang = math.radians(a)
        line(msp, (c[0] + r * 0.2 * math.cos(ang), c[1] + r * 0.2 * math.sin(ang)),
             (c[0] + r * 0.9 * math.cos(ang), c[1] + r * 0.9 * math.sin(ang)), 'VEGETACION')


# ------------------------------------------------- detalles a escala mayor
class Det:
    """Dibuja un detalle a escala k veces mayor que la hoja (ej. 1:20 en hoja 1:50 -> k=2.5).
    (x, z) son medidas reales en metros; las cotas muestran el valor real."""

    def __init__(self, msp, ox, oy, k):
        self.m, self.ox, self.oy, self.k = msp, ox, oy, k

    def p(self, x, z):
        return (self.ox + x * self.k, self.oy + z * self.k)

    def rect(self, x0, z0, x1, z1, layer='MUROS', fill=None):
        a, b = self.p(x0, z0), self.p(x1, z1)
        if fill:
            solid_rect(self.m, a[0], a[1], b[0], b[1], fill)
        rect(self.m, a[0], a[1], b[0], b[1], layer)

    def line(self, x0, z0, x1, z1, layer='MUROS'):
        line(self.m, self.p(x0, z0), self.p(x1, z1), layer)

    def poly(self, pts, layer='MUROS', close=False):
        self.m.add_lwpolyline([self.p(*q) for q in pts], close=close, dxfattribs={'layer': layer})

    def bar(self, x, z, r=None):
        c = self.p(x, z)
        rr = 0.035
        self.m.add_circle(c, rr, dxfattribs={'layer': 'ARMADO'})
        h = self.m.add_hatch(dxfattribs={'layer': 'ARMADO'})
        h.set_solid_fill(color=40)
        h.paths.add_edge_path().add_arc(c, rr, 0, 360)

    def call(self, x, z, dx, dz, n):
        """llamada numerada: punta en (x,z) reales, cola desplazada (dx,dz) en unidades de hoja"""
        tip = self.p(x, z)
        tail = (tip[0] + dx, tip[1] + dz)
        line(self.m, tip, tail, 'SIMBOLOS')
        self.m.add_circle(tip, 0.025, dxfattribs={'layer': 'SIMBOLOS'})
        r = 0.15
        cx = tail[0] + (r if dx >= 0 else -r)
        self.m.add_circle((cx, tail[1]), r, dxfattribs={'layer': 'SIMBOLOS'})
        txt(self.m, str(n), (cx, tail[1]), h=0.15, layer='SIMBOLOS')

    def text(self, s, x, z, h=0.12, align='MIDDLE_CENTER', layer='TEXTO'):
        txt(self.m, s, self.p(x, z), h=h, align=align, layer=layer)

    def hdim(self, x0, x1, z, zbase):
        dim_h(self.m, self.p(x0, z), self.p(x1, z), self.p(0, zbase)[1], self.k)

    def vdim(self, z0, z1, x, xbase):
        dim_v(self.m, self.p(x, z0), self.p(x, z1), self.p(xbase, 0)[0], self.k)

    def leader(self, x, z, tx, tz, s, side='right'):
        leader(self.m, self.p(x, z), self.p(tx, tz), s, side=side)

    def stirrup(self, x0, z0, x1, z1, rec=0.025):
        self.rect(x0 + rec, z0 + rec, x1 - rec, z1 - rec, 'ARMADO')


def corte_mark(msp, y_plan=5.30):
    """símbolo del corte CT en planta (se mira hacia el fondo del lote)"""
    for x, s_ in ((-0.95, -1), (W + 0.95, 1)):
        a = (x, -y_plan)
        b = (x + (0.5 if s_ < 0 else -0.5), -y_plan)
        msp.add_lwpolyline([a, b], dxfattribs={'layer': 'CORTE', 'const_width': 0.05})
        # flecha hacia arriba (mirando al fondo)
        t = (a[0], a[1] + 0.35)
        line(msp, a, t, 'SIMBOLOS')
        line(msp, t, (t[0] - 0.07, t[1] - 0.15), 'SIMBOLOS')
        line(msp, t, (t[0] + 0.07, t[1] - 0.15), 'SIMBOLOS')
        txt(msp, 'CT', (a[0] + (-0.28 if s_ < 0 else 0.28), a[1] + 0.2), h=0.16, layer='CORTE')
