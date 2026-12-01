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
| Pasadores | Tornillo M3 + tuerca autoblocante (o palillo de bambú Ø3) | — |
| Giro torreta | Rodamiento "lazy susan" 100 mm (o 2 CDs con canicas) + tornillo M6 | — |

Si usáis cartón pluma o madera de balsa, el brazo pesa menos, así que todo funciona igual o mejor. Lo que **no** conviene es hacer la pluma de listón macizo: pesaría 100 g en lugar de 49 g.

## 2.2 Masas estimadas
| Pieza | Masa |
|---|---|
| Chasis + soportes + ejes | ≈ 310 g |
| 4 ruedas | ≈ 88 g |
| Torreta + rodamiento | ≈ 158 g |
| Pluma | 49 g |
| Brazo | 39 g |
| Cazo vacío | 20 g |
| Carga (cazo de 44 ml lleno a ras de arena seca, 1,5 g/cm³) | 66 g |
| Jeringa 10 ml montada | 8 g c/u |

## 2.3 Articulaciones: recorrido y fuerza
El "brazo de palanca" es la distancia perpendicular del pasador de giro a la línea de la jeringa. Cuanto mayor es, más fuerza da y menos ángulo gira.

| Articulación | Jeringa esclava | Palanca | Giro conseguido | Par de carga máx. | Fuerza en la esclava | Presión |
|---|---|---|---|---|---|---|
| **Pluma** | 5 ml (pasadores 78→118 mm) | 67–77 mm | **−10,5° … +20,5°** (31°) | 0,53 N·m | 9,8 N | **0,80 bar** |
| **Codo** | 10 ml (pasadores 95→150 mm) | 21–41 mm | **−47,5° … +39°** (86°) | 0,33 N·m | 12,8 N | **0,77 bar** |
| **Cazo** | 10 ml | 25 mm | −60° … +90° (topes) | 0,03 N·m | 4,6 N | 0,28 bar |
| **Giro torreta** | 5 ml + manivela r = 25 mm | 25 mm | **−51° … +56°** (108°) | ≈ 0,003–0,044 N·m | < 5 N | 0,39 bar |

- **La pluma** carga con todo el brazo y el cazo (el par más grande, 0,53 N·m), pero su jeringa tiene mucha palanca (≈ 75 mm), así que basta con una de 5 ml. Empujar = sube. Con la pluma bajada −10° el cazo toca el suelo con el codo a solo −4°.
- El cazo toca el suelo con el codo a **−23°** (pluma en 0°). Entre −23° y −47,5° el cazo está **excavando**, así que el brazo llega de sobra al suelo.
- **El codo trabaja empujando**: la jeringa está bajo la pluma y al estirarse **levanta** el brazo. Esto es importante. Empujar con aire da hasta ~1 bar con la mano, pero tirar (vacío) da como mucho ~0,5 bar.
- **El cazo excava empujando**: abre hacia la máquina, así que la jeringa, al estirarse, lo cierra y arrastra la tierra hacia dentro (+ = abre / descarga, − = cierra / recoge).
- Se ha evitado el **punto muerto**: el cazo tiene topes a −60° y +90° para que la palanca no baje nunca de 10 mm.

## 2.4 Estabilidad al vuelco
Caso peor: brazo girado **de lado**, con la **pluma bajada** y totalmente estirado (centro del cazo a 459 mm del eje de giro) y con el cazo lleno (66 g). Se toma el vuelco sobre la línea de las ruedas (y = 89 mm).

| Contrapeso en la torreta | Coeficiente de seguridad |
|---|---|
| 0 g | 1,25 (justo) |
| 150 g | 1,78 |
| **250 g** | **2,13 ✔ (recomendado)** |

→ Poned **250 g** (tuercas, monedas o plomos de pesca) dentro de la caja **Contrapeso** 50×100×25 mm de la parte trasera de la torreta, igual que en las excavadoras reales.

## 2.5 Resistencia de pasadores y pluma
| Comprobación | Valor | Límite | |
|---|---|---|---|
| Pasador bambú Ø3 (cortadura doble) | 0,8 MPa | ~20 MPa | ✔ |
| Aplastamiento en contrachapado 4 mm | 0,5 MPa | ~8 MPa | ✔ |
| Flexión en el pie de la pluma | 0,19 MPa | ~30 MPa | ✔ |

Conclusión: **la estructura sobra con mucho margen**. Los problemas reales serán **holguras** (agujeros ovalados), **rozamiento** y la **compresibilidad del aire**, no la rotura. Por eso:
- Usad **dos placas** en cada articulación (horquilla): el pasador trabaja a cortadura doble y no se tuerce.
- Agujeros **0,2–0,4 mm mayores** que el pasador (pasador Ø3 → broca 3,2; eje Ø4 → broca 4,4).
- Arandelas entre piezas que giran y un poco de **vaselina o grafito** (nada de aceite en las jeringas de goma).
