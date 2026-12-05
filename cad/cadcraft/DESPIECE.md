# Despiece para láser (xTool): piezas de madera

**Plano:** `cad/cadcraft/excavadora_despiece.dwg` (CadCraft, formato nativo DWG).
**Se genera con:** `python diseno/generar_despiece.py` (necesita `pip install shapely`). Lee las medidas de `diseno/geometria.py`, las mismas del 3D de SolidCraft: si cambia una medida, se vuelve a generar.

**Material:** una sola chapa de madera de **5,1 mm** para todo. Lo que en el 3D es más grueso se hace con **varias capas pegadas**. Cuando el 3D y la lista de corte antigua (`05_montaje.md` §5.1) no coinciden, **manda el 3D**.

## Capas del plano
| Capa | Color | Qué es | ¿Va al láser? |
|---|---|---|---|
| CORTE | rojo | contornos, agujeros y ranuras | **sí** (es lo único) |
| MARCAS | verde | cruces en el centro de cada agujero | no |
| TEXTOS | amarillo | nombre, a qué pieza gruesa pertenece cada capa, notas | no |
| COTAS | cian | medidas (solo en la primera de las piezas iguales) | no |

Para cortar, se exportará un SVG **solo con la capa CORTE**, a escala 1:1 en mm. Está pendiente: se hará cuando vayáis a imprimir.

## Tableros para exportar
**Archivo:** `cad/cadcraft/excavadora_tableros.dwg`, generado con `python diseno/generar_tableros.py`.
Tablero de **580 × 350 mm** (proporción 58:35). Solo lleva la **variante A** del brazo, y las piezas no tienen nombres, cotas ni marcas. Están colocadas sin orden para aprovechar la madera, con 5 mm al borde y 3 mm entre piezas:
- **Tablero 1:** 27 piezas (79 % de la madera usada).
- **Tablero 2:** 41 piezas + 13 extra (53 %). Los extras son 1 repuesto de cada pieza pequeña (lado ≤ 40 mm) y la probeta.

**Para el láser:** 4 SVG en `cad/cadcraft/svg/`, a 1:1 en mm, con el documento del tamaño del tablero (580 × 350 mm):

| Archivo | Qué lleva | En xTool |
|---|---|---|
| `tablero_1_cut.svg`, `tablero_2_cut.svg` | trazos de corte (rojo) | corte |
| `tablero_1_eng.svg`, `tablero_2_eng.svg` | números de las piezas (azul) | grabado de línea (score) |

- **Números:** cada pieza lleva grabado un número (del 1 al 81, sin repetir entre tableros), dibujado con trazos y subrayado para saber hacia dónde se lee (6 y 9). Va dentro de la pieza, a 0,8 mm como mínimo de cualquier corte, y mide entre 2 y 5 mm de alto según el sitio que haya. La leyenda número → pieza está debajo de cada tablero en el DWG (capa TEXTOS) y en `cad/cadcraft/numeros_tableros.json`.
- **Sin número (no caben):** 21, 37, 38, 39 y 81 (espaciadores Ø10) y 33, 34 y 80 (gargantas de polea Ø12).
- **Alinear el corte y el grabado:** los dos SVG de cada tablero llevan dos marcas en L de 3 mm en esquinas opuestas (abajo a la izquierda y arriba a la derecha, en el margen de 5 mm, fuera de las piezas). Así los dos archivos ocupan el mismo recuadro: en xTool, impórtalos, alinéalos por esas esquinas (o pon los dos en la misma X/Y) y **graba antes de cortar**, para que las piezas no se muevan.
- No se usa la exportación SVG de CadCraft porque guarda el tamaño en píxeles y añade un fondo blanco.

**Probeta (en el tablero 2):** una placa de 64 × 40 con una esquina cortada. Con la esquina a la izquierda:
- 5 ranuras de 10 mm de largo y **4,9 · 5,0 · 5,1 · 5,2 · 5,3** de ancho.
- 4 agujeros de **Ø3,8 · 4,0 · 4,2 · 4,4**, para ver cuál aprieta bien la varilla de Ø4 en las ruedas y poleas.

Va con un **diente** de 10 × 5,1 que se prueba en cada ranura. Con el resultado, se ajustan las ranuras y los agujeros y se regenera todo (ver «Preguntas al profe» 1 y 3).

Capas del DWG: CORTE (rojo, lo que se corta), GRABADO (azul, los números de las piezas), TABLERO (el borde, no se corta) y TEXTOS (el número de tablero y la leyenda de números).

## Piezas gruesas hechas con varias capas (apuntado)
| Pieza | En el 3D | Aquí | Capas | Cómo se marcan en el plano |
|---|---|---|---|---|
| Chasis | 9 mm | 10,2 mm | 2 | «CHASIS capa 1 / capa 2» |
| Soporte de eje (×4) | listón de 10 | 10,2 mm | 2 cada uno | «SOPORTE EJE A capa 1 / 2»… |
| Rueda (×4) | 12 mm | 15,3 mm | 3 cada una | capa 1 exterior con llanta, capa 2 central con los tacos desfasados, capa 3 interior |
| Polea (×2) | 4 mm | 15,3 mm | 3 cada una | pestaña Ø18, garganta Ø12, pestaña Ø18 (para la goma de la transmisión) |
| Torreta | 9 mm | 10,2 mm | 2 | la capa 2 (arriba) lleva las ranuras de la base de la pluma, las horquillas y el contrapeso |
| Base de la pluma | listón 50×34×16 | 2 mejillas | — | en vez del listón con ranura: dos placas verticales encajadas en la torreta |
| Contrapeso | bloque | caja de 5 paneles | — | fondo, 2 paredes largas y 2 cortas, sin tapa |
| Pluma | sólido | cajón de 4 placas | — | 2 laterales 1:1 del 3D con el pie a R7, tapa y fondo con dientes |

Todas las capas de una misma pieza tienen los **mismos agujeros**: al pegarlas, pasad una varilla o broca por el agujero para alinearlas.

## Uniones con dientes
- Chasis ← soportes de eje y horquillas de la jeringa de giro: diente de 10,2 mm que atraviesa las 2 capas.
- Torreta (capa 2) ← mejillas de la base de la pluma, horquillas de la jeringa de la pluma y paredes del contrapeso.
- Contrapeso: dedos en las esquinas. Los dientes de las paredes cruzan el fondo y entran en la torreta.
- Pluma: tapa y fondo con 4 dientes por lado en las muescas de los laterales.
- Cazo: la trasera y el suelo se unen con 5 dedos. Ambos llevan dientes que entran en los laterales, y las orejas y la orejeta entran en ranuras de la trasera.
- Panel de mando: las 2 placas entran con 3 dientes en la base.
- Las piezas paralelas pegadas cara con cara (las capas, y las orejetas de la pluma contra los laterales) no pueden llevar dientes. Van con cola y un tornillo M3 que las aprieta y las alinea.

## Dos variantes del brazo
- **A (con espaciadores de madera):** placas con 2 ranuras, 2 **travesaños** que unen las placas por debajo, y 4 **anillos** Ø10 para los M3 de las jeringas (a cada lado del ojal; completad con arandelas).
- **B (sin ellos):** placas lisas. Los separadores son tubo o arandelas, como en el 3D.

Se corta una de las dos. En el plano están las dos.

## Panel de mando: sí hace falta
Sin soporte, las 4 maestras (60 ml del codo y 20 ml del cazo, el giro y la pluma) se mueven al empujar, y no se pueden manejar varias a la vez. El panel tiene una base de 200×80 y dos placas con cunas en U:
- La placa «tope» queda delante de las aletas: al empujar el émbolo, la jeringa no se va hacia delante.
- La placa «apoyo» sostiene el cuerpo por la parte de la boquilla.
- Las cunas miden Ø de la jeringa + 0,6 mm (30,6 y 22,6). Al tirar del émbolo, sujetad la jeringa con la mano o con una goma.

## Cambios respecto al 3D (por la chapa de 5,1 mm)
1. **Alturas:** chasis y torreta pasan a 10,2 mm, así que todo lo que hay encima sube 2,4 mm. La pluma, el brazo y las jeringas guardan las mismas distancias entre ellos, porque todo se mide desde la cara de arriba de la torreta.
2. **Ruedas** de 15,3 mm (la cara interior sigue a y = ±83). **Eje delantero: 200 mm** (antes 194). **Semiejes traseros: 50 mm** (antes 35).
3. **Soportes de eje** a 3 mm del borde del chasis (y = 66,8–77) para que la ranura no quede abierta al borde.
4. **Poleas** de 3 capas (Ø18/Ø12/Ø18) a y = 50–65,3. **En el 3D la polea Ø22 se mete 1 mm en el chasis**; con Ø18 queda 1 mm de holgura.
5. **Horquillas de las jeringas de giro y pluma:** mantienen el hueco de 16 mm, y las placas crecen hacia fuera. La horquilla de la pluma ahora se apoya sobre la torreta y encaja en ella con 2 dientes. En el 3D estaba en voladizo y pegada solo al canto.
6. **Orejetas de la pluma** (codo y jeringa de la pluma) por **fuera** de los laterales: con 5,1 mm el hueco interior del cajón es de 13,8 mm, y la jeringa de 10 ml (Ø17) no cabría. Llevan un M3 que atraviesa la pluma.
7. **Placas del brazo** de 5,1 mm (|y| 12,5–17,6). La orejeta del cazo va dentro de la propia placa. El agujero del espaciador del codo (a 8 mm del eje) **en el 3D quedaba a 1,4 mm del borde**: he añadido un lóbulo.
8. **Orejas del cazo** movidas a |y| 18–23,1 para que queden por fuera de las placas del brazo. Hay que alargar el pasador de la muñeca.
9. **Cazo:** el exterior sigue a 60 mm, pero el interior pasa de 54 a 49,8 mm. La capacidad baja de 44 a **≈ 40 ml** (≈ 60 g de arena). Los dientes empiezan 1 mm más adelante para no chocar con los laterales.
10. **Masas (estimadas, 0,6 g/cm³):** la pluma pasa de 49 a ≈ 75 g y el brazo de 39 a ≈ 44 g. **Hay que recalcular `diseno/fisica.py`** (vuelco y fuerzas) con estas masas.

## Tornillería que cambia
| Elemento | Antes | Ahora |
|---|---|---|
| Eje delantero (varilla Ø4) | 194 | 200 |
| Semiejes traseros (Ø4) | 35 | 50 (×2) |
| Pasador del pie de la pluma (Ø4) | 38 | 40 |
| Pasador del codo (Ø4) | 37 | 40 |
| Pasador de la muñeca (Ø4) | 42 | 50 |
| Pasadores de las horquillas (giro, pluma) | 24 | M3×30 |
| Orejetas de la pluma: raíz del codo y punta de la pluma | 26 | M3×40 |
| Orejetas contra la pluma (nuevos) | — | 2 × M3×35 |
| M3 del brazo (codo, cazo, centro) | 33 | M3×40 |

## Preguntas al profe
1. **Ancho de corte (kerf) del xTool** en esta chapa: suele ser 0,1–0,2 mm. Ahora los dientes y las ranuras miden exactamente 5,1, así que quedarán un poco flojos. ¿Lo compensamos (dientes +kerf, ranuras −kerf) o lo dejamos y pegamos con cola? Propuesta: cortar primero una **probeta** con un diente y varias ranuras de 4,9 a 5,3.
2. ¿La chapa mide **5,1 mm en todo el tablero**? Medir con calibre en varios puntos. Si cambia, se cambia `T` en el script y se regenera.
3. **Agujeros** con los diámetros del modelo (Ø3,2 para M3, Ø4,4 para la varilla Ø4, Ø6 y Ø6,5 para el M6). El láser los hace un poco más grandes (kerf). En las ruedas y las poleas (Ø4 apretado sobre el eje), ¿hace falta reducirlos?
4. ¿Qué **tamaño de tablero** cabe en el xTool? Hace falta para colocar las piezas antes de exportar el SVG.
5. ¿Contrachapado o DM? ¿Qué cola recomienda para las capas?
6. ¿Os parece bien recalcular la física con las masas nuevas (pluma ≈ 75 g)?
7. Variante del brazo: ¿A (travesaños de madera) o B (tubos/arandelas)?

## Software xTool
xTool Creative Space (XCS) importa SVG y asigna el proceso (cortar, marcar o grabar) por color o capa. El SVG final llevará un solo color, todo para cortar, con trazo fino y en mm. Si más adelante queréis grabar los nombres, se añade una segunda capa de color con los textos.
