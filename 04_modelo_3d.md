# 4. Modelo 3D en SolidCraft

*Rol: diseñador 3D.*

**Archivo:** `cad/excavadora_neumatica.sc` → abridlo en SolidCraft.

## 4.1 Cómo se ha construido
Todo el modelo se genera por código a partir de **una sola tabla de medidas** (`diseno/geometria.py`):
1. `python diseno/generar_cad.py` → crea los lotes `cad/1_chasis.json` … `5_jeringas.json` (piezas).
2. `python diseno/generar_juntas.py` → crea `6_componentes.json`, `7_juntas.json` y `8_cierre_*.json` (articulaciones).
3. Se ejecutan en SolidCraft en ese orden.

Si cambiáis una medida (por ejemplo la longitud del brazo), volved a generar y la física se recalcula con los mismos números.

## 4.2 Componentes (18)
| Componente | Contiene |
|---|---|
| **Chasis** (fijo al suelo) | placa, 4 soportes de eje, eje delantero, horquilla de la jeringa de giro |
| Rueda_A, Rueda_B | ruedas delanteras |
| Rueda_C, Rueda_D | ruedas traseras + semieje + polea (tracción) |
| **Torreta** | rodamiento, disco (con muesca delantera), eje de giro, manivela, contrapeso, base de pluma en horquilla, pasador de la pluma, horquilla de la jeringa de la pluma |
| **Pluma** | pluma (pie recortado a lengüeta R7), orejetas del codo, orejetas de la jeringa de la pluma |
| **Brazo** | 2 placas, orejetas del cazo, pasadores y separadores |
| **Cazo** | solo placas planas: trasera, suelo con 5 dientes triangulares, 2 laterales, 2 orejas del pasador y la orejeta de la jeringa |
| J_Pluma / J_Codo / J_Cazo / J_Giro (_Cuerpo y _Embolo) | cada jeringa esclava en 2 piezas: cuerpo y émbolo |

## 4.3 Articulaciones (20 juntas)
| Junta | Tipo | Límites |
|---|---|---|
| Giro_Torreta | revoluta Z | −51,5° … +56° |
| Pie_Pluma | revoluta Y (+ = sube) | −10,5° … +20,5° |
| Codo | revoluta Y (+ = sube) | −47,5° … +39° |
| Muneca | revoluta Y (+ = abre / descarga, − = cierra / recoge) | −60° … +90° |
| Eje_Rueda_A…D | revoluta Y | libre |
| J_*_Raiz / J_*_Carrera / J_*_Punta | pasador + deslizadera + pasador | carrera real de cada jeringa |

Cada jeringa forma un **lazo cerrado** (pasador, deslizadera y pasador). Al mover una articulación, la jeringa se alarga o se acorta sola, exactamente como en la realidad.

**Verificación**: con el codo a +30°, SolidCraft da un alargamiento de la jeringa de **20,65 mm** (el cálculo a mano daba 20,7 mm). Con la torreta a 40°, el émbolo de giro recorre **−15,86 mm** (cálculo: −15,86 mm). Con la pluma a +20° y −10°, la jeringa de la pluma se alarga **+24,80 mm** y **−13,27 mm** (cálculo: +24,80 y −13,27 mm). ✔

## 4.4 Movimiento renderizado
Estudio de movimiento **Ciclo_Excavacion** (120 pasos):

| Paso | Acción |
|---|---|
| 0 → 20 | baja la pluma 10°, baja el brazo y abre el cazo (+40°) con los dientes en el suelo |
| 20 → 40 | el cazo se cierra (−55°) arrastrando la tierra hacia la máquina |
| 40 → 60 | sube la pluma a +20° y sube el brazo |
| 60 → 80 | gira la torreta 50° |
| 80 → 95 | descarga el cazo (+85°) |
| 95 → 120 | vuelve a la posición inicial (la pluma baja a 0°) |

Animaciones: `cad/render/ciclo_excavacion.gif` (vista 3D) y `cad/render/ciclo_lateral.gif` (vista lateral). Imágenes fijas en `cad/render/*.png` (detalle del cazo: `cazo_detalle.png`).
