# Calibración del grosor

Se calibra en la madera del **tablero 2**, marcándola una sola vez.

![Tablero 2 con la calibración arriba a la derecha](vista_tablero_2.png)

---

| Paso | Qué haces | Archivo o comando |
|:---:|---|---|
| **1** | Pones la madera y marcas las 2 esquinas | — |
| **2** | Grabas y cortas la calibración:<br>un palo y 52 ranuras numeradas | `calibracion_eng.svg`<br>`calibracion_cut.svg` |
| **3** | Sin mover la madera, pruebas el palo en las ranuras | — |
| **4** | Ejecutas el script con el número de la que mejor entra | `python3 calibrate/calibrar.py 20` |
| **5** | Importas el tablero 2 en la misma posición,<br>grabas y cortas | `salida/svg/tablero_2_eng.svg`<br>`salida/svg/tablero_2_cut.svg` |

<br>

---

| Ranuras | Medidas | Salto |
|:---:|:---:|:---:|
| 1 a 9 | 4,65 a 5,05 mm | 0,05 |
| **10 a 30** | **5,10 a 5,30 mm** | **0,01** |
| 31 a 52 | 5,35 a 6,40 mm | 0,05 |

En el comando va el **número de ranura**, no los mm: para la de 5,20 mm es `calibrar.py 20`.

---

> **Ojo:** usa la misma potencia y velocidad al calibrar y al cortar.<br>
> El tablero 1 es otra madera: ahí sí tienes que volver a marcar.
