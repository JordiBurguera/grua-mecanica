# Excavadora neumática en miniatura (Tecnogrúa)

![ciclo](cad/render/ciclo_lateral.gif)

Excavadora de ~45 cm de alcance accionada **con jeringuillas llenas de agua**, hecha a partir del boceto del equipo.

| Archivo | Contenido | Rol |
|---|---|---|
| `01_analisis_boceto.md` | Qué articulaciones hay en el dibujo y decisiones tomadas | todos |
| `02_fisica.md` | Masas, fuerzas, recorridos, vuelco, resistencia | Físico |
| `03_neumatica.md` | Circuitos hidráulicos, llenado y panel de mando | Accionamiento |
| `04_modelo_3d.md` | Modelo SolidCraft, juntas y animación | Diseño 3D |
| `05_montaje.md` | Lista de corte, montaje y pruebas | todos |
| `calculos_resultado.txt` | Salida completa de los cálculos | — |
| `diseno/*.py` | Medidas, física y generación del CAD | — |
| `cad/excavadora_neumatica.sc` | Modelo 3D articulado | — |
| `cad/render/` | GIF y PNG del movimiento | — |
| `cad/cadcraft/excavadora_despiece.dwg` | Despiece para láser (chapa 5,1 mm) en CadCraft | todos |
| `cad/cadcraft/DESPIECE.md` | Capas, cambios respecto al 3D y preguntas al profe | todos |

## Resumen
- **4 articulaciones hidráulicas**: giro de torreta (120°), **pluma que sube y baja (32°)**, codo (88°) y cazo (132°). Las ruedas son mecánicas con tracción trasera C-D.
- **Jeringas**: 4 de **10 ml** en la máquina y 4 de **20 ml** en el panel. Cada una de la máquina va sujeta entre 2 mejillas en la base y 2 en la punta.
- **Cazo de retroexcavadora** hecho solo con placas planas, 60 mm de ancho y 5 dientes. Abre hacia la máquina y se cierra empujando.
- **Contrapeso de 250 g**: coeficiente de seguridad al vuelco de 2,1 en el caso de más alcance.
- **Antes de cortar**: medir las jeringas SFM (`03_neumatica.md` §3.3) y elegir la ranura de calibración (`calibrate/`).

Recalcular: `python diseno/fisica.py` (en Windows, con `PYTHONIOENCODING=utf-8`).
