# 5. Lista de materiales y montaje paso a paso

## 5.1 Lista de corte
> **Nueva versión para láser con chapa de 5,1 mm:** `cad/cadcraft/excavadora_despiece.dwg` y `cad/cadcraft/DESPIECE.md`. La tabla de abajo es la original (contrachapado de 3, 4 y 9 mm) y **no incluye el rediseño de las jeringas**: cortad desde el despiece.

| Pieza | Material | Medidas (mm) | Cant. | Agujeros |
|---|---|---|---|---|
| Chasis | contrachapado 9 | 300 × 160 | 1 | Ø6,5 en el centro |
| Soporte de eje | listón | 24 × 10 × 20 | 4 | Ø4,4 a 10 mm del borde inferior |
| Rueda | DM / contrachapado 12 (o tapas) | Ø60 | 4 | Ø4 |
| Torreta | contrachapado 9 | Ø160 | 1 | Ø6 en el centro |
| Manivela de giro | contrachapado 4 | 37 × 12 | 1 | Ø6 y Ø3,2 a 25 mm entre centros |
| Caja contrapeso | contrachapado 3 | 50 × 100 × 25 | 1 | + 250 g de lastre |
| Base de pluma (horquilla) | listón | 50 × 34 × 16 con ranura central de 25 de ancho y 15 de fondo | 1 | Ø4,4 pasante a 8 mm sobre la torreta |
| Horquilla jeringa pluma | contrachapado 3 | 20 × 10 | 2 | Ø3,2 a 4 mm del borde inferior |
| Orejeta jeringa pluma | contrachapado 3 | 30 × 10 | 2 | Ø3,2 |
| Pluma (cajón) | contrachapado 3 | 2 tiras de 290 × 30 + 2 tiras de 290 × 18 | 1 | Ø4,4 a 15 mm del extremo superior y Ø4,4 en el pie; pie redondeado a R7 por debajo |
| Orejeta del codo | contrachapado 3 | 35 × 12 | 2 | Ø3,2 |
| Placa del brazo | contrachapado 4 | 302 × 22 (extremos redondos) | 2 | Ø4,4 en los extremos (280 entre centros) + Ø3,2 a 40 mm del codo |
| Orejeta del cazo (brazo) | contrachapado 4 | 24 × 10 | 2 | Ø3,2 |
| Trasera del cazo | contrachapado 3 | 60 × 45 | 1 | — |
| Suelo del cazo | contrachapado 3 | 60 × 40 + 5 dientes triangulares de 11 × 10 en el borde | 1 | — |
| Lateral del cazo | contrachapado 3 | 45 × 40, boca cortada en 2 rectas (esquina a 22,5 / 16 mm) | 2 | — |
| Oreja del cazo | contrachapado 3 | 36 × 12 (esquinas cortadas) | 2 | Ø4,4 a 6 mm del extremo |
| Orejeta del cazo | contrachapado 4 | 27 × 32 (trapecio) | 1 | Ø3,2 a 25 mm del pasador de la muñeca |

**Tornillería** (chapa de 5,1 mm):

| Dónde | Qué | Cant. |
|---|---|---|
| Raíz de las jeringas del codo, pluma y cazo (un lado cada uno): **roscan en la madera** (agujero Ø2,6) | M3×10 | 6 |
| Raíz de la jeringa de giro (desde arriba del chasis) | M3×20 + arandela de 1,4 mm + tuerca **normal** con una gota de cola (una autoblocante no llega a entrar, y un tornillo más largo choca con la boquilla) | 1 |
| Punta del giro (manivela) y del cazo (orejeta) | M3×25 + tuerca | 2 |
| Punta de la pluma | M3×25 + tuerca | 1 |
| Orejeta de la jeringa de la pluma (atraviesa la pluma) | M3×30 + tuerca | 1 |
| Orejetas del codo (atraviesan la pluma, con 2 mm de arandelas por lado) | M3×45 + tuerca | 2 |
| Punta del codo y centro del brazo | M3×45 + tuerca | 2 |
| Goma: a través de las 2 horquillas traseras | varilla roscada M3 de 60 + 2 tuercas | 1 |
| Goma: a través de la pluma | varilla roscada M3 de 50 + 4 tuercas | 1 |
| Eje de giro | M6×50 + tuerca autoblocante | 1 |
| Pie de la pluma | varilla roscada M4 de 50 + 2 arandelas y 2 tuercas autoblocantes | 1 |
| Codo | varilla roscada M4 de 55 + 2 arandelas y 2 tuercas autoblocantes | 1 |
| Muñeca | varilla roscada M4 de 65 + 2 arandelas y 2 tuercas autoblocantes | 1 |
| Eje delantero | varilla roscada M4 de 210 + 2 arandelas y 2 tuercas autoblocantes | 1 |
| Semiejes traseros (los sujetan la polea y la rueda pegadas) | varilla Ø4 de 50 | 2 |
| Rodamiento | tirafondo Ø3×8 | 8 |

Además: arandelas M3 (entre las mejillas de punta y la pieza central quedan 2,4 mm por lado; en la punta del codo, 3,9), 2 gomas elásticas, hilo encerado o sedal para las mejillas y 8 bridas pequeñas para las uniones de los tubos.
**Hidráulica**: 4 jeringas de 10 ml y 4 de 20 ml; 2,5 m de tubo de gotero de 3 mm.

**Antes de montar:**
- Las tuercas autoblocantes de las varillas se dejan **sin apretar**: tienen que dejar girar.
- Los tirafondos del rodamiento no están dibujados (depende del rodamiento): usadlo de plantilla y marcad los agujeros **antes** de montar el contrapeso y la base de la pluma.
- La probeta lleva agujeros de 2,4 · 2,6 · 2,8. El M3 tiene que roscar con la mano sin rajar la madera; si el bueno no es 2,6, cambiad `D_ROSCA` en `diseno/geometria.py` y regenerad.

## 5.2 Orden de montaje
1. **Chasis**: pegad los 4 soportes por debajo (a 110 mm del centro, en los bordes). Pasad el eje delantero (varilla roscada M4) y montad las ruedas A y B con una arandela y una tuerca autoblocante sin apretar.
2. **Ruedas C y D**: cada una en su semieje con la polea por dentro. Deben girar **por separado**.
3. **Giro**: atornillad el rodamiento al chasis. Pasad el M6 desde abajo con la manivela, el chasis, el rodamiento y la torreta, y apretad la tuerca autoblocante **sin bloquear** el giro.
4. **Jeringas (las 4 iguales)**: abrazad el cuerpo con las 2 mejillas de base, con la aleta dentro de las ventanas, y sujetadlas dando varias vueltas de hilo encerado (o sedal) en las muescas y anudando: **una brida no cabe**. En el émbolo, las 2 mejillas de punta atrapan el disco. **No peguéis las jeringas.**
   **Giro**: la mejilla de arriba cuelga del chasis con un M3 (arandela entre medias); las mejillas de punta abrazan la manivela. El M3×25 de la manivela se pone **desde arriba, con la cabeza arriba, antes** de montar la manivela bajo el chasis (después no cabe). Comprobad que gira ±60°.
5. **Pluma**: pegad la base (horquilla) a la torreta. Montad el cajón y **no peguéis el pie**: la varilla roscada M4, con sus 2 tuercas sin apretar, debe girar suave. Poned la orejeta de la jeringa a través de la tapa y sujetadla con un M3 que atraviesa los laterales. Las orejetas del codo van por fuera, abajo, con 2 M3.
6. **Jeringa de la pluma**: meted las 2 horquillas traseras a través del fondo del contrapeso hasta la torreta. Mejillas de base entre las horquillas, mejillas de punta en la orejeta de la pluma. **Tirar = sube.** Montad las 2 varillas de la goma y las 2 gomas (`03_neumatica.md` §3.5).
7. **Contrapeso**: la caja con 250 g alrededor de las horquillas.
8. **Brazo**: montad las 2 placas a los lados de la pluma con el pasador del codo, con separadores en el punto de la jeringa y en el centro. **Antes de cerrar**, montad la jeringa del codo (base en las orejetas bajo la pluma, punta en el M3 del brazo, con arandelas a los lados).
9. **Cazo**: pegad la trasera y el suelo en ángulo recto y los dos laterales por fuera (cola + cinta mientras seca). La boca y los dientes miran **hacia la máquina**. Pegad las 2 orejas por fuera de la trasera, en las muescas laterales (quedan por fuera del brazo), y la orejeta en el centro. Unidlo con el pasador de la muñeca (varilla roscada M4 de 65 mm) y montad la jeringa del cazo sobre el brazo: empujar = cierra.
10. **Tubos y panel**: un tubo por circuito hasta el panel de mando. Cargad cada circuito como indica `03_neumatica.md` §3.4.

## 5.3 Pruebas
| Prueba | Correcto si… |
|---|---|
| Holguras | cada articulación gira suave sin agua y no "baila" más de 1 mm |
| Fugas | al empujar la maestra y pinzar el tubo, la esclava no se mueve en 30 s |
| Recorrido | pluma de −11° a +21°, codo de −45° a +43°, torreta ±60°, cazo abre y cierra del todo |
| Carga | levanta el cazo lleno (≈ 66 g de arena) con el brazo estirado y no vuelca de lado |
