# 1. Análisis del boceto

![boceto](cad/render/lateral_reposo.png)

## Qué se ve en el dibujo

| # | Elemento del boceto | Interpretación | Articulación | Accionamiento |
|---|---|---|---|---|
| 1 | Plataforma rectangular con 4 ruedas | **Chasis** 300 × 160 mm | — (fijo) | — |
| 2 | "Rodes mecàniques independents", "C, D tracció trassera" | Cada rueda gira sola; las traseras **C** y **D** tienen eje propio (tracción) | 4 ejes de rueda | Mecánico (empujar / polea). Opcional: trinquete neumático |
| 3 | "Suport que gira" + flecha curva | **Torreta** circular Ø160 que gira sobre el chasis | Giro vertical (eje Z) | Jeringa 5 ml + manivela bajo el chasis |
| 4 | Barra recta inclinada que sale de la torreta | **Pluma** fija a ~60° (no hay flecha en su base) | — (fija a la torreta) | — |
| 5 | Flecha doble curva en el vértice superior | **Codo**: el brazo (balancín) sube y baja | Bisagra horizontal (eje Y) | Jeringa 10 ml bajo la pluma |
| 6 | Barra larga descendente | **Brazo / balancín** de 280 mm | — | — |
| 7 | Flecha ↑ y flecha circular en el extremo | **Muñeca**: el cazo bascula para cargar y descargar | Bisagra horizontal (eje Y) | Jeringa 10 ml sobre el brazo |
| 8 | Forma de "C" al final | **Cazo** con dientes | — | — |

**Grados de libertad neumáticos: 3** (giro, codo, cazo). Las ruedas son mecánicas.

## Decisiones que he tomado (revisadlas)

1. **Pluma fija**, como en el dibujo. Si queréis más alcance vertical se puede añadir una 4.ª jeringa en el pie de la pluma; la torreta ya deja sitio (ver `03_neumatica.md`, "Mejora opcional").
2. **Tracción trasera C-D**: las ruedas traseras van en **semiejes independientes** con una polea Ø22 mm cada una. Así la tracción se puede hacer con una goma elástica y una manivela, o con dos motores pequeños, y también permite girar el vehículo (si C y D van a distinta velocidad). He entendido "mecàniques" como "no neumáticas". Si queríais que también fueran por aire, está descrito un trinquete neumático opcional.
3. El **giro de la torreta** se hace desde **debajo del chasis** (manivela + jeringa escondida), como el motor de giro de una excavadora real. Así nada choca con el contrapeso al girar.

## Ejes de referencia (en todos los archivos)
X = hacia delante (hacia el cazo) · Y = izquierda · Z = arriba · suelo en z = 0 · medidas en mm.
