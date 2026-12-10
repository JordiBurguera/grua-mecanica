# Calibración del grosor

Marcas la madera **una sola vez**: calibras y cortas sin moverla.

---

| Paso | Qué haces | Archivo o comando |
|:---:|---|---|
| **1** | Pones la madera y marcas las 2 esquinas | — |
| **2** | Grabas y cortas la calibración:<br>un palo y 17 ranuras numeradas | `calibracion_eng.svg`<br>`calibracion_cut.svg` |
| **3** | Sin mover la madera, pruebas el palo en las ranuras | — |
| **4** | Ejecutas el script con el número de la que mejor entra | `python3 calibrate/calibrar.py 5` |
| **5** | Importas los SVG en la misma posición y cortas | `salida/svg/` |

<br>

---

| Ranura | 1 | 3 | 5 | 7 | 9 | 11 | 13 | 15 | 17 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **mm** | 5,0 | 5,2 | 5,4 | 5,6 | 5,8 | 6,0 | 6,2 | 6,4 | 6,6 |

---

> **Ojo:** usa la misma potencia y velocidad al calibrar y al cortar.<br>
> El tablero 2 es otra madera: ahí sí tienes que volver a marcar.
