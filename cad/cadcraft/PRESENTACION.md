# Despiece de la excavadora para el láser

Propuesta para la reunión: cortar en el xTool las 70 placas de madera de la excavadora.

## Stack

| 🧊 SolidCraft | 📐 CadCraft | 🐍 Python | 🔥 xTool | 🪵 Madera 5,1 mm |
|:---:|:---:|:---:|:---:|:---:|
| modelo 3D articulado | plano de corte (DWG) | genera las placas | corte láser | una sola chapa |

## El plano completo

![Vista general del plano](presentacion/0_general.png)

Son 70 placas, todas de la misma chapa de 5,1 mm, así que hay un solo material y un solo ajuste en el láser. En el plano, solo los trazos rojos se cortan. Los nombres, las cotas y las cruces de centrado se quedan en el plano para el montaje. Entre todas suman unos 2.600 cm² de madera (unos 790 g).

Las placas salen del mismo modelo 3D que ya conocéis. Si cambia una medida, el script vuelve a dibujar el plano entero en segundos.

## Chasis

![Chasis, soportes de eje y horquillas](presentacion/1_chasis.png)

El chasis son dos capas pegadas. Los soportes de las ruedas y la horquilla de la jeringa de giro tienen un diente que atraviesa las dos capas, de modo que encajan en su sitio sin medir ni marcar.

## Ruedas y poleas

![Ruedas y poleas](presentacion/2_ruedas.png)

Cada rueda tiene tres capas. La del medio lleva los tacos desplazados medio paso, así que al pegarlas sale un dibujo en bloques alternos, como el de un neumático 4×4. La capa de fuera tiene cinco huecos que hacen de llanta.

![Las tres capas de una rueda](presentacion/2b_rueda_capas.png)

Las poleas de tracción también tienen tres capas: dos pestañas y una garganta en medio para la goma.

## Torreta y contrapeso

![Torreta, base de la pluma, horquillas y contrapeso](presentacion/3_torreta.png)

La capa de arriba de la torreta lleva todas las ranuras. Ahí encajan la base de la pluma, la horquilla de su jeringa y la caja del contrapeso. Los dientes de la caja cruzan el fondo y se clavan en la torreta, así que los 250 g de lastre no se mueven al girar.

## Pluma

![Laterales, tapa, fondo y orejetas de la pluma](presentacion/4_pluma.png)

Los laterales son el perfil exacto del 3D, con el pie redondeado. La tapa y el fondo cierran el cajón con cuatro dientes por lado. Las orejetas de las jeringas van por fuera, donde cabe la jeringa de 10 ml.

## Brazo: dos variantes

![Brazo, variantes A y B](presentacion/5_brazo.png)

Cada placa del brazo lleva la orejeta del cazo dentro de la misma pieza, así que hay una unión menos. La variante A cierra el brazo con dos travesaños de madera y la B usa tubos o arandelas. Se elige una y se corta solo esa.

## Cazo

![Piezas del cazo](presentacion/6_cazo.png)

El cazo mide 60 mm de ancho y tiene cinco dientes, como en el 3D. Todas sus placas encajan entre sí con dedos, y las orejas del pasador entran en ranuras de la trasera.

## Panel de mando

![Soporte de las jeringas maestras](presentacion/7_panel.png)

Sostiene las cuatro jeringas maestras en cunas a su medida. Al empujar el émbolo, la aleta apoya contra la placa y la jeringa no se va hacia delante, así que se pueden mover dos articulaciones a la vez.

## Lo que el despiece ya corrige del 3D

- Las poleas de Ø22 rozaban el chasis. Ahora miden Ø18 y quedan con 1 mm de holgura.
- Un agujero del brazo quedaba a 1,4 mm del borde. Ahora lo refuerza un lóbulo.
- La horquilla de la jeringa de la pluma estaba en voladizo. Ahora apoya sobre la torreta y encaja con dos dientes.

## Qué pedimos

1. Aprobar el corte de las 70 placas en el xTool.
2. Elegir la variante del brazo (A o B).
3. Cortar primero una probeta de dientes y ranuras para ajustar el ancho de corte del láser antes de gastar tablero.

Detalles técnicos, cambios de tornillería y preguntas al profe: [DESPIECE.md](DESPIECE.md).
