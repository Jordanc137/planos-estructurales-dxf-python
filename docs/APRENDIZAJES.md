# Notas técnicas: por qué AutoCAD abría los DXF "vacíos"

Los archivos pasaban la auditoría de ezdxf con 0 errores. Aun así, AutoCAD los abría con la pantalla negra y el visor de Autodesk respondía `AutoCAD-InvalidFile · El diseño está vacío`. Estos son los problemas que encontré y cómo los resolví.

## 1. Vista inicial a 1000 m

**Síntoma:** el archivo abre, pero solo se ve el icono de ejes X/Y.
**Causa:** el viewport `*Active` y `$EXTMIN/$EXTMAX` quedaban con valores por defecto. AutoCAD mostraba una vista de 1000 m de alto y la hoja de 31 m se veía como un punto.
**Solución:** `ezdxf.zoom.extents(msp)` y guardar la extensión en `msp.dxf.extmin/extmax`. ezdxf copia esos valores al encabezado al guardar, y si se escriben directo en `doc.header` los sobrescribe.

## 2. Tipo de línea complejo sin su archivo de formas

**Síntoma:** `AutoCAD-InvalidFile`.
**Causa:** al copiar todos los tipos de línea de una plantilla se coló `BATTING`, la línea en zigzag para aislantes. Ese tipo apunta (código de grupo 340) a un estilo de formas `.shx` que no venía en el archivo, y esa referencia rota invalida todo el dibujo.
**Solución:** copiar solo los tipos de línea simples que se usan (`ACAD_ISO04W100`, `DASHED2`) y revisar que ningún puntero 330/340/350/360 apunte a un handle inexistente.

## 3. Dos bloques con el "mismo" nombre

**Síntoma:** seguía inválido después de corregir lo anterior.
**Cómo lo encontré:** subí al visor 4 archivos, cada uno con un paso más del proceso (línea simple → plano sin estilo → con capas → completo). Los tres primeros abrieron y el último no, así que el problema estaba en el último paso.
**Causa:** el estilo de cotas crea el bloque de flecha `_ARCHTICK`, y la franja copiada de la plantilla traía un `INSERT` del bloque `_ArchTick`. ezdxf los trata como dos bloques distintos, pero **AutoCAD no distingue mayúsculas de minúsculas**, así que los ve como un nombre duplicado.
**Solución:** dibujar el cuadro de datos con entidades simples (líneas, textos, arcos), sin bloques.

## 4. Capas que desaparecían

**Causa:** el mismo detalle de mayúsculas. Borrar la capa de trabajo `BOYA` también borraba `boya`.
**Solución:** renombrar la capa existente (`layer.dxf.name = 'boya'`) en lugar de crear una nueva y borrar la vieja.

## Lección general

Que ezdxf diga "0 errores" no garantiza que AutoCAD acepte el archivo. Ahora reviso tres cosas antes de dar un DXF por terminado:

1. que no haya referencias rotas (handles 330/340/350/360);
2. que no haya nombres duplicados ignorando mayúsculas (bloques, capas, estilos);
3. que el archivo abra en el visor gratuito de Autodesk (viewer.autodesk.com).
