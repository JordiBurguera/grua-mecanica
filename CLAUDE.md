# CLAUDE.md

Excavadora neumática en miniatura (proyecto Tecnogrúa), accionada con jeringuillas. No es una aplicación: son scripts de Python que generan un modelo 3D (SolidCraft) y planos de corte láser (CadCraft), más la documentación del equipo.

Todo está en **español**: documentos, comentarios, nombres de variables, nombres de piezas y mensajes de commit. Mantenlo así.

## Flujo de datos

```
diseno/geometria.py  ── única fuente de medidas (mm, grados)
  ├─ fisica.py            → imprime los cálculos (copiados en calculos_resultado.txt)
  ├─ generar_cad.py       → cad/1_chasis.json … 5_jeringas.json
  ├─ generar_juntas.py    → cad/6_componentes.json, 7_juntas.json, 8_cierre_*.json
  │                          (importa fisica.py para los límites de las juntas)
  └─ generar_despiece.py  → cad/cadcraft/excavadora_despiece.dwg
       └─ generar_tableros.py → excavadora_tableros.dwg, svg/tablero_N_{cut,eng}.svg,
                                numeros_tableros.json
```

- Los JSON de `cad/` son lotes de comandos que se ejecutan en SolidCraft en orden numérico y producen `cad/excavadora_neumatica.sc`.
- Los JSON, DWG, SVG y `numeros_tableros.json` son **generados**: no los edites a mano, cambia el script y regenera.
- Ejes en todo el proyecto: X hacia delante (cazo), Y izquierda, Z arriba, suelo en z = 0. En el plano XZ de SolidCraft, y de boceto = −Z.

## Comandos

Desde la raíz del repo. En este Mac no existe `python`, solo `python3`.

```sh
python3 diseno/geometria.py          # puntos clave y longitudes de las jeringas
python3 diseno/fisica.py             # recorridos, fuerzas, Boyle, vuelco, pasadores
python3 diseno/generar_cad.py        # lotes de piezas
python3 diseno/generar_juntas.py     # lotes de componentes y juntas
python3 diseno/generar_despiece.py   # DWG del despiece
python3 diseno/generar_tableros.py   # DWG y SVG de los tableros
```

- Los dos últimos necesitan `shapely` (el `python3` del sistema no lo tiene) y `/Applications/artcraft/cadcraft-cli`. **Sobrescriben** sus DWG y SVG.
- No hay tests ni linter. La comprobación es `Pieza.comprobar()` (forma válida, de una sola pieza, agujeros a ≥ 1 mm del borde), que se ejecuta al generar el despiece.
- Si cambia la física, actualiza `calculos_resultado.txt` y las cifras repetidas en `02_fisica.md`, `03_neumatica.md` y `README.md`.

## CAD

- Apps y CLI en `/Applications/artcraft/` (`CADCraft.app`, `cadcraft-cli`, `SolidCraft.app`, `solidcraft-cli`).
- Trabaja en oculto (MCP sin conectar a la app, o el CLI). El usuario no quiere ver el proceso: al acabar, abre el resultado con `open -a /Applications/artcraft/CADCraft.app <archivo>`.
- SolidCraft solo importa `.sc`.

## Corte láser (xTool)

Detalle completo en `cad/cadcraft/DESPIECE.md`.

- Todo sale de una sola chapa; lo más grueso se hace con capas pegadas. Uniones con dientes encajados.
- **Si el 3D y la lista de corte de `05_montaje.md` no coinciden, manda el 3D.** Agujeros con los diámetros del modelo.
- El grosor es `T` en `generar_despiece.py` (5.1 por defecto, o la variable de entorno `GROSOR`). `generar_tableros.py` lo importa.
- **Calibración:** `python3 calibrate/calibrar.py` genera un palo y 52 ranuras numeradas (4,65–6,40 de 0,05 en 0,05, y de 0,01 en 0,01 entre 5,10 y 5,30) arriba a la derecha de la madera del tablero 2. Con la ranura que mejor encaja, `python3 calibrate/calibrar.py N` genera los tableros en `calibrate/salida/`; el tablero 2 deja libre esa esquina para cortarlo sin volver a marcar. Usa `calibrate/.venv` (con shapely).
- Tableros de 580 × 350 mm, solo con la variante A del brazo. SVG a 1:1 en mm: `_cut` (rojo, corte) y `_eng` (azul, grabado de línea). Los escribe `escribir_svg()`, no CadCraft, porque su exportación sale en píxeles y con fondo blanco.
- Capas del despiece: CORTE (lo único que va al láser), MARCAS, TEXTOS, COTAS. De los tableros: CORTE, GRABADO, TABLERO, TEXTOS.

## Estado y pendientes

- **Grosor real de la chapa:** las ranuras de 5,1 quedaron estrechas. Falta cortar la calibración de `calibrate/` y elegir la ranura. Contexto en `pruebas-laser/HINCHAMIENTO_MADERA.md`.
- **Física sin actualizar al despiece:** `geometria.py` y `fisica.py` siguen con los grosores del 3D (3, 4 y 9 mm). Con chapa de 5,1 la pluma pasa de ≈ 49 a ≈ 75 g y el brazo de ≈ 39 a ≈ 44 g.
- **El 3D no recoge los cambios del despiece** (poleas Ø18, orejetas por fuera de la pluma, alturas +2,4 mm, etc.): esos valores viven en `generar_despiece.py`.
- **Jeringa maestra del giro:** la documentación pide 20 ml, pero `fisica.py` (y `calculos_resultado.txt`) calcula con 10 ml.
- Preguntas abiertas para el profe (kerf, material, variante del brazo): final de `DESPIECE.md`.

## Documentación

`README.md` es el índice. `01_analisis_boceto.md` a `05_montaje.md` cubren boceto, física, neumática, modelo 3D y montaje. `cad/cadcraft/PRESENTACION.md` es la propuesta del despiece para la reunión.
