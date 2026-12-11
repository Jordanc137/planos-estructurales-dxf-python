"""Vista previa de los DXF en PDF (A3 a escala 1:75) y PNG, con fondo claro u oscuro."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy

from lib import SHEET_X0, SHEET_Y0, SHEET_W, SHEET_H

A3 = (SHEET_W / 75 / 0.0254, SHEET_H / 75 / 0.0254)    # pulgadas de una hoja A3 a 1:75


def _figura(dxf, oscuro):
    doc = ezdxf.readfile(dxf)
    fig = plt.figure()
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.BLACK if oscuro else BackgroundPolicy.WHITE,
                        color_policy=ColorPolicy.COLOR, lineweight_scaling=0.6)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace())
    ax.set_xlim(SHEET_X0, SHEET_X0 + SHEET_W)
    ax.set_ylim(SHEET_Y0, SHEET_Y0 + SHEET_H)
    ax.set_aspect('equal', adjustable='box')
    ax.axis('off')
    fig.set_size_inches(*A3)
    fig.patch.set_facecolor('black' if oscuro else 'white')
    return fig


def render_pdf(dxfs, salida, oscuro=False):
    with PdfPages(salida) as pdf:
        for f in dxfs:
            fig = _figura(f, oscuro)
            pdf.savefig(fig, facecolor=fig.get_facecolor())
            plt.close(fig)


def render_png(dxf, salida, oscuro=False, dpi=90):
    fig = _figura(dxf, oscuro)
    fig.savefig(salida, dpi=dpi, facecolor=fig.get_facecolor())
    plt.close(fig)
