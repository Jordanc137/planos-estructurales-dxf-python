from lib import *
from cimentacion import legend

CONC = (150, 150, 150)     # concreto en corte
MAMP = (215, 215, 215)     # tabique en corte
RELL = (238, 238, 238)     # relleno / acabados
OY = -5.0                  # y de la hoja donde está N+0.00

# niveles (m)
NPT, ENT_BAJO, ENT_ALTO = 0.0, 2.20, 2.55
AZ_BAJO, AZ_ALTO = 4.75, 5.10
PRETIL, TINACO = 5.70, 7.20
ND = -1.50
TERR_PATIO = -0.80
WC_TOP = 1.35


def nivel(msp, x, y, texto, side='left'):
    """símbolo de nivel (triángulo + línea)"""
    s = 1 if side == 'right' else -1
    pts = [(x, y), (x + s * 0.12, y + 0.18), (x + s * 0.24, y)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={'layer': 'SIMBOLOS'})
    line(msp, (x, y), (x + s * 1.0, y), 'SIMBOLOS')
    txt(msp, texto, (x + s * 0.30, y + 0.12), h=0.11, align='MIDDLE_LEFT' if s == 1 else 'MIDDLE_RIGHT')


def persona(msp, d, x, z, h=1.70):
    r = 0.11
    msp.add_circle(d.p(x, z + h - r), r, dxfattribs={'layer': 'MOBILIARIO'})
    d.line(x, z + h - 2 * r, x, z + 0.85, 'MOBILIARIO')
    d.line(x - 0.22, z + h - 0.45, x + 0.22, z + h - 0.45, 'MOBILIARIO')
    d.line(x, z + 0.85, x - 0.14, z, 'MOBILIARIO')
    d.line(x, z + 0.85, x + 0.14, z, 'MOBILIARIO')


def axis_marks(msp, d, xs, z_top, z_bot, k_label=True):
    for k, x in xs.items():
        low = 0.95 if k == 'D' else 0.0           # boya D escalonada hacia abajo (ejes C-D-E muy juntos)
        d.line(x, z_bot, x, z_top - low, 'EJES')
        c = d.p(x, z_top)
        bubble(msp, c[0], c[1] + BOYA_R + 0.17 - low, k)


# =================================================================== FACHADA
def fachada(msp, ox):
    d = Det(msp, ox, OY, 1.0)
    txt(msp, 'FACHADA PRINCIPAL', (ox + 3.93, OY - 3.35), h=0.24)
    txt(msp, 'ESC. 1:75', (ox + 3.93, OY - 3.68), h=0.13)

    xl, xr = -0.07, W + 0.07
    # terreno: plataforma de acceso N+0.00, rampa y patio a N-0.80
    ground = [(-0.9, 0.0), (2.0, 0.0), (3.0, TERR_PATIO), (8.9, TERR_PATIO)]
    d.poly(ground, 'MUROS')
    for i in range(0, 12):                       # achurado de terreno
        x = -0.8 + i * 0.35
        if x < 2.0:
            d.line(x, 0.0, x - 0.18, -0.18, 'RELLENO')
    for i in range(0, 17):
        x = 3.1 + i * 0.35
        if x < 8.9:
            d.line(x, TERR_PATIO, x - 0.18, TERR_PATIO - 0.18, 'RELLENO')

    # cuerpo principal
    body = [(xl, 0.0), (xl, PRETIL), (xr, PRETIL), (xr, TERR_PATIO), (3.0, TERR_PATIO), (2.0, 0.0)]
    d.poly(body, 'MUROS', close=True)
    # puerta principal con paño fijo (x 0.20 - 1.40)
    d.rect(0.20, 0.0, 1.40, 2.20, 'MUROS')
    d.rect(0.28, 0.0, 1.12, 2.12, 'ACABADOS')
    d.line(1.12, 0.0, 1.12, 2.12, 'ACABADOS')
    d.rect(1.12, 0.0, 1.32, 2.12, 'ACABADOS')
    d.line(0.95, 1.0, 1.05, 1.0, 'MUROS')
    d.text('PUERTA', 0.70, 2.40, h=0.09)
    # ventanal alto (planta alta)
    d.rect(4.65, 2.85, 7.30, 4.05, 'MUROS')
    for i in range(1, 13):
        xx = 4.65 + i * (7.30 - 4.65) / 13
        d.line(xx, 2.85, xx, 4.05, 'ACABADOS')
    d.text('VENTANAL (celosia)', 5.975, 4.25, h=0.09)
    # ventana cocina (planta baja) con celosía
    d.rect(4.80, 0.55, 7.20, 1.95, 'MUROS')
    for i in range(1, 12):
        zz = 0.55 + i * 1.40 / 12
        d.line(4.80, zz, 7.20, zz, 'ACABADOS')
    d.text('VENTANAL COCINA', 6.0, 2.15, h=0.09)
    # medio baño (volumen bajo adelantado) N-0.80 / N+1.35
    d.rect(3.11, TERR_PATIO, 4.50, WC_TOP, 'MUROS')
    d.rect(3.11, TERR_PATIO, 4.50, WC_TOP, 'MUROS')
    d.rect(3.30, 0.15, 3.60, 0.50, 'MUROS')
    d.rect(4.00, 0.15, 4.30, 0.50, 'MUROS')
    # jardinera sobre el medio baño
    d.rect(3.11, WC_TOP, 4.50, WC_TOP + 0.30, 'VEGETACION')
    for i in range(7):
        xx = 3.25 + i * 0.18
        msp.add_circle(d.p(xx, WC_TOP + 0.48), 0.12, dxfattribs={'layer': 'VEGETACION'})
    d.text('1/2 BAÑO', 3.805, 0.8, h=0.09)
    # tinaco sobre base
    d.rect(6.30, AZ_ALTO, 7.60, PRETIL, 'MUROS')
    d.rect(6.40, PRETIL, 7.50, TINACO, 'MUROS')
    d.text('TINACO', 6.95, 6.45, h=0.11)
    d.text('1,100 L', 6.95, 6.20, h=0.09)
    persona(msp, d, 1.95, 0.0)

    # ejes + globos
    axis_marks(msp, d, XA, 7.75, -1.6)
    # niveles (izquierda)
    nivel(msp, d.p(-1.0, 0)[0], d.p(0, NPT)[1], 'N+0.00')
    nivel(msp, d.p(-1.0, 0)[0], d.p(0, ENT_ALTO)[1], 'N+2.55')
    nivel(msp, d.p(-1.0, 0)[0], d.p(0, AZ_ALTO)[1], 'N+5.10')
    nivel(msp, d.p(-1.0, 0)[0], d.p(0, PRETIL)[1], 'N+5.70')
    nivel(msp, d.p(-1.0, 0)[0], d.p(0, TINACO)[1], 'N+7.20')
    nivel(msp, d.p(8.4, 0)[0], d.p(0, TERR_PATIO)[1], 'N-0.80', side='right')
    # cotas horizontales abajo
    for a, b in [('A', 'B'), ('B', 'C'), ('C', 'E'), ('E', 'F')]:
        d.hdim(XA[a], XA[b], -1.6, -2.0)
    d.hdim(xl, xr, -1.6, -2.6)
    d.text('FRENTE DE LOTE', 3.93, -2.95, h=0.09)


# ===================================================================== CORTE
def corte(msp, ox):
    d = Det(msp, ox, OY, 1.0)
    txt(msp, 'CORTE TRANSVERSAL (CT)', (ox + 3.93, OY - 3.35), h=0.24)
    txt(msp, 'ESC. 1:75   (cortado por el eje de la escalera, y = 5.30 m)', (ox + 3.93, OY - 3.68), h=0.13)

    # --------- fondo (elevación detrás del corte): muro W6 de cocina y estar
    d.rect(4.50, 0.0, 7.79, ENT_BAJO, 'ACABADOS')                    # cocina (muro y=4.75)
    d.rect(6.75, 0.0, 7.65, 2.10, 'MUROS')                           # puerta cocina
    msp.add_circle(d.p(7.52, 1.0), 0.04, dxfattribs={'layer': 'MUROS'})
    d.text('COCINA', 5.5, 1.0, h=0.12)
    d.rect(4.50, ENT_ALTO, 7.79, AZ_BAJO, 'ACABADOS')                # muro estar/baño (y=4.75)
    d.rect(5.30, ENT_ALTO, 6.80, 3.00, 'MOBILIARIO')                 # mueble TV
    d.rect(5.55, 3.05, 6.55, 3.60, 'MOBILIARIO')                     # TV
    d.text('TV / ESTAR', 6.05, 3.95, h=0.11)
    d.text('VACIO ESCALERA', 1.55, 3.6, h=0.12)
    # trabe T-3 (y=4.75) vista, peralte 40: sobresale 28 cm bajo losa
    d.rect(0.07, ENT_BAJO - 0.28, 4.36, ENT_BAJO, 'ACABADOS')
    d.text('T-3 (20x40)', 2.2, ENT_BAJO - 0.14, h=0.08)
    # tinaco (detrás, y ~ 3.3)
    d.rect(6.30, AZ_ALTO, 7.60, PRETIL, 'ACABADOS')
    d.rect(6.40, PRETIL, 7.50, TINACO, 'ACABADOS')
    d.text('TINACO', 6.95, 6.45, h=0.11)

    # --------- terreno y firme
    d.line(-0.9, NPT, -0.07, NPT, 'MUROS')
    d.line(W + 0.07, NPT, W + 0.9, NPT, 'MUROS')
    d.rect(0.07, -0.10, W - 0.07, 0.0, 'ACABADOS', fill=RELL)       # firme 10 cm
    d.line(-0.9, ND - 0.05, W + 0.9, ND - 0.05, 'FONDO')

    # --------- cimentación bajo muros A, E, F
    for xc in (XA['A'], XA['E'], XA['F']):
        d.rect(xc - 0.40, ND, xc + 0.40, ND + 0.20, 'ZAPATA', fill=CONC)
        d.rect(xc - 0.45, ND - 0.05, xc + 0.45, ND, 'ZAPATA')
        d.rect(xc - 0.07, ND + 0.20, xc + 0.07, ND + 0.40, 'TRABE', fill=CONC)   # DD
        d.rect(xc - 0.07, ND + 0.40, xc + 0.07, 0.0, 'MUROS', fill=MAMP)         # arranque

    # --------- muros cortados
    d.rect(-0.07, 0.0, 0.07, PRETIL, 'MUROS', fill=MAMP)                          # A hasta pretil
    d.rect(W - 0.07, 0.0, W + 0.07, PRETIL, 'MUROS', fill=MAMP)                   # F hasta pretil
    d.rect(XA['E'] - 0.07, 0.0, XA['E'] + 0.07, ENT_BAJO, 'MUROS', fill=MAMP)     # E (planta baja)
    # castillo/cadena representados en el muro
    # --------- losa de entrepiso (desde la boca del hueco hasta el muro F)
    xs0 = 3.11
    d.rect(xs0, ENT_BAJO, W - 0.07, ENT_BAJO + 0.12, 'LOSA', fill=CONC)           # losa 12
    d.rect(xs0, ENT_BAJO + 0.12, W - 0.07, ENT_ALTO - 0.03, 'RELLENO', fill=RELL) # relleno 20
    d.rect(xs0, ENT_ALTO - 0.03, W - 0.07, ENT_ALTO, 'ACABADOS')                  # piso 3
    d.rect(-0.07, ENT_BAJO - 0.20, 0.07, ENT_BAJO, 'TRABE', fill=CONC)            # CC en A
    d.rect(W - 0.07, ENT_BAJO - 0.20, W + 0.07, ENT_BAJO, 'TRABE', fill=CONC)     # CC en F
    d.rect(XA['E'] - 0.07, ENT_BAJO - 0.20, XA['E'] + 0.07, ENT_BAJO + 0.12, 'TRABE', fill=CONC)
    # --------- losa de azotea (E .. F) + pretiles
    xa0 = XA['E'] + 0.07
    d.rect(xa0, AZ_BAJO, W - 0.07, AZ_BAJO + 0.12, 'LOSA', fill=CONC)             # losa 12
    d.rect(xa0, AZ_BAJO + 0.12, W - 0.07, AZ_ALTO - 0.06, 'RELLENO', fill=RELL)   # tezontle 17
    d.rect(xa0, AZ_ALTO - 0.06, W - 0.07, AZ_ALTO - 0.01, 'ACABADOS')             # enladrillado + entortado
    d.rect(xa0, AZ_ALTO - 0.01, W - 0.07, AZ_ALTO, 'ACABADOS')                    # lechada
    d.rect(XA['E'] - 0.07, AZ_BAJO - 0.30 + 0.12, XA['E'] + 0.07, AZ_BAJO + 0.12, 'TRABE', fill=CONC)  # TR-1
    d.rect(XA['E'] - 0.07, AZ_ALTO, XA['E'] + 0.07, PRETIL, 'MUROS', fill=MAMP)   # pretil en E
    d.rect(W - 0.10, PRETIL, W + 0.10, PRETIL + 0.03, 'ACABADOS')                 # albardilla
    d.rect(-0.10, PRETIL, 0.10, PRETIL + 0.03, 'ACABADOS')
    d.rect(XA['E'] - 0.10, PRETIL, XA['E'] + 0.10, PRETIL + 0.03, 'ACABADOS')
    # --------- pérgola / cubierta traslúcida con 2%
    zA, zE = 5.40, 5.40 - 0.02 * (XA['E'] - 0.14)
    d.line(0.07, zA, XA['E'] - 0.07, zE, 'MOBILIARIO')
    d.line(0.07, zA + 0.03, XA['E'] - 0.07, zE + 0.03, 'MOBILIARIO')
    n = 8
    for i in range(n + 1):
        xx = 0.20 + i * (XA['E'] - 0.40) / n
        zz = zA - 0.02 * (xx - 0.07)
        d.rect(xx - 0.025, zz - 0.15, xx + 0.025, zz, 'MOBILIARIO')
    d.text('CUBIERTA TRASLUCIDA / PERGOLA, pend. 2%', 2.2, 5.85, h=0.10)

    # --------- escalera: 13 peraltes x 0.196 , 12 huellas x 0.2533 (x 0.07 -> 3.11)
    rise, tread = ENT_ALTO / 13, (3.11 - 0.07) / 12
    pts = [(0.07, 0.0)]
    x, z = 0.07, 0.0
    for i in range(13):
        z += rise
        pts.append((x, z))
        if i < 12:
            x += tread
            pts.append((x, z))
    d.poly(pts, 'MUROS')
    # losa inclinada (espesor 12 cm normal ~ 15 cm vertical)
    m = rise / tread
    z0 = rise - 0.20
    xe = 0.07 + (ENT_BAJO - z0) / m
    d.poly([(0.07, 0.0), (0.07, 0.0), (xe, ENT_BAJO)], 'MUROS')
    d.line(xe, ENT_BAJO, 3.11, ENT_BAJO, 'MUROS')
    # barandal
    d.line(0.07, rise + 0.90, 3.11, ENT_ALTO + 0.90, 'MOBILIARIO')      # pasamanos paralelo a la escalera
    d.line(3.11, ENT_ALTO, 3.11, ENT_ALTO + 0.90, 'MOBILIARIO')
    d.text('ESCALERA', 1.4, 0.55, h=0.10, align='MIDDLE_CENTER')

    persona(msp, d, 3.7, ENT_ALTO)

    # --------- ejes y niveles
    axis_marks(msp, d, XA, 7.75, -1.75)
    for z, t in [(NPT, 'N+0.00'), (ENT_ALTO, 'N+2.55'), (AZ_ALTO, 'N+5.10'), (PRETIL, 'N+5.70'),
                 (TINACO, 'N+7.20'), (ND, 'N-1.50  (desplante)')]:
        nivel(msp, d.p(-1.0, 0)[0], d.p(0, z)[1], t)
    # cotas
    chain = [(ND, NPT), (NPT, ENT_BAJO), (ENT_BAJO, ENT_ALTO), (ENT_ALTO, AZ_BAJO), (AZ_BAJO, AZ_ALTO),
             (AZ_ALTO, PRETIL), (PRETIL, TINACO)]
    for a, b in chain:
        d.vdim(a, b, 8.0, 8.55)
    d.vdim(ND, TINACO, 8.0, 9.35)
    for a, b in [('A', 'B'), ('B', 'C'), ('C', 'E'), ('E', 'F')]:
        d.hdim(XA[a], XA[b], ND - 0.25, ND - 0.65)
    d.hdim(-0.07, W + 0.07, ND - 0.25, ND - 1.25)

    # llamadas de capas de azotea
    d.call(4.95, AZ_ALTO - 0.005, 0.0, 1.55, 1)
    d.call(5.35, AZ_ALTO - 0.035, 0.0, 1.20, 2)
    d.call(5.75, AZ_ALTO - 0.115, 0.0, 0.85, 3)
    d.call(5.40, ENT_ALTO - 0.16, 0.0, -0.95, 4)
    # símbolo de corte (referencia)
    return d


def build():
    doc = new_doc()
    msp = doc.modelspace()
    sheet(msp, 'CORTE Y FACHADA', 'A-01')
    fachada(msp, -1.8)
    corte(msp, 8.2)

    # leyendas
    legend(msp, 8.2 - 1.0, OY - 5.0, [
        (1, 'Lechada de cemento + impermeabilizante'),
        (2, 'Enladrillado + entortado (e = 5 cm)'),
        (3, 'Relleno de tezontle con pendiente 2% (prom. 17 cm)'),
        (4, 'Entrepiso: losa 12 + relleno 20 + piso 3 = 0.35 m'),
    ])
    mtxt(msp, [
        'ACABADOS EXTERIORES (supuestos):',
        'Muros: aplanado fino de mortero y pintura vinilica.',
        'Ventanales: cancel de aluminio con celosia.',
        'Puerta de acceso: herreria / madera.',
        'Jardinera sobre 1/2 bano: tabique 14 cm.',
    ], (-1.8 - 0.3, OY - 5.0), h=0.12)
    notes(msp, [
        '1. Cotas y niveles en metros.',
        '2. N+0.00 = nivel de piso terminado de planta baja;',
        '    patio / cochera en N-0.80; desplante N-1.50.',
        '3. Alturas: planta baja 2.20 libres + entrepiso 0.35;',
        '    planta alta 2.20 libres + azotea 0.35; pretil 0.60;',
        '    tinaco (base 0.60 + tanque 1.50) hasta N+7.20.',
        '4. El corte pasa por el eje de la escalera (y = 5.30 m);',
        '    13 peraltes de 19.6 cm y 12 huellas de 25.3 cm.',
        '5. Se ve al fondo el muro de cocina/estar (eje 3).',
        '6. Proyecto escolar: acabados y herreria supuestos.',
    ], 11.4, -9.3)
    return doc
