# 3. Sistema hidráulico con jeringuillas

*Rol: experto en accionamiento.* (El profe permite usar agua directamente.)

## 3.1 Principio
Cada articulación tiene **una pareja de jeringas unida por un tubo lleno de agua**:
- **Maestra** (20 ml, en el panel de mando): la movéis con la mano.
- **Esclava** (10 ml, en la máquina): mueve la articulación.

El agua no se comprime, así que el movimiento es proporcional: por cada milímetro de la maestra, la esclava avanza 1,8 mm. La fuerza de la mano es 1,8 veces la de la esclava (más el rozamiento).

## 3.2 Circuitos
| Circuito | Esclava | Maestra | Presión máx. | Agua que se mueve | Recorrido de la maestra | Mano |
|---|---|---|---|---|---|---|
| **Codo** | 10 ml | 20 ml | 1,02 bar | 8,2 ml | 28 mm | 34 N |
| **Cazo** | 10 ml | 20 ml | 0,41 bar | 8,1 ml | 27 mm | 15 N |
| **Giro** | 10 ml | 20 ml | 0,33 bar | 7,1 ml | 24 mm | 13 N |
| **Pluma** | 10 ml | 20 ml | −0,68 bar | 8,1 ml | 27 mm | 23 N |

**Compra: 4 × 10 ml y 4 × 20 ml (SFM)**, más alguna de repuesto. Unos 2,5 m de tubo de gotero de 3 mm interior.

## 3.3 Medid las jeringas antes de cortar las mejillas
SFM no publica las medidas. Las mejillas están dibujadas para: cuerpo Ø17, aleta Ø27 × 2, disco del émbolo Ø19 × 2, vástago Ø10 y **74 mm** desde el pasador de la base hasta la aleta (5 mm de hueco para la boquilla y 69 de cuerpo). Medid una de 10 ml con calibre y comprobad además que:
- con el émbolo dentro, la distancia entre pasadores queda en **105 mm** (de aleta a disco, 19 mm);
- tiene al menos **50 mm** de carrera.

Si algo no coincide, se cambia `ANC` en `diseno/geometria.py`, se regenera y **solo se vuelven a cortar las mejillas**.

## 3.4 Llenado (importante)
1. Esclava **cerrada** (émbolo dentro del todo).
2. Llenad la maestra con **unos 9 ml**, no los 20: si la empujáis entera revienta una unión.
3. Llenad el tubo (unos 4 ml) y purgad las burbujas antes de conectar la segunda jeringa.
4. Brida pequeña en cada unión de tubo. Si una articulación "se vuelve sola", hay fuga o ha entrado aire.
5. Probad cada circuito entero a mano antes de montarlo en la madera.

Agua con colorante, para ver las burbujas. El tubo de **60 cm** como máximo.

## 3.5 La pluma trabaja al revés
Su jeringa va detrás de la pluma: **tirar** de la maestra la sube. Tirando se hace vacío (hasta unos −0,7 bar), y por una unión floja puede entrar aire. Poned **una goma a cada lado**, entre la varilla de las horquillas traseras y la varilla que cruza la pluma (a 200 mm del pie). Con unos 2 N cada una quitan cerca del 40 % del peso y reducen el vacío. Elegidlas probando: la pluma no debe subir sola. Sujetad bien las uniones de este circuito.

## 3.6 Panel de mando
Las 4 maestras de 20 ml en sus cunas, en el mismo orden que la máquina (**Giro · Pluma · Codo · Cazo**), etiquetadas:
- Giro: comprobad el sentido y rotuladlo
- Pluma: **tirar = sube**
- Codo: empujar = **sube** el brazo
- Cazo: empujar = **cierra / recoge**

## 3.7 Mejoras opcionales
- **Tracción C/D**: una rueda de trinquete en cada semieje trasero, empujada por una jeringa con muelle. Cada empujón avanza 1–2 dientes.
