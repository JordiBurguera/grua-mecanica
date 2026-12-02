# Excavadora neumática en miniatura (Tecnogrúa)

![ciclo](cad/render/ciclo_lateral.gif)

Excavadora de ~45 cm de alcance accionada **por aire con jeringuillas**, hecha a partir del boceto del equipo.

| Archivo | Contenido | Rol |
|---|---|---|
| `01_analisis_boceto.md` | Qué articulaciones hay en el dibujo y decisiones tomadas | todos |
| `02_fisica.md` | Masas, fuerzas, recorridos, vuelco, resistencia | Físico |
| `03_neumatica.md` | Circuitos de jeringas, ley de Boyle, panel de mando | Neumática |
| `04_modelo_3d.md` | Modelo SolidCraft, juntas y animación | Diseño 3D |
| `05_montaje.md` | Lista de corte, montaje y pruebas | todos |
| `calculos_resultado.txt` | Salida completa de los cálculos | — |
| `diseno/*.py` | Medidas, física y generación del CAD | — |
| `cad/excavadora_neumatica.sc` | Modelo 3D articulado | — |
| `cad/render/` | GIF y PNG del movimiento | — |
| `cad/cadcraft/excavadora_despiece.dwg` | Despiece para láser (chapa 5,1 mm) en CadCraft | todos |
| `cad/cadcraft/DESPIECE.md` | Capas, cambios respecto al 3D y preguntas al profe | todos |

## Resumen
- **4 articulaciones neumáticas**: giro de torreta (108°), **pluma que sube y baja (31°)**, codo (86°) y cazo (150°). Las ruedas son mecánicas con tracción trasera C-D.
- **Jeringas**: esclavas 10 ml (codo), 10 ml (cazo), 5 ml (giro) y 5 ml (pluma). Maestras **60 ml** (codo), 20 ml, 20 ml y 20 ml.
- **Cazo de retroexcavadora** hecho solo con placas planas: 60 mm de ancho (casi el doble que el brazo), 5 dientes y 44 ml de capacidad (≈ 66 g de arena). Abre hacia la máquina y se cierra empujando, como en las excavadoras reales.
- **Contrapeso de 250 g**: coeficiente de seguridad al vuelco de 2,1 (con la pluma bajada y el cazo lleno, el caso de más alcance).
- La estructura resiste con mucho margen. El punto crítico es la **compresibilidad del aire**, y está resuelto con maestras más grandes y tubo corto.

Recalcular: `python diseno/fisica.py` (en Windows, con `PYTHONIOENCODING=utf-8`).
