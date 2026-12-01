# 1. Análisis del boceto

![boceto](cad/render/lateral_reposo.png)

## Qué se ve en el dibujo

| # | Elemento del boceto | Interpretación | Articulación | Accionamiento |
|---|---|---|---|---|
| 1 | Plataforma rectangular con 4 ruedas | **Chasis** 300 × 160 mm | — (fijo) | — |
| 2 | "Rodes mecàniques independents", "C, D tracció trassera" | Cada rueda gira sola; las traseras **C** y **D** tienen eje propio (tracción) | 4 ejes de rueda | Mecánico (empujar / polea). Opcional: trinquete neumático |
| 3 | "Suport que gira" + flecha curva | **Torreta** circular Ø160 que gira sobre el chasis | Giro vertical (eje Z) | Jeringa 5 ml + manivela bajo el chasis |
| 4 | Barra recta inclinada que sale de la torreta | **Pluma** a ~60° que **sube y baja** (no está en el boceto: añadida después) | Bisagra horizontal (eje Y) en el pie | Jeringa 5 ml delante de la torreta |
| 5 | Flecha doble curva en el vértice superior | **Codo**: el brazo (balancín) sube y baja | Bisagra horizontal (eje Y) | Jeringa 10 ml bajo la pluma |
| 6 | Barra larga descendente | **Brazo / balancín** de 280 mm | — | — |
| 7 | Flecha ↑ y flecha circular en el extremo | **Muñeca**: el cazo bascula para cargar y descargar | Bisagra horizontal (eje Y) | Jeringa 10 ml sobre el brazo |
| 8 | Forma de "C" al final | **Cazo** de retroexcavadora con 5 dientes, de **placas planas** (sin superficies curvas), más ancho que el brazo y abierto hacia la máquina | — | — |

**Grados de libertad neumáticos: 4** (giro, pluma, codo, cazo). Las ruedas son mecánicas.

## Decisiones que he tomado (revisadlas)

0. **Cazo como en las excavadoras normales** (cambio posterior, según el dibujo del equipo): placa trasera, suelo con 5 dientes triangulares y dos laterales con la boca en dos tramos rectos. 60 mm de ancho frente a los 33 mm del brazo. Abre hacia la máquina, así que **empujar la jeringa cierra el cazo y excava**, que es el sentido con más fuerza.
1. **Pluma móvil** (cambio respecto al dibujo, donde era fija): gira en un pasador en su pie entre **−10,5° y +20,5°**, empujada por una 4.ª jeringa de 5 ml que va desde una horquilla delante de la torreta hasta unas orejetas bajo la pluma (a 100 mm del pie). La base de la pluma pasa a ser una horquilla y el pie de la pluma se recorta a una lengüeta R7 para que no roce el disco.
2. **Tracción trasera C-D**: las ruedas traseras van en **semiejes independientes** con una polea Ø22 mm cada una. Así la tracción se puede hacer con una goma elástica y una manivela, o con dos motores pequeños, y también permite girar el vehículo (si C y D van a distinta velocidad). He entendido "mecàniques" como "no neumáticas". Si queríais que también fueran por aire, está descrito un trinquete neumático opcional.
3. El **giro de la torreta** se hace desde **debajo del chasis** (manivela + jeringa escondida), como el motor de giro de una excavadora real. Así nada choca con el contrapeso al girar.

## Ejes de referencia (en todos los archivos)
X = hacia delante (hacia el cazo) · Y = izquierda · Z = arriba · suelo en z = 0 · medidas en mm.
