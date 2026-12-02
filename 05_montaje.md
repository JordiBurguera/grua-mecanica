# 5. Lista de materiales y montaje paso a paso

## 5.1 Lista de corte
> **Nueva versión para láser con chapa de 5,1 mm:** `cad/cadcraft/excavadora_despiece.dwg` y `cad/cadcraft/DESPIECE.md`. La tabla de abajo es la original (contrachapado de 3, 4 y 9 mm).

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

**Tornillería**: varilla Ø4 (194 mm + 37 mm del codo + 42 mm de la muñeca + 38 mm del pie de la pluma), tornillo M6×45 + tuerca autoblocante, 6 tornillos M3×30 + tuercas autoblocantes, arandelas, bridas pequeñas.
**Neumática**: jeringas 2 × 10 ml, 2 × 5 ml, 3 × 20 ml, 1 × 60 ml; 2,5 m de tubo de gotero de 3 mm.

## 5.2 Orden de montaje
1. **Chasis**: pegad los 4 soportes por debajo (a 110 mm del centro, en los bordes). Pasad el eje delantero y montad las ruedas A y B con una arandela y un tope (gota de termofusible o tuerca).
2. **Ruedas C y D**: cada una en su semieje con la polea por dentro. Deben girar **por separado**.
3. **Giro**: atornillad el rodamiento al chasis. Pasad el M6 desde abajo con la manivela, el chasis, el rodamiento y la torreta, y apretad la tuerca autoblocante **sin bloquear** el giro.
4. **Jeringa de giro (5 ml)**: bajo el chasis. Boquilla en la horquilla trasera (x = −98, y = +25) y émbolo en el pasador de la manivela. Comprobad que gira unos ±50°.
5. **Pluma**: pegad la base (horquilla) a la torreta, 10 mm por delante del centro. Montad el cajón y **no lo peguéis**: pasad la varilla Ø4 por la base y el pie de la pluma, que debe girar suave. Pegad las orejetas del codo bajo la pluma (a 130 mm del pie) y las de la jeringa de la pluma (a 100 mm del pie).
6. **Jeringa de la pluma (5 ml)**: pegad las 2 horquillas en el frente de la torreta (muesca de 16 mm en el disco para que pase la jeringa). Boquilla en esa horquilla (x = 87, z = 56) y émbolo en las orejetas bajo la pluma. Con la jeringa cerrada la pluma queda a −10°; abierta, a +20°.
7. **Contrapeso**: la caja con 250 g en la parte trasera de la torreta.
8. **Brazo**: montad las 2 placas a los lados de la pluma con el pasador del codo, con separadores en el punto de la jeringa y en el centro. **Antes de cerrar**, meted la jeringa de 10 ml del codo (boquilla en las orejetas de la pluma y émbolo en el separador del brazo).
9. **Cazo**: pegad la trasera y el suelo en ángulo recto y los dos laterales por fuera (cola + cinta mientras seca). La boca y los dientes miran **hacia la máquina**. Pegad las 2 orejas por fuera de la trasera, a 17 mm del centro (quedan por fuera del brazo), y la orejeta en el centro. Unidlo con el pasador de la muñeca (varilla Ø4 de 42 mm) y montad la jeringa del cazo sobre el brazo: empujar = cierra.
10. **Tubos y panel**: un tubo por circuito hasta el panel de mando. Cargad cada circuito como indica `03_neumatica.md` §3.4.

## 5.3 Pruebas
| Prueba | Correcto si… |
|---|---|
| Holguras | cada articulación gira suave sin aire y no "baila" más de 1 mm |
| Fugas | al empujar la maestra y pinzar el tubo, la esclava no se mueve en 30 s |
| Recorrido | pluma de −10° a +20°, codo de −47° a +39°, torreta ±50°, cazo abre y cierra del todo |
| Carga | levanta el cazo lleno (≈ 66 g de arena) con el brazo estirado y no vuelca de lado |
