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
| **Chasis** (fijo al suelo) | placa, 4 soportes de eje, eje delantero, pasador de la raíz de la jeringa de giro |
| Rueda_A, Rueda_B | ruedas delanteras |
| Rueda_C, Rueda_D | ruedas traseras + semieje + polea (tracción) |
| **Torreta** | rodamiento, disco, eje de giro, manivela acodada, contrapeso, base de pluma en horquilla, pasador de la pluma, 2 horquillas traseras de la jeringa de la pluma, varilla de la goma |
| **Pluma** | pluma (pie recortado a lengüeta R7), orejetas del codo, orejeta central de la jeringa de la pluma, varilla de la goma |
| **Brazo** | 2 placas, orejetas del cazo, pasadores y separadores |
| **Cazo** | solo placas planas: trasera, suelo con 5 dientes triangulares, 2 laterales, 2 orejas del pasador y la orejeta de la jeringa |
| J_Pluma / J_Codo / J_Cazo / J_Giro (_Cuerpo y _Embolo) | cada jeringa de 10 ml en 2 piezas: cuerpo con sus mejillas y émbolo con las suyas |

## 4.3 Articulaciones (20 juntas)
| Junta | Tipo | Límites |
|---|---|---|
| Giro_Torreta | revoluta Z | −60° … +60° |
| Pie_Pluma | revoluta Y (+ = sube) | −11,5° … +21° |
| Codo | revoluta Y (+ = sube) | −45,5° … +43° |
| Muneca | revoluta Y (+ = abre / descarga, − = cierra / recoge) | −64° … +68° |
| Eje_Rueda_A…D | revoluta Y | libre |
| J_*_Raiz / J_*_Carrera / J_*_Punta | pasador + deslizadera + pasador | carrera real de cada jeringa |

Cada jeringa forma un **lazo cerrado** (pasador, deslizadera y pasador). Al mover una articulación, la jeringa se alarga o se acorta sola, exactamente como en la realidad.

**Verificación**: las 4 articulaciones recorren todo su rango y los lazos se cierran. El análisis de interferencias solo marca simplificaciones del modelo (pasadores y ejes dibujados sin su agujero, y el vástago dentro del cilindro).

## 4.4 Movimiento renderizado
Estudio de movimiento **Ciclo_Excavacion** (120 pasos):

| Paso | Acción |
|---|---|
| 0 → 20 | baja la pluma 10°, baja el brazo y abre el cazo (+40°) con los dientes en el suelo |
| 20 → 40 | el cazo se cierra (−55°) arrastrando la tierra hacia la máquina |
| 40 → 60 | sube la pluma a +20° y sube el brazo |
| 60 → 80 | gira la torreta 50° |
| 80 → 95 | descarga el cazo (+65°) |
| 95 → 120 | vuelve a la posición inicial (la pluma baja a 0°) |

Las animaciones e imágenes de `cad/render/` son **anteriores al rediseño de las jeringas**. Animaciones: `cad/render/ciclo_excavacion.gif` (vista 3D) y `cad/render/ciclo_lateral.gif` (vista lateral). Imágenes fijas en `cad/render/*.png` (detalle del cazo: `cazo_detalle.png`).
