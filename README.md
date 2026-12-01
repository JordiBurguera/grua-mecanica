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

## Resumen
- **4 articulaciones neumáticas**: giro de torreta (108°), **pluma que sube y baja (31°)**, codo (86°) y cazo (150°). Las ruedas son mecánicas con tracción trasera C-D.
- **Jeringas**: esclavas 10 ml (codo), 10 ml (cazo), 5 ml (giro) y 5 ml (pluma). Maestras **60 ml** (codo), 20 ml, 20 ml y 20 ml.
- **Contrapeso de 150 g**: coeficiente de seguridad al vuelco de 2,1 (con la pluma bajada, que es el caso de más alcance).
- La estructura resiste con mucho margen. El punto crítico es la **compresibilidad del aire**, y está resuelto con maestras más grandes y tubo corto.

Recalcular: `python diseno/fisica.py` (en Windows, con `PYTHONIOENCODING=utf-8`).
