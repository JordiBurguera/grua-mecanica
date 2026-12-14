# 2. Física: peso, fuerzas, articulaciones y estabilidad

*Rol: Físico.* Todos los números salen de `diseno/fisica.py` (resultado completo en `calculos_resultado.txt`). Si cambiáis una medida en `diseno/geometria.py`, volved a ejecutar `python diseno/fisica.py`.

## 2.1 Materiales supuestos (confirmadlos)
No sé exactamente qué material tenéis, así que he supuesto lo típico del taller de tecnología:

| Uso | Material | Densidad |
|---|---|---|
| Chasis, torreta | Contrachapado / DM 9–10 mm | 0,65 g/cm³ |
| Pluma (cajón 30×24) | Contrachapado 3 mm | 0,65 g/cm³ |
| Brazo (2 placas) | Contrachapado 4 mm | 0,65 g/cm³ |
| Cazo | Placas planas de contrachapado 3 mm (trasera, suelo con dientes y 2 laterales) | 0,65 g/cm³ |
| Ejes | Varilla roscada M4 o varilla de acero Ø4 | — |
| Pasadores | Tornillo M3 + tuerca autoblocante | — |
| Giro torreta | Rodamiento "lazy susan" 100 mm (o 2 CDs con canicas) + tornillo M6 | — |

Las masas de abajo ya son las del despiece en chapa de 5,1 mm.

## 2.2 Masas estimadas
| Pieza | Masa |
|---|---|
| Chasis + soportes + ejes | ≈ 350 g |
| 4 ruedas | ≈ 112 g |
| Torreta + rodamiento | ≈ 193 g |
| Pluma | 75 g |
| Brazo | 44 g |
| Cazo vacío | 20 g |
| Carga (cazo de 44 ml lleno a ras de arena seca, 1,5 g/cm³) | 66 g |
| Jeringa 10 ml con agua, mejillas y tubo | 28 g c/u |

## 2.3 Articulaciones: recorrido y fuerza
Las 4 jeringas de la máquina son de **10 ml**, con **105 mm entre pasadores cerradas y 50 mm de recorrido** (155 abiertas). El "brazo de palanca" es la distancia del pasador de giro a la línea de la jeringa.

| Articulación | Palanca | Giro | Fuerza máx. | Presión | Fuerza de la mano (maestra 20 ml) |
|---|---|---|---|---|---|
| **Pluma** (tirar = sube) | 80–91 mm | **−11,5° … +21°** (32°) | 8,3 N | −0,68 bar (vacío) | 23 N |
| **Codo** (empujar = sube) | 25–36 mm | **−45,5° … +43°** (88°) | 13,9 N | 1,02 bar | 34 N |
| **Cazo** (empujar = cierra) | ≥ 9 mm | **−64° … +68°** (132°) | — | 0,41 bar | 15 N |
| **Giro** (manivela 25 mm) | 25 mm | **−60° … +60°** (120°) | rozamiento | 0,33 bar | 13 N |

- **La pluma** carga con todo (0,66 N·m). Su jeringa va **detrás**, porque delante chocaba con la del codo: para subir hay que **tirar** de la maestra. Poned una goma de la pluma a la parte trasera de la torreta para ayudarla.
- El cazo toca el suelo con el codo a **−23°** (pluma en 0°). Por debajo está excavando.
- El cazo no tiene punto muerto en todo su recorrido. En −64° su orejeta toca el disco del émbolo y hace de tope.

## 2.4 Estabilidad al vuelco
Caso peor: brazo de **lado**, pluma bajada, totalmente estirado (centro del cazo a 462 mm del eje) y con el cazo lleno.

| Contrapeso en la torreta | Coeficiente de seguridad |
|---|---|
| 0 g | 1,30 (justo) |
| 150 g | 1,76 |
| **250 g** | **2,07 ✔ (recomendado)** |

→ Poned **250 g** (tuercas, monedas o plomos de pesca) dentro de la caja del contrapeso. Las dos horquillas de la jeringa de la pluma la atraviesan, así que rellenad alrededor de ellas.

## 2.5 Resistencia de pasadores y pluma
| Comprobación | Valor | Límite | |
|---|---|---|---|
| Pasador bambú Ø3 | 1,0 MPa | ~20 MPa | ✔ |
| Aplastamiento en contrachapado 4 mm | 0,6 MPa | ~8 MPa | ✔ |
| Flexión en el pie de la pluma | 0,19 MPa | ~30 MPa | ✔ |

Conclusión: **la estructura sobra con mucho margen**. Los problemas reales serán **holguras** (agujeros ovalados), **rozamiento** y las **burbujas en el agua**, no la rotura. Por eso:
- Los pasadores de la raíz de las jeringas son tornillos cortos que entran por un solo lado: **no atraviesan la boquilla**.
- Agujeros **0,2–0,4 mm mayores** que el pasador (pasador Ø3 → broca 3,2; eje Ø4 → broca 4,4).
- Arandelas entre piezas que giran y un poco de **vaselina o grafito** (nada de aceite en las jeringas de goma).
