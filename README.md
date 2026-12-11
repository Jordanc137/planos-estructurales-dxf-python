# Planos estructurales en DXF generados con Python

Generador del juego de planos de una **casa habitación de dos niveles** (lote de 8 × 14 m) escrito en **Python con [ezdxf](https://ezdxf.mozman.at/)**. El programa no dibuja a mano: calcula la geometría y escribe archivos **DXF que se abren y editan en AutoCAD** como cualquier dibujo hecho ahí. Cada plano trae capas, cotas, ejes, notas, simbología y cuadro de datos.

![Planta de cimentación](docs/img/E-01_Cimentacion.png)

## Qué genera

| Clave | Plano | Contenido |
|---|---|---|
| **E-01** | Planta de cimentación | Zapatas corridas ZC-1 / ZC-2, zapata aislada Z-1, dalas, castillos K-1, cadena de liga, detalles de armado |
| **E-02** | Losa de entrepiso | Trabes T-1/T-2/T-3, columna C-1, hueco de escalera, tableros, sección de trabes y de losa-muro, tabla de losas |
| **E-03** | Losa de azotea | Pretil, pérgola, tinaco, bajadas pluviales, pendientes al 2 %, tableros |
| **A-01** | Corte y fachada | Fachada principal y corte transversal con niveles, escalera, losas y acabados |

En todos los planos:

- **Hoja A3 a escala 1:75**, en metros. Los detalles se marcan S/E (sin escala), pero sus cotas son reales.
- Una **capa por tipo de elemento**: `eje`, `boya`, `cotas`, `CONCRETO`, `PISO`, `CASTILLOSS`, `ACERO`, `PROYECCION`, `colindancia`, `letreros`, `cuadro`…
- **Cotas ISO-25**: coma decimal, marca diagonal, texto de 0.15 en magenta, sin ceros de más. Hay una fila de cotas de eje a eje y otra con el total a paños exteriores.
- **Ejes con boya** (círculo con letra o número), escalonados cuando dos ejes quedan muy juntos.
- **Cuadro de datos**: norte, escala gráfica, simbología, plano, clave, escala, fecha y autor.
- Salida en **PDF A3**, con fondo claro para imprimir y con fondo oscuro estilo AutoCAD.

| Losa de entrepiso | Losa de azotea | Corte y fachada |
|---|---|---|
| ![E-02](docs/img/E-02_Losa_Entrepiso.png) | ![E-03](docs/img/E-03_Losa_Azotea.png) | ![A-01](docs/img/A-01_Corte_Fachada.png) |

## Uso

```bash
pip install -r requirements.txt

python generar.py                 # 4 DXF en ./salida
python generar.py --pdf --png     # además PDF (claro y oscuro) y vistas PNG
python generar.py --autor "Tu nombre" --fecha 11/12/26 --salida mis_planos
```

En [`ejemplo_salida/`](ejemplo_salida) están los DXF y los PDF ya generados.

**Para entregar en DWG**, abre el DXF en AutoCAD y usa *Guardar como → AutoCAD 2018 DWG*. Si al abrirlo no ves el dibujo, escribe `Z` ↵ `E` ↵ (Zoom → Extensión).

## Estructura

```
generar.py            punto de entrada (CLI)
planos/
  lib.py              geometría de la casa (ejes, muros), capas, estilo de cotas, textos, ejes y boyas, hoja
  cimentacion.py      E-01: zapatas, dalas, castillos y detalles
  losas.py            E-02 y E-03: trabes, tableros, huecos, pretiles, secciones
  corte_fachada.py    A-01: fachada principal y corte transversal
  estilo.py           post-proceso: capas finales, achurados, textos, cuadro de datos, vista inicial
  render.py           vistas previas en PDF y PNG (matplotlib)
ejemplo_salida/       DXF y PDF de ejemplo
docs/                 imágenes y notas técnicas
```

### Cómo funciona

1. **Geometría.** `lib.py` define los ejes (A–F y 1–7) y los muros de cada planta en coordenadas de proyecto. Los muros y las zapatas se unen con **shapely** (`unary_union`), así que las intersecciones en T y en L quedan limpias, sin líneas encimadas.
2. **Dibujo.** Cada módulo dibuja su plano en capas de trabajo. Los detalles se dibujan a otra escala con la clase `Det`, que ajusta `dimlfac` para que las cotas muestren la medida real.
3. **Estilo.** `estilo.py` pasa las entidades a la convención final de capas, cambia los rellenos sólidos por achurados, normaliza las alturas de texto, dibuja el cuadro de datos y guarda la extensión y la vista inicial del dibujo.
4. **Revisión.** `render.py` dibuja los DXF con el backend de ezdxf para matplotlib y genera los PDF y PNG.

## Lo que aprendí construyéndolo

Un DXF puede ser válido para una librería y **AutoCAD aun así rechazarlo**, mostrando la pantalla vacía. Los problemas que encontré y cómo los resolví están en [`docs/APRENDIZAJES.md`](docs/APRENDIZAJES.md): un tipo de línea complejo que apuntaba a un archivo de formas inexistente, dos bloques que AutoCAD veía como el mismo porque no distingue mayúsculas, y una vista inicial a 1000 m. Para encontrar cada error fui probando versiones intermedias del archivo en el visor de Autodesk.

## Limitaciones

- Las dimensiones estructurales (zapatas, dalas, trabes, armados) son **propuestas para fines académicos**, sin memoria de cálculo. **No sustituyen el diseño de un ingeniero estructurista.**
- La geometría de la casa está fija en `lib.py`. Para otra casa hay que editar los ejes y los muros.
- Exporta a DXF. Para tener DWG hay que guardarlo desde AutoCAD o con un convertidor.

## Tecnologías

Python 3 · ezdxf · shapely · matplotlib

## Licencia

**Todos los derechos reservados.** El código se publica solo para que se pueda consultar como muestra de trabajo. Para usarlo, copiarlo o modificarlo hace falta permiso por escrito del autor. Ver [LICENSE](LICENSE).

---
Autor: **Jordan Breña** · [GitHub @Jordanc137](https://github.com/Jordanc137)
