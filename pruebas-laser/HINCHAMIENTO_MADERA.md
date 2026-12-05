# Cuánto se hincha la chapa de 5,1 mm con la temperatura y la humedad

Sirve para saber si el problema de las ranuras (la chapa no entra en las de 5,1 mm) se debe a la humedad o a otra cosa. Todavía no sabemos si la chapa es **contrachapado o DM** (pregunta 5 al profe), así que se calculan los dos.

## 1. La madera se hincha por el agua, no por el calor

La madera coge o suelta agua del aire hasta quedar en equilibrio con él. A ese contenido de agua se le llama **humedad de equilibrio (EMC)**, en % del peso de la madera seca. Al cambiar la EMC cambian las medidas. La temperatura afecta muy poco de forma directa, pero cambia un poco la EMC.

### Humedad de equilibrio (fórmula de Hailwood-Horrobin, *Wood Handbook* del USDA)

Con T en °C y h = humedad relativa en tanto por uno (50 % → 0,50):

```
W  = 349 + 1,29·T + 0,0135·T²
K  = 0,805 + 0,000736·T − 0,00000273·T²
K1 = 6,27 − 0,00938·T − 0,000303·T²
K2 = 1,91 + 0,0407·T − 0,000293·T²

EMC (%) = 1800/W · [ K·h/(1 − K·h) + (K1·K·h + 2·K1·K2·K²·h²) / (1 + K1·K·h + K1·K2·K²·h²) ]
```

Es para madera maciza. El contrachapado y el DM llevan cola o resina y suelen quedar 1–2 puntos por debajo, pero siguen la misma tendencia.

**EMC (%) según temperatura y humedad del aire:**

| T \ HR | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|---|---|
| 10 °C | 6,3 | 7,9 | 9,5 | 11,2 | 13,4 | 16,4 | 20,9 |
| 15 °C | 6,3 | 7,8 | 9,4 | 11,1 | 13,3 | 16,2 | 20,7 |
| 20 °C | 6,2 | 7,7 | 9,3 | 11,0 | 13,1 | 16,0 | 20,5 |
| 25 °C | 6,1 | 7,6 | 9,1 | 10,8 | 12,9 | 15,8 | 20,3 |
| 30 °C | 6,0 | 7,5 | 9,0 | 10,6 | 12,7 | 15,5 | 20,0 |
| 35 °C | 5,9 | 7,3 | 8,8 | 10,4 | 12,5 | 15,3 | 19,7 |

Se ve que **manda la humedad**: de 30 % a 90 % la EMC se triplica, y de 10 °C a 35 °C solo baja un punto.

## 2. Del agua al grosor

Entre el 0 % y el 30 % de humedad (punto de saturación de la fibra), el cambio de medida es casi lineal:

```
Δe = e₀ · c · (EMC_final − EMC_inicial)
```

- e₀ = grosor medido (5,1 mm)
- c = coeficiente de hinchamiento **en el grosor**, en tanto por uno por cada punto de EMC:

| Material | c (grosor) | c (largo y ancho) | Nota |
|---|---|---|---|
| Contrachapado (abedul, chopo) | 0,0025–0,0030 | 0,0001–0,0002 | como la chapa de madera en radial o tangencial; en el plano casi no se mueve porque las capas van cruzadas |
| DM / MDF | ≈ 0,005 | 0,0002–0,0004 | se hincha el doble de grueso, y si se moja una parte no vuelve atrás |

Valores típicos de tablas (*Wood Handbook*, fichas de fabricantes). La chapa concreta puede variar.

## 3. Grosor de la chapa según el ambiente

Referencia: **5,10 mm medidos a 20 °C y 50 % de humedad** (EMC 9,3 %).

**Contrachapado (c = 0,0025):**

| T \ HR | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|---|---|
| 15 °C | 5,06 | 5,08 | 5,10 | 5,12 | 5,15 | 5,19 | 5,25 |
| 20 °C | 5,06 | 5,08 | **5,10** | 5,12 | 5,15 | 5,19 | 5,24 |
| 25 °C | 5,06 | 5,08 | 5,10 | 5,12 | 5,15 | 5,18 | 5,24 |
| 30 °C | 5,06 | 5,08 | 5,10 | 5,12 | 5,14 | 5,18 | 5,24 |

**DM (c = 0,005):**

| T \ HR | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|---|---|
| 15 °C | 5,02 | 5,06 | 5,10 | 5,15 | 5,20 | 5,28 | 5,39 |
| 20 °C | 5,02 | 5,06 | **5,10** | 5,14 | 5,20 | 5,27 | 5,39 |
| 25 °C | 5,02 | 5,06 | 5,10 | 5,14 | 5,19 | 5,27 | 5,38 |
| 30 °C | 5,02 | 5,05 | 5,09 | 5,14 | 5,19 | 5,26 | 5,37 |

**Ejemplo:** el taller pasa de 40 % a 70 % de humedad (un día de lluvia) a 20 °C. La EMC sube de 7,7 % a 13,1 % (+5,4 puntos):
- contrachapado: 5,1 · 0,0025 · 5,4 = **+0,07 mm**
- DM: 5,1 · 0,005 · 5,4 = **+0,14 mm**

## 4. Dilatación por temperatura (sin cambiar la humedad)

Coeficiente a través de la fibra (*Wood Handbook*): α ≈ (32,4·G + 18,4)·10⁻⁶ /°C, con G ≈ 0,65 → α ≈ 40·10⁻⁶ /°C.

Si la temperatura sube 20 °C: 5,1 · 40·10⁻⁶ · 20 = **0,004 mm**. Es despreciable. Además, al calentarse la madera se seca un poco, y eso la encoge más de lo que la dilata el calor.

## 5. Conclusión para las ranuras

- Con la humedad normal de una casa o un taller (40–70 %), la chapa cambia **menos de 0,1 mm** si es contrachapado, y unos 0,15 mm si es DM. Solo con 80–90 % de humedad, o si se moja, llegaría a 0,2–0,3 mm.
- El láser **ensancha** las ranuras (kerf), así que no explica que queden estrechas. Lo que sí las estrecha es la **conicidad del haz**: en 5 mm de madera la ranura sale más ancha arriba que abajo, y por la cara de abajo puede medir 0,1–0,2 mm menos.
- La causa más probable es la **tolerancia de la chapa**: los tableros de "5 mm" suelen medir entre 5,0 y 5,6 mm, y pueden variar dentro del mismo tablero.
- Por eso la probeta (`probeta_grosor_chapa.dwg`, ranuras de 5,2 a 6,6) es la forma buena de decidirlo. Con la ranura que encaje justa, se añaden **+0,1 mm de holgura si es contrachapado y +0,15 mm si es DM**, para que siga entrando los días húmedos, y se cambia `T` en `diseno/generar_despiece.py`.
- Para que la chapa no se mueva: guardarla en el sitio donde se va a montar unos días antes de cortar, medirla ese mismo día con calibre en varios puntos y, al acabar, darle barniz o cera para que coja menos humedad.
