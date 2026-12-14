"""Tableros para exportar al láser: las piezas del despiece colocadas en tableros de 580 x 350 mm.

Coge las mismas piezas que generar_despiece.py (solo la variante A del brazo), sin nombres,
cotas ni marcas: solo los trazos de corte. Las coloca sin orden, para que quepan las máximas
en cada tablero (siluetas reales sobre una rejilla, con giros de 90°), y dibuja un rectángulo por
tablero en la capa TABLERO para ver el borde (no se corta).

Con las piezas va la PROBETA para medir el kerf y el ajuste de los agujeros. El tablero 2 (el último)
se rellena después con REPUESTOS (una copia de cada pieza pequeña) sin tocar lo ya colocado; lo que
no cabe va a los huecos del otro.

Cada pieza lleva un NÚMERO para grabar (capa GRABADO), dibujado con trazos de línea (sin fuente)
y subrayado para saber hacia dónde se lee (el 6 y el 9). Debajo de cada tablero, en la capa TEXTOS,
va la leyenda número -> pieza.

Uso:  python diseno/generar_tableros.py      (necesita shapely)
Salida: cad/cadcraft/excavadora_tableros.dwg y, por tablero, dos SVG 1:1 en mm del tamaño del tablero:
        cad/cadcraft/svg/tablero_N_cut.svg (trazos de corte) y tablero_N_eng.svg (números a grabar).
        Los dos llevan las mismas marcas de registro en dos esquinas, para alinearlos en xTool.
"""
import json, os, subprocess, sys
from math import ceil
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import box, Point, Polygon
from shapely.ops import polylabel

sys.path.insert(0, os.path.dirname(__file__))
from generar_despiece import grupos, anillo_pts, r, CLI, Pieza, rect, union, T  # noqa

ANCHO, ALTO = 580.0, 350.0   # tablero 58 x 35 cm
MARGEN = 5.0                 # distancia al borde del tablero
HUECO = 3.0                  # separación entre piezas
SEP_TABLEROS = 60.0          # distancia entre tableros en el dibujo
SALIDA = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "excavadora_tableros.dwg")
DIR_SVG = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "svg")
REPUESTO_MAX = 40.0          # piezas con el lado largo hasta 40 mm llevan una copia de repuesto
RESERVA = None               # (ancho, alto) a dejar libre en la esquina superior derecha del tablero 2

# probeta: ranuras de 10 de largo con estos anchos (de izquierda a derecha, la esquina cortada a la izquierda)
PROBETA_RANURAS = (4.9, 5.0, 5.1, 5.2, 5.3)
PROBETA_AGUJEROS = (3.8, 4.0, 4.2, 4.4)   # para el eje de Ø4 en ruedas y poleas
PROBETA_ROSCAS = (2.4, 2.6, 2.8)           # para que un M3 rosque en la madera (D_ROSCA)


def piezas():
    out = []
    for titulo, ps in grupos():
        if "VARIANTE B" in titulo:
            continue
        out += ps
    return out


def repuestos(lista):
    """Una copia de cada pieza pequeña distinta (las capas iguales cuentan una vez)."""
    vistas, out = set(), []
    for p in lista:
        x0, y0, x1, y1 = p.forma.bounds
        clave = (round(p.forma.area, 1), round(x1 - x0, 1), round(y1 - y0, 1), len(p.agujeros))
        if max(x1 - x0, y1 - y0) <= REPUESTO_MAX and clave not in vistas:
            vistas.add(clave)
            out.append(p)
    return out


def probetas():
    """Placa con ranuras de 4,9 a 5,3 y agujeros de 3,8 a 4,4, y el diente para probarlas."""
    paso = 12.0
    w = paso * len(PROBETA_RANURAS) + 4
    f = rect(0, 0, w, 40)
    f = f.difference(rect(-1, 33, 6, 41).buffer(0).intersection(rect(0, 33, 7, 40)))   # esquina: lado 4,9
    for i, a in enumerate(PROBETA_RANURAS):
        cx = 8 + i * paso
        f = f.difference(rect(cx - a / 2, 20, cx + a / 2, 30))
    ag = [(9 + i * 14, 9, d) for i, d in enumerate(PROBETA_AGUJEROS)]
    ag += [(20 + i * 12, 36, d) for i, d in enumerate(PROBETA_ROSCAS)]
    placa = Pieza("PROBETA ranuras", f, ag)
    diente = Pieza("PROBETA diente", union(rect(0, 0, 30, 15), rect(10, 15, 20, 15 + T)))
    return [placa, diente]


# ---------------------------------------------------------------- números para grabar
# Dígitos de trazo simple en una celda de 0,6 x 1 (alto = 1). Se graban como líneas.
DIGITOS = {
    "0": [[(0, 0), (0.6, 0), (0.6, 1), (0, 1), (0, 0)]],
    "1": [[(0.15, 0.8), (0.35, 1), (0.35, 0)], [(0.1, 0), (0.6, 0)]],
    "2": [[(0, 1), (0.6, 1), (0.6, 0.5), (0, 0.5), (0, 0), (0.6, 0)]],
    "3": [[(0, 1), (0.6, 1), (0.6, 0), (0, 0)], [(0.1, 0.5), (0.6, 0.5)]],
    "4": [[(0, 1), (0, 0.5), (0.6, 0.5)], [(0.6, 1), (0.6, 0)]],
    "5": [[(0.6, 1), (0, 1), (0, 0.5), (0.6, 0.5), (0.6, 0), (0, 0)]],
    "6": [[(0.6, 1), (0, 1), (0, 0), (0.6, 0), (0.6, 0.5), (0, 0.5)]],
    "7": [[(0, 1), (0.6, 1), (0.2, 0)]],
    "8": [[(0, 0), (0.6, 0), (0.6, 1), (0, 1), (0, 0)], [(0, 0.5), (0.6, 0.5)]],
    "9": [[(0, 0), (0.6, 0), (0.6, 1), (0, 1), (0, 0.5), (0.6, 0.5)]],
}
NUM_ALTOS = (5, 4.5, 4, 3.5, 3, 2.5, 2)   # alto de los números: el mayor que quepa
NUM_HOLGURA = 0.8                        # distancia mínima del número a cualquier corte
REGISTRO = [[(0.5, 3.5), (0.5, 0.5), (3.5, 0.5)],
            [(ANCHO - 3.5, ALTO - 0.5), (ANCHO - 0.5, ALTO - 0.5), (ANCHO - 0.5, ALTO - 3.5)]]


def caja_numero(texto, h):
    """Ancho y alto del número con su subrayado."""
    n = len(texto)
    return n * 0.6 * h + (n - 1) * 0.25 * h, 1.3 * h


def trazos_numero(texto, h, c, girado):
    """Trazos (listas de puntos) del número centrado en c; girado = se lee de abajo arriba."""
    w, hb = caja_numero(texto, h)
    x0, y0 = -w / 2, -hb / 2 + 0.3 * h
    out = []
    for i, ch in enumerate(texto):
        ox = x0 + i * 0.85 * h
        for tr in DIGITOS[ch]:
            out.append([(ox + px * h, y0 + py * h) for px, py in tr])
    out.append([(x0, y0 - 0.3 * h), (x0 + w, y0 - 0.3 * h)])     # subrayado
    if girado:
        out = [[(-y, x) for x, y in tr] for tr in out]
    return [[(c[0] + x, c[1] + y) for x, y in tr] for tr in out]


def sitio_numero(f, agujeros, texto):
    """Busca dentro de la pieza (sin tocar agujeros ni ranuras) el sitio para el número más grande."""
    libre = f
    for ax, ay, d in agujeros:
        libre = libre.difference(Point(ax, ay).buffer(d / 2 + NUM_HOLGURA, quad_segs=8))
    libre = libre.buffer(-NUM_HOLGURA)
    if libre.is_empty:
        return None
    zonas = sorted(getattr(libre, "geoms", [libre]), key=lambda g: -g.area)
    candidatos = []
    for z in zonas:
        if z.geom_type != "Polygon" or z.area < 1:
            continue
        c = polylabel(z, tolerance=0.2)
        x0, y0, x1, y1 = z.bounds
        rejilla = [(x0 + i * 1.0, y0 + j * 1.0) for i in range(int(x1 - x0) + 1) for j in range(int(y1 - y0) + 1)]
        rejilla = [q for q in rejilla if z.contains(Point(q))]
        rejilla.sort(key=lambda q: (q[0] - c.x) ** 2 + (q[1] - c.y) ** 2)
        candidatos += [(c.x, c.y)] + rejilla[:400]
    for h in NUM_ALTOS:
        w, hb = caja_numero(texto, h)
        for girado in (False, True):
            bw, bh = (hb, w) if girado else (w, hb)
            for cx, cy in candidatos:
                if libre.contains(box(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)):
                    return h, (cx, cy), girado
    return None


# ---------------------------------------------------------------- colocación por siluetas (rejilla de RES mm)
RES = 0.5                    # paso de la rejilla
BORDE = RES * 0.75           # medio paso en diagonal: así la separación real nunca baja de HUECO
ANGULOS = (0, 90, 180, 270)
_SILUETAS = {}


def girar(forma, angulo):
    """La forma girada y con la esquina inferior izquierda de su caja en (0, 0)."""
    f = affinity.rotate(forma, angulo, origin=(0, 0))
    x0, y0, _, _ = f.bounds
    return affinity.translate(f, -x0, -y0)


def rasterizar(f, x0, y0, nx, ny):
    """Celdas (centros en x0 + i·RES, y0 + j·RES) que caen dentro de f."""
    xs, ys = np.meshgrid(x0 + np.arange(nx) * RES, y0 + np.arange(ny) * RES)
    return shapely.intersects_xy(f, xs, ys)


def silueta(p, angulo):
    """Máscara de la pieza, engordada BORDE, y cuántas celdas sobresale por abajo/izquierda."""
    clave = (p.forma.wkb, angulo)
    if clave not in _SILUETAS:
        f = Polygon(girar(p.forma, angulo).exterior).buffer(BORDE)
        m = ceil(BORDE / RES)
        _, _, x1, y1 = f.bounds
        _SILUETAS[clave] = rasterizar(f, -m * RES, -m * RES, int(x1 / RES) + m + 2, int(y1 / RES) + m + 2), m
    return _SILUETAS[clave]


class Tablero:
    M = 16                                       # celdas de colchón alrededor de la zona útil

    def __init__(self):
        self.ancho, self.alto = ANCHO - 2 * MARGEN, ALTO - 2 * MARGEN
        self.ocupado = np.zeros((int(self.alto / RES) + 2 * self.M, int(self.ancho / RES) + 2 * self.M))
        self.colocadas = []                      # (pieza, x, y, ángulo)
        self._fft = None

    def marcar(self, forma):
        """Ocupa la forma (coordenadas de la zona útil) y HUECO alrededor."""
        f = forma.buffer(HUECO + BORDE)
        x0, y0, x1, y1 = f.bounds
        i0, j0 = max(0, int(x0 / RES) + self.M - 1), max(0, int(y0 / RES) + self.M - 1)
        i1 = min(self.ocupado.shape[1], int(x1 / RES) + self.M + 2)
        j1 = min(self.ocupado.shape[0], int(y1 / RES) + self.M + 2)
        dentro = rasterizar(f, (i0 - self.M) * RES, (j0 - self.M) * RES, i1 - i0, j1 - j0)
        self.ocupado[j0:j1, i0:i1][dentro] = 1
        self._fft = None

    def buscar(self, p):
        """(x, y, ángulo) más a la izquierda y abajo donde la pieza cabe, o None."""
        forma_fft = [_rapido(n) for n in self.ocupado.shape]
        if self._fft is None:
            self._fft = np.fft.rfft2(self.ocupado, forma_fft)
        mejor = None
        for angulo in ANGULOS:
            _, _, w, h = girar(p.forma, angulo).bounds
            nx, ny = int((self.ancho - w) / RES + 1e-6) + 1, int((self.alto - h) / RES + 1e-6) + 1
            if nx <= 0 or ny <= 0:
                continue
            mascara, m = silueta(p, angulo)
            solape = np.fft.irfft2(self._fft * np.conj(np.fft.rfft2(mascara, forma_fft)), forma_fft)
            d = self.M - m                        # índice de la máscara cuando la pieza está en x = 0
            libres = np.argwhere(solape[d:d + ny, d:d + nx].T < 0.5)
            if len(libres):
                i, j = libres[0]
                clave = (i * RES + w, j * RES + h)     # la que menos avanza hacia la derecha
                if mejor is None or clave < mejor[0]:
                    mejor = (clave, float(i * RES), float(j * RES), angulo)
        return mejor[1:] if mejor else None

    def poner(self, p):
        sitio = self.buscar(p)
        if not sitio:
            return False
        x, y, angulo = sitio
        self.marcar(affinity.translate(girar(p.forma, angulo), x, y))
        self.colocadas.append((p, x, y, angulo))
        return True


def _rapido(n):
    """Primer tamaño >= n cuya FFT es rápida (solo factores 2, 3 y 5)."""
    while True:
        m = n
        for k in (2, 3, 5):
            while m % k == 0:
                m //= k
        if m == 1:
            return n
        n += 1


def rellenar(t, extras):
    """Mete en el tablero t todas las piezas extra que quepan; devuelve las que no."""
    return [p for p in sorted(extras, key=lambda p: -p.forma.area) if not t.poner(p)]


def _lados(p):
    x0, y0, x1, y1 = p.forma.bounds
    return x1 - x0, y1 - y0


# órdenes en que se meten las piezas; si con el primero hacen falta más de 2 tableros, se prueban los demás
ORDENES = (
    lambda p: -_lados(p)[0] * _lados(p)[1],              # las de caja más grande primero
    lambda p: -p.forma.area,                             # las de más área
    lambda p: (-max(_lados(p)), -p.forma.area),          # las más largas
)


def colocar(lista):
    """Coloca las piezas en los menos tableros posibles."""
    mejor = None
    for orden in ORDENES:
        t = _colocar(sorted(lista, key=orden))
        if mejor is None or len(t) < len(mejor):
            mejor = t
        if len(mejor) <= 2:
            break
    return mejor


def _colocar(ordenadas):
    """Cada pieza va al primer tablero donde quepa."""
    tableros = []

    def nuevo():
        t = Tablero()
        if RESERVA and len(tableros) == 1:
            w, h = RESERVA
            t.marcar(box(t.ancho - w, t.alto - h, t.ancho, t.alto))
        tableros.append(t)
        return t

    nuevo()
    nuevo()
    for p in ordenadas:
        if not any(t.poner(p) for t in tableros) and not nuevo().poner(p):
            sys.exit(f"{p.nombre} no cabe en un tablero de {ANCHO:g} x {ALTO:g}")
    return [t for t in tableros if t.colocadas]


def main():
    lista = piezas()
    tableros = colocar(lista + probetas())    # la probeta se coloca como una pieza más
    n_base = [len(t.colocadas) for t in tableros]
    extras = repuestos(lista)
    sobran = rellenar(tableros[-1], extras)
    for t in tableros[:-1]:
        sobran = rellenar(t, sobran)          # lo que no cabe en el último, en los huecos de los otros
    corte, borde, textos, grabado = [], [], [], []
    svgs = [[] for _ in tableros]
    svgs_eng = [[] for _ in tableros]
    leyenda = []                      # (tablero, número, nombre, alto del número o None)
    num = 0
    for i, t in enumerate(tableros):
        ox = i * (ANCHO + SEP_TABLEROS)
        borde.append(("rectang", {"p1": [r(ox), 0], "p2": [r(ox + ANCHO), ALTO]}))
        textos.append(("text", {"at": [r(ox), ALTO + 8], "height": 8, "justify": "BL",
                                "text": f"TABLERO {i + 1}  ({len(t.colocadas)} piezas)"}))
        for k, (p, x, y, giro) in enumerate(t.colocadas):
            num += 1
            f = p.forma
            f = affinity.rotate(f, giro, origin=(0, 0))
            bx0, by0, _, _ = f.bounds
            dx, dy = ox + MARGEN + x - bx0, MARGEN + y - by0
            f = affinity.translate(f, dx, dy)
            if p.circulo:
                c = f.centroid
                corte.append(("circle", {"center": [r(c.x), r(c.y)], "radius": p.circulo}))
                svgs[i].append(("c", c.x - ox, c.y, p.circulo))
            else:
                corte.append(("pline", {"vertices": anillo_pts(f.exterior), "closed": True}))
                svgs[i].append(("p", [(x - ox, y) for x, y in f.exterior.coords[:-1]]))
            for ring in f.interiors:
                corte.append(("pline", {"vertices": anillo_pts(ring), "closed": True}))
                svgs[i].append(("p", [(x - ox, y) for x, y in ring.coords[:-1]]))
            ags = []
            for ax, ay, d in p.agujeros:
                ax, ay = affinity.rotate(Point(ax, ay), giro, origin=(0, 0)).coords[0]
                ags.append((ax + dx, ay + dy, d))
                corte.append(("circle", {"center": [r(ax + dx), r(ay + dy)], "diameter": d}))
                svgs[i].append(("c", ax + dx - ox, ay + dy, d / 2))
            # número grabado
            nombre = p.nombre + (" (repuesto)" if k >= n_base[i] and p.nombre.split()[0] != "PROBETA" else "")
            sitio = sitio_numero(f, ags, str(num))
            leyenda.append((i + 1, num, nombre, sitio[0] if sitio else None))
            if sitio:
                h, cen, girado = sitio
                for tr in trazos_numero(str(num), h, cen, girado):
                    grabado.append(("pline", {"vertices": [[r(a), r(b)] for a, b in tr], "closed": False}))
                    svgs_eng[i].append(("l", [(a - ox, b) for a, b in tr]))
        # marcas de registro (iguales en el SVG de corte y en el de grabado)
        for tr in REGISTRO:
            for capa, lst in ((corte, svgs[i]), (grabado, svgs_eng[i])):
                capa.append(("pline", {"vertices": [[r(a + ox), r(b)] for a, b in tr], "closed": False}))
                lst.append(("l", tr))
        # leyenda debajo del tablero
        filas = [e for e in leyenda if e[0] == i + 1]
        textos.append(("text", {"at": [r(ox), -10], "height": 5, "justify": "BL",
                                "text": f"TABLERO {i + 1}: NÚMEROS GRABADOS"}))
        por_col = (len(filas) + 3) // 4
        for j, (_, n, nombre, h) in enumerate(filas):
            col, fila = divmod(j, por_col)
            txt = f"{n:>2}  {nombre}" + ("" if h else "  (sin número: no cabe)")
            textos.append(("text", {"at": [r(ox + col * ANCHO / 4), r(-20 - fila * 5.5)], "height": 3.5,
                                    "justify": "BL", "text": txt}))

    cmds = [("layer.new", {"name": "CORTE", "color": "red"}),
            ("layer.new", {"name": "TABLERO", "color": "white"}),
            ("layer.new", {"name": "TEXTOS", "color": "yellow"}),
            ("layer.new", {"name": "GRABADO", "color": "blue"})]
    for capa, l in (("TABLERO", borde), ("TEXTOS", textos), ("CORTE", corte), ("GRABADO", grabado)):
        cmds.append(("layer.current", {"name": capa}))
        cmds += l
    cmds += [("layer.current", {"name": "0"}), ("zoom", {"mode": "extents"})]
    args = [CLI, "run", "--metric"]
    for cid, prm in cmds:
        args += ["--cmd", f"{cid} {json.dumps(prm, ensure_ascii=False)}"]
    args += ["--save", os.path.abspath(SALIDA)]
    res = subprocess.run(args, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout[-2000:], res.stderr[-2000:])
        sys.exit(1)
    os.makedirs(DIR_SVG, exist_ok=True)
    for i in range(len(tableros)):
        escribir_svg(os.path.join(DIR_SVG, f"tablero_{i + 1}_cut.svg"), svgs[i], "#ff0000")
        escribir_svg(os.path.join(DIR_SVG, f"tablero_{i + 1}_eng.svg"), svgs_eng[i], "#0000ff")
    with open(os.path.join(DIR_SVG, "..", "numeros_tableros.json"), "w") as fh:
        json.dump([{"tablero": a, "numero": b, "pieza": c, "alto_mm": d} for a, b, c, d in leyenda],
                  fh, ensure_ascii=False, indent=1)
    area_t = ANCHO * ALTO
    print(f"{len(lista)} piezas en {len(tableros)} tableros de {ANCHO:g} x {ALTO:g} mm -> {os.path.abspath(SALIDA)}")
    for i, t in enumerate(tableros):
        a = sum(p.forma.area for p, *_ in t.colocadas)
        print(f"  tablero {i + 1}: {len(t.colocadas)} piezas ({n_base[i]} + {len(t.colocadas) - n_base[i]} extra), "
              f"{100 * a / area_t:.0f} % de madera usada")
    print(f"  extras: {len(extras) - len(sobran)} de {len(extras)} repuestos colocados"
          + (": no caben " + ", ".join(p.nombre for p in sobran) if sobran else ""))
    sin = [f"{n} {nom}" for _, n, nom, h in leyenda if not h]
    print(f"  números grabados: {len(leyenda) - len(sin)} de {len(leyenda)}" + (" (no caben: " + ", ".join(sin) + ")" if sin else ""))
    print(f"  SVG -> {os.path.abspath(DIR_SVG)}")


def escribir_svg(ruta, trazos, color):
    """SVG 1:1 en mm del tamaño del tablero: solo trazos finos de un color, sin relleno ni textos."""
    def y(v):
        return ALTO - v
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO:g}mm" height="{ALTO:g}mm" '
           f'viewBox="0 0 {ANCHO:g} {ALTO:g}">',
           f'<g fill="none" stroke="{color}" stroke-width="0.1">']
    for t in trazos:
        if t[0] == "c":
            _, cx, cy, rad = t
            out.append(f'<circle cx="{cx:.3f}" cy="{y(cy):.3f}" r="{rad:.3f}"/>')
        else:
            pts = " ".join(f"{px:.3f},{y(py):.3f}" for px, py in t[1])
            out.append(f'<{"polygon" if t[0] == "p" else "polyline"} points="{pts}"/>')
    out += ["</g>", "</svg>"]
    with open(ruta, "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
