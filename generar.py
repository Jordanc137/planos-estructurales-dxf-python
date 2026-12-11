"""Genera el juego de planos estructurales de la casa en DXF (y opcionalmente PDF y PNG).

Uso:
    python generar.py                      # DXF en ./salida
    python generar.py --pdf --png          # además PDF (claro y oscuro) y vistas previas PNG
    python generar.py --salida mis_planos --autor "Tu nombre" --fecha 11/12/26
"""
import argparse
import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'planos'))

import cimentacion        # noqa: E402
import losas              # noqa: E402
import corte_fachada      # noqa: E402
import estilo             # noqa: E402

PLANOS = [
    ('E-01_Cimentacion', 'PLANTA DE CIMENTACION', 'E-01', cimentacion.build),
    ('E-02_Losa_Entrepiso', 'LOSA DE ENTREPISO', 'E-02', losas.entrepiso),
    ('E-03_Losa_Azotea', 'LOSA DE AZOTEA', 'E-03', losas.azotea),
    ('A-01_Corte_Fachada', 'CORTE Y FACHADA', 'A-01', corte_fachada.build),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--salida', default='salida', help='carpeta de salida (default: salida)')
    ap.add_argument('--autor', default='Jordan Breña', help='nombre en el cuadro de datos')
    ap.add_argument('--fecha', default=date.today().strftime('%d/%m/%y'), help='fecha en el cuadro de datos')
    ap.add_argument('--pdf', action='store_true', help='genera PDF de fondo claro y oscuro')
    ap.add_argument('--png', action='store_true', help='genera vistas previas PNG')
    a = ap.parse_args()

    os.makedirs(a.salida, exist_ok=True)
    rutas = []
    for nombre, titulo, clave, build in PLANOS:
        ruta = os.path.join(a.salida, nombre + '.dxf')
        build().saveas(ruta)
        estilo.aplicar(ruta, titulo, clave, a.fecha, a.autor)
        rutas.append(ruta)
        print('  DXF ', ruta)

    if a.pdf or a.png:
        import render
        if a.pdf:
            for oscuro, nom in ((False, 'Planos_Casa.pdf'), (True, 'Planos_Casa_fondo_oscuro.pdf')):
                render.render_pdf(rutas, os.path.join(a.salida, nom), oscuro=oscuro)
                print('  PDF ', os.path.join(a.salida, nom))
        if a.png:
            for r in rutas:
                png = r[:-4] + '.png'
                render.render_png(r, png, oscuro=True)
                print('  PNG ', png)


if __name__ == '__main__':
    main()
