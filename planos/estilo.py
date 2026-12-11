"""Post-proceso: aplica la convención de capas, textos y cuadro de datos a un DXF generado.

Los generadores (cimentacion.py, losas.py, corte_fachada.py) dibujan con capas de trabajo
en mayúsculas (MUROS, ZAPATA, COTAS...). Este módulo las traduce a la convención de capas
de un taller de dibujo arquitectónico (eje, boya, cotas, CONCRETO, PISO...), convierte los
rellenos sólidos en achurados, normaliza las alturas de texto, dibuja el cuadro de datos y
guarda la vista inicial para que AutoCAD abra mostrando la hoja completa.
"""
import ezdxf
from ezdxf import bbox, zoom

from lib import SHEET_X0, SHEET_Y0, SHEET_W, SHEET_H, STRIP_X0

# convención de capas: nombre -> (color ACI, tipo de línea, grosor en 1/100 mm; -3 = por defecto)
CAPAS = {
    '0': (7, 'Continuous', -3), 'Defpoints': (7, 'Continuous', -3),
    'eje': (2, 'ACAD_ISO04W100', -3), 'boya': (7, 'Continuous', -3),
    'cotas': (252, 'Continuous', -3), 'letreros': (7, 'Continuous', -3),
    'cuadro': (7, 'Continuous', -3), 'escala grafica': (7, 'Continuous', -3),
    'colindancia': (1, 'Continuous', -3), 'PROYECCION': (8, 'DASHED2', -3),
    'CONCRETO': (5, 'Continuous', 13), 'PISO': (3, 'Continuous', -3),
    'CASTILLOSS': (91, 'Continuous', -3), 'castillos': (6, 'Continuous', 30),
    'ACERO': (7, 'Continuous', -3), 'corte': (7, 'Continuous', -3),
    'l. tierra': (7, 'Continuous', -3), 'muebles': (20, 'Continuous', -3),
    'mobiliario': (9, 'Continuous', 18), 'ARBOLES': (3, 'Continuous', -3),
    'muro bajo': (202, 'Continuous', 25), 'escaleras': (6, 'Continuous', 30),
    'puertas y ventanas': (3, 'Continuous', -3), 'ventanas': (4, 'Continuous', -3),
    'circulaciones': (3, 'Continuous', -3),
}

# capa de trabajo -> capa final
MAPA_CAPAS = {
    'EJES': 'eje', 'MUROS': 'CONCRETO', 'MUROS_INF': 'PROYECCION', 'LOTE': 'colindancia',
    'ZAPATA': 'PISO', 'CADENA': 'PROYECCION', 'CASTILLO': 'CASTILLOSS', 'TRABE': 'CONCRETO',
    'ARMADO': 'ACERO', 'LOSA': 'CONCRETO', 'COTAS': 'cotas', 'TEXTO': 'letreros',
    'SIMBOLOS': 'letreros', 'BOYA': 'boya', 'MARCO': 'cuadro', 'RELLENO': 'l. tierra',
    'ACABADOS': 'PISO', 'MOBILIARIO': 'muebles', 'VEGETACION': 'ARBOLES', 'CORTE': 'corte',
    'FONDO': 'l. tierra', 'TITULO': 'eje',
}


def _capas(doc):
    """crea la tabla de capas final y pasa cada entidad a su capa"""
    for n, (col, lt, lw) in CAPAS.items():
        lay = doc.layers.get(n) if n in doc.layers else doc.layers.add(n)
        lay.dxf.name = n                    # AutoCAD no distingue mayúsculas: 'BOYA' == 'boya'
        lay.dxf.color = col
        lay.dxf.linetype = lt if lt in doc.linetypes else 'Continuous'
        lay.dxf.lineweight = lw
        if n == 'Defpoints':
            lay.dxf.plot = 0
    msp = doc.modelspace()
    for layout in [msp] + list(doc.blocks):
        for e in layout:
            if not e.dxf.hasattr('layer') or e.dxf.layer not in MAPA_CAPAS:
                continue
            o, n = e.dxf.layer, MAPA_CAPAS[e.dxf.layer]
            if e.dxf.is_supported('linetype'):
                lt = e.dxf.get('linetype', 'BYLAYER').upper()
                if n in ('eje', 'PROYECCION', 'colindancia'):
                    e.dxf.linetype = 'BYLAYER'
                    e.dxf.ltscale = {'eje': 0.1, 'PROYECCION': 0.5}.get(n, 1.0)
                elif lt not in ('BYLAYER', 'CONTINUOUS', 'BYBLOCK'):
                    e.dxf.ltscale = 0.35
            if o == 'TITULO':
                e.dxf.color = 7
            if e.dxftype() in ('TEXT', 'MTEXT') and n in ('CONCRETO', 'PISO', 'ACERO', 'CASTILLOSS', 'PROYECCION'):
                n = 'letreros'
            e.dxf.layer = n
    for o, n in MAPA_CAPAS.items():
        if o in doc.layers and o.lower() != n.lower():
            doc.layers.remove(o)


def _rellenos(msp):
    """rellenos sólidos -> achurados por capa; castillos y columnas quedan solo con contorno"""
    for h in list(msp.query('HATCH')):
        rgb = h.rgb
        if rgb is not None and h.dxf.layer == 'l. tierra':
            if rgb[0] <= 160:                       # sección de concreto cortada
                h.dxf.layer = 'CONCRETO'
                h.set_pattern_fill('ANSI31', scale=0.02, color=256)
            else:                                   # rellenos y firmes
                h.set_pattern_fill('ANSI37', scale=0.025, color=256)
            h.dxf.discard('true_color')
            continue
        if h.dxf.color == 40:                       # punto de varilla: queda el círculo
            msp.delete_entity(h)
            continue
        for p in h.paths:
            if hasattr(p, 'vertices') and len(p.vertices) > 2:
                msp.add_lwpolyline([(v[0], v[1]) for v in p.vertices], close=True,
                                   dxfattribs={'layer': h.dxf.layer})
        msp.delete_entity(h)


def _textos(msp):
    """alturas normalizadas: 0.105 rótulos, 0.074 notas chicas, títulos en ROMANS (negritas)"""
    for t in msp.query('TEXT'):
        h = t.dxf.height
        if t.dxf.layer == 'boya' or h >= 0.5:
            t.dxf.style = 'Standard'
        elif h >= 0.22:
            t.dxf.layer, t.dxf.color, t.dxf.style, t.dxf.height = 'eje', 7, 'Standard', 0.3
        elif h >= 0.135:
            t.dxf.style = 'ROMANS'
        elif h >= 0.095:
            t.dxf.style, t.dxf.height = 'Standard', 0.105
        else:
            t.dxf.style, t.dxf.height = 'Standard', 0.074


def _t(msp, s, x, y, h=0.105, layer='letreros', style='Standard', align='MIDDLE_LEFT'):
    from ezdxf.enums import TextEntityAlignment as TA
    msp.add_text(s, height=h, dxfattribs={'layer': layer, 'style': style}).set_placement(
        (x, y), align=getattr(TA, align))


def cuadro_datos(msp, titulo, clave, fecha, autor, proyecto='CASA HABITACION 2 NIVELES'):
    """franja derecha: norte, simbología y cuadro de datos (todo con entidades simples)"""
    x0, x1 = STRIP_X0, SHEET_X0 + SHEET_W - 0.4
    ytop, ybot = SHEET_Y0 + SHEET_H - 0.4, SHEET_Y0 + 0.4
    L = {'layer': 'cuadro'}
    rect = lambda a, b, c, d: msp.add_lwpolyline([(a, b), (c, b), (c, d), (a, d)], close=True, dxfattribs=L)
    # bloques de la franja
    y_norte, y_simb, y_datos = ytop - 4.6, ytop - 15.0, ybot
    rect(x0, y_norte, x1, ytop)
    rect(x0, y_simb, x1, y_norte - 0.15)
    rect(x0, y_datos, x1, y_simb - 0.15)
    # norte
    cx, cy, r = (x0 + x1) / 2, ytop - 2.0, 0.8
    msp.add_circle((cx, cy), r, dxfattribs={'layer': 'escala grafica'})
    msp.add_lwpolyline([(cx, cy + r), (cx - 0.25, cy - r * 0.6), (cx, cy - r * 0.3), (cx + 0.25, cy - r * 0.6)],
                       close=True, dxfattribs={'layer': 'escala grafica'})
    _t(msp, 'N', cx, cy + r + 0.3, h=0.3, align='MIDDLE_CENTER')
    # escala gráfica 0-1-2-3 m
    ex, ey = x0 + 0.4, ytop - 4.0
    for i in range(4):
        msp.add_line((ex + i, ey), (ex + i, ey + 0.12), dxfattribs={'layer': 'escala grafica'})
        _t(msp, str(i), ex + i, ey + 0.28, h=0.1, align='MIDDLE_CENTER')
    msp.add_line((ex, ey), (ex + 3, ey), dxfattribs={'layer': 'escala grafica'})
    _t(msp, 'ESCALA GRAFICA (m)', ex + 1.5, ey - 0.25, h=0.09, align='MIDDLE_CENTER')
    # simbología (el contenido lo agrega cada plano)
    _t(msp, 'S I M B O L O G I A', (x0 + x1) / 2, y_norte - 0.45, h=0.15, style='ROMANS', align='MIDDLE_CENTER')
    # datos
    filas = [('PROYECTO:', proyecto), ('PLANO:', titulo), ('CLAVE:', clave.replace('-0', '-')),
             ('ESCALA:', '1:75'), ('COTAS:', 'metros'), ('FECHA:', fecha), ('DIBUJO:', autor)]
    yy = y_simb - 0.15
    paso = (yy - y_datos) / len(filas)
    for i, (k, v) in enumerate(filas):
        ya = yy - i * paso
        if i:
            msp.add_line((x0, ya), (x1, ya), dxfattribs=L)
        _t(msp, k, x0 + 0.12, ya - paso * 0.32, h=0.09)
        _t(msp, v, x0 + 0.12, ya - paso * 0.68, h=0.13 if k != 'DIBUJO:' else 0.1, style='ROMANS')


def aplicar(path, titulo, clave, fecha, autor, out=None):
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    _capas(doc)
    _rellenos(msp)
    _textos(msp)
    cuadro_datos(msp, titulo, clave, fecha, autor)
    doc.header['$LTSCALE'] = 1.0
    doc.audit()
    # vista inicial y extensión: sin esto AutoCAD abre "vacío" (el dibujo queda fuera de vista)
    zoom.extents(msp, factor=1.05)
    e = bbox.extents(msp)
    msp.dxf.extmin = (e.extmin.x, e.extmin.y, 0.0)
    msp.dxf.extmax = (e.extmax.x, e.extmax.y, 0.0)
    msp.dxf.limmin = (e.extmin.x, e.extmin.y)
    msp.dxf.limmax = (e.extmax.x, e.extmax.y)
    doc.saveas(out or path)
