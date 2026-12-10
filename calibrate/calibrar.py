"""Calibración del grosor probando en la propia madera.

  1. python3 calibrate/calibrar.py
     Genera calibracion_eng.svg y calibracion_cut.svg: un palo y 17 ranuras numeradas,
     en la esquina inferior izquierda del tablero. En xTool: marcar las 2 esquinas, grabar y cortar.
  2. Sin mover la madera, probar el palo (de canto, por su grosor) en las ranuras.
  3. python3 calibrate/calibrar.py 5          (el número de la ranura en la que mejor entra)
     Genera en calibrate/salida/ los tableros con todas las ranuras a esa medida, dejando libre
     el hueco de la calibración. Se importan en la misma posición, sin volver a marcar.

Necesita shapely:  python3 -m venv calibrate/.venv && calibrate/.venv/bin/pip install shapely
"""
import glob, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(AQUI, ".venv")
try:
    import shapely  # noqa
except ImportError:
    py = os.path.join(VENV, "bin", "python")
    if os.path.exists(py) and sys.prefix != VENV:
        os.execv(py, [py, "-B"] + sys.argv)
    sys.exit(__doc__)

RANURAS = [round(5.0 + i * 0.1, 1) for i in range(17)]   # ranura 1 = 5,0 mm ... ranura 17 = 6,6 mm
LARGO = 10.0                      # largo de cada ranura
PALO = (60.0, 9.0)                # el palo: algo más estrecho que el largo de la ranura
COLUMNAS, PASO_X, PASO_Y = 9, 11.0, 21.0
PLACA_Y = PALO[1] + 3             # la placa va encima del palo
ANCHO_CAL = COLUMNAS * PASO_X + 4
ALTO_CAL = PLACA_Y + 2 * PASO_Y + 2


def cargar(grosor=None):
    """Importa los scripts del despiece; el grosor se fija antes porque se lee al importar."""
    if grosor is not None:
        os.environ["GROSOR"] = str(grosor)
    else:
        os.environ.pop("GROSOR", None)
    sys.path.insert(0, os.path.join(AQUI, "..", "diseno"))
    import generar_tableros
    return generar_tableros


def calibracion():
    g = cargar()
    x0, y0 = g.MARGEN, g.MARGEN
    corte, grabado = [], []

    def rectangulo(x, y, w, h):
        corte.append(("p", [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]))

    rectangulo(x0, y0, *PALO)
    rectangulo(x0, y0 + PLACA_Y, ANCHO_CAL, ALTO_CAL - PLACA_Y)
    for i, ancho in enumerate(RANURAS):
        fila, col = divmod(i, COLUMNAS)
        cx = x0 + 2 + PASO_X * (col + 0.5)
        base = y0 + PLACA_Y + PASO_Y * (1 - fila) + 1      # la fila de arriba es la 1-9
        rectangulo(cx - ancho / 2, base + 8.5, ancho, LARGO)
        for tr in g.trazos_numero(str(i + 1), 4, (cx, base + 4), False):
            grabado.append(("l", tr))
    for tr in g.REGISTRO:          # mismas marcas que los tableros: así xTool los coloca igual
        corte.append(("l", tr))
        grabado.append(("l", tr))
    g.escribir_svg(os.path.join(AQUI, "calibracion_cut.svg"), corte, "#ff0000")
    g.escribir_svg(os.path.join(AQUI, "calibracion_eng.svg"), grabado, "#0000ff")
    print("Generados calibrate/calibracion_eng.svg (grabar primero) y calibracion_cut.svg (cortar).")
    print("Prueba el palo en las ranuras sin mover la madera y ejecuta:")
    print("  python3 calibrate/calibrar.py NÚMERO")


def tableros(numero):
    grosor = RANURAS[numero - 1]
    g = cargar(grosor)
    salida = os.path.join(AQUI, "salida")
    g.SALIDA = os.path.join(salida, "excavadora_tableros.dwg")
    g.DIR_SVG = os.path.join(salida, "svg")
    g.RESERVA = (ANCHO_CAL, ALTO_CAL)
    g.probetas = lambda: []        # la calibración sustituye a la probeta
    os.makedirs(g.DIR_SVG, exist_ok=True)
    for viejo in glob.glob(os.path.join(g.DIR_SVG, "tablero_*.svg")):
        os.remove(viejo)
    print(f"Ranura {numero} -> grosor {grosor} mm")
    g.main()
    print("El tablero 1 va en la madera de la calibración: impórtalo en la misma posición.")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    if len(sys.argv) == 1:
        calibracion()
    elif len(sys.argv) == 2 and sys.argv[1].isdigit() and 1 <= int(sys.argv[1]) <= len(RANURAS):
        n = int(sys.argv[1])
        if n in (1, len(RANURAS)):
            print("Aviso: es la ranura del extremo; puede que la medida buena esté fuera del rango.")
        tableros(n)
    else:
        sys.exit(f"Uso: python3 calibrate/calibrar.py [número de ranura, de 1 a {len(RANURAS)}]")
