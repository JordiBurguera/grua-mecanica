# 3. Sistema neumático con jeringuillas

*Rol: experto en accionamiento por aire comprimido.*

## 3.1 Principio
Cada articulación tiene **una pareja de jeringas unida por un tubo**:
- **Maestra** (en el panel de mando, en vuestra mano): al empujarla, el aire se comprime.
- **Esclava** (en la máquina): la presión empuja su émbolo y mueve la articulación.

Por el principio de Pascal la presión es la misma en todo el circuito, así que **F_esclava = F_mano × (A_esclava / A_maestra)**. Una maestra **más grande** que la esclava da **más recorrido** a cambio de más esfuerzo de la mano.

## 3.2 El problema del aire: se comprime
Por la ley de Boyle (P·V = constante), a 0,77 bar el aire ocupa el 57 % de su volumen. Parte de lo que empujáis en la maestra se pierde en comprimir el aire en vez de mover la esclava. Resultado del cálculo para el codo:

| Maestra | Fuerza de la mano | Aire que hay que empujar | Disponible | |
|---|---|---|---|---|
| 10 ml | 16 N | 15,3 ml | 9,1 ml | ✘ no llega |
| 20 ml | 26 N | 19,1 ml | 17,9 ml | ✘ no llega |
| **60 ml** | **46 N** | 34,4 ml | 53,2 ml | **✔** |

## 3.3 Tabla de circuitos (definitiva)
| Circuito | Esclava (en la máquina) | Maestra (en el panel) | Presión máx. | Estado |
|---|---|---|---|---|
| **Codo** | 10 ml | **60 ml** | 0,77 bar | ✔ |
| **Cazo** | 10 ml | 20 ml | 0,28 bar | ✔ (usa 12 de 18 ml) |
| **Giro torreta** | 5 ml | **20 ml** | 0,39 bar | ✔ (con 10 ml iría al límite) |
| **Pluma** | 5 ml | **20 ml** | 0,80 bar | ✔ (usa 15,0 de 17,9 ml; con 60 ml sobra aire pero la mano hace 48 N) |

**Compra total: 2 × 10 ml, 2 × 5 ml, 3 × 20 ml, 1 × 60 ml** (y alguna de repuesto).

## 3.4 Reglas para que funcione bien con aire
1. **Tubo fino y corto**: 3 mm interior (tubo de gotero) y **≤ 60 cm**. El tubo de acuario de 4 mm tiene casi el doble de volumen "muerto".
2. **Carga inicial**: con la esclava **cerrada** (émbolo dentro) y la maestra **llena** (émbolo fuera), conectad el tubo. Así cabe toda la carrera.
3. **Estanqueidad**: abrazad cada unión con una brida pequeña. Si una articulación "se vuelve sola", hay fuga.
4. **Retención**: el aire hace de muelle, y la articulación cede si soltáis la maestra. Para dejarla quieta, poned una **pinza en el tubo** (o una llave de 3 vías de gotero).
5. **Empujar mejor que tirar**: el codo levanta empujando (hasta ~1 bar). El cazo también excava empujando (abre hacia la máquina) y solo necesita 0,28 bar.
6. **Plan B (agua)**: si la respuesta es "esponjosa", llenad los circuitos de agua con colorante. El hardware es el mismo y el movimiento se vuelve exacto, aunque deja de ser "neumático". Se puede probar solo en el codo.

## 3.5 Panel de mando
Una tabla de 35×10 cm con las 4 maestras sujetas con bridas, en el mismo orden que en la máquina (izquierda → derecha: **Giro · Pluma · Codo · Cazo**), cada una etiquetada y con una flecha que indique "empujar = ...":
- Giro: empujar = gira a la derecha
- Pluma: empujar = **sube** la pluma
- Codo: empujar = **sube** el brazo
- Cazo: empujar = **cierra / recoge** (tirar = abre / descarga)

## 3.6 Mejoras opcionales
- **Tracción neumática C/D**: una rueda de trinquete de 12 dientes en cada semieje trasero, más una jeringa de 5 ml que empuja un trinquete con muelle. Cada empujón avanza 1–2 dientes (≈ 15 mm). Con dos circuitos independientes se puede girar el vehículo.
