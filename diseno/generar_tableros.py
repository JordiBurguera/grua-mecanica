"""Tableros para exportar al láser: las piezas del despiece colocadas en tableros de 580 x 350 mm.

Coge las mismas piezas que generar_despiece.py (solo la variante A del brazo), sin nombres,
cotas ni marcas: solo los trazos de corte. Las coloca sin orden, para que quepan las máximas
en cada tablero (rectángulos con giro de 90°, algoritmo MaxRects), y dibuja un rectángulo por
tablero en la capa TABLERO para ver el borde (no se corta).

El tablero 2 (el último) se rellena después con REPUESTOS (una copia de cada pieza pequeña)
y con la PROBETA para medir el kerf y el ajuste de los agujeros, sin tocar lo ya colocado.

Cada pieza lleva un NÚMERO para grabar (capa GRABADO), dibujado con trazos de línea (sin fuente)
y subrayado para saber hacia dónde se lee (el 6 y el 9). Debajo de cada tablero, en la capa TEXTOS,
va la leyenda número -> pieza.

Uso:  python diseno/generar_tableros.py      (necesita shapely)
Salida: cad/cadcraft/excavadora_tableros.dwg y, por tablero, dos SVG 1:1 en mm del tamaño del tablero:
        cad/cadcraft/svg/tablero_N_cut.svg (trazos de corte) y tablero_N_eng.svg (números a grabar).
        Los dos llevan las mismas marcas de registro en dos esquinas, para alinearlos en xTool.
"""
import json, os, subprocess, sys
from shapely import affinity
from shapely.geometry import box, Point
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


# ---------------------------------------------------------------- MaxRects (mejor ajuste de lado corto)
class Tablero:
    def __init__(self, w, h):
        self.libres = [(0.0, 0.0, w, h)]
        self.colocadas = []          # (pieza, x, y, girada)

    def buscar(self, w, h):
        mejor = None
        for fx, fy, fw, fh in self.libres:
            for ww, hh, giro in ((w, h, False), (h, w, True)):
                if ww <= fw + 1e-9 and hh <= fh + 1e-9:
                    corto, largo = min(fw - ww, fh - hh), max(fw - ww, fh - hh)
                    clave = (corto, largo)
                    if mejor is None or clave < mejor[0]:
                        mejor = (clave, fx, fy, ww, hh, giro)
        return mejor

    def ocupar(self, x, y, w, h):
        nuevos = []
        for fx, fy, fw, fh in self.libres:
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                nuevos.append((fx, fy, fw, fh))
                continue
            if x > fx:
                nuevos.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                nuevos.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy:
                nuevos.append((fx, fy, fw, y - fy))
            if y + h < fy + fh:
                nuevos.append((fx, y + h, fw, fy + fh - y - h))
        # quitar los contenidos en otros
        self.libres = [a for i, a in enumerate(nuevos)
                       if not any(i != j and a[0] >= b[0] and a[1] >= b[1] and a[0] + a[2] <= b[0] + b[2]
                                  and a[1] + a[3] <= b[1] + b[3] and (a != b or i > j)
                                  for j, b in enumerate(nuevos))]


def rellenar(t, extras):
    """Mete en el tablero t todas las piezas extra que quepan; devuelve las que no."""
    sobran = []
    for p in sorted(extras, key=lambda p: -p.forma.area):
        x0, y0, x1, y1 = p.forma.bounds
        b = t.buscar(x1 - x0 + HUECO, y1 - y0 + HUECO)
        if not b:
            sobran.append(p)
            continue
        _, x, y, w, h, giro = b
        t.ocupar(x, y, w, h)
        t.colocadas.append((p, x, y, giro))
    return sobran


# en qué orden se prefieren las piezas; si el primero necesita más de 2 tableros, se prueban los demás
CRITERIOS = (
    lambda p, b: b[0],                                   # la que mejor encaja
    lambda p, b: -p.forma.area,                          # la de más área
    lambda p, b: -max(_lados(p)),                        # la más larga
    lambda p, b: -min(_lados(p)),                        # la más ancha
    lambda p, b: -sum(_lados(p)),                        # la de más perímetro
)


def _lados(p):
    x0, y0, x1, y1 = p.forma.bounds
    return x1 - x0, y1 - y0


def colocar(lista):
    """Coloca las piezas en los menos tableros posibles."""
    mejor = None
    for criterio in CRITERIOS:
        t = _colocar(lista, criterio)
        if mejor is None or len(t) < len(mejor):
            mejor = t
        if len(mejor) <= 2:
            break
    return mejor


def _colocar(lista, criterio):
    """Llena los tableros uno a uno: en cada tablero entra la pieza que prefiera el criterio."""
    util_w, util_h = ANCHO - 2 * MARGEN + HUECO, ALTO - 2 * MARGEN + HUECO
    pendientes = sorted(lista, key=lambda p: -p.forma.area)
    tableros = []
    while pendientes:
        t = Tablero(util_w, util_h)
        if RESERVA and len(tableros) == 1:
            w, h = RESERVA[0] + 2 * HUECO, RESERVA[1] + 2 * HUECO
            t.ocupar(util_w - w, util_h - h, w, h)
        while True:
            mejor = None
            for p in pendientes:
                x0, y0, x1, y1 = p.forma.bounds
                b = t.buscar(x1 - x0 + HUECO, y1 - y0 + HUECO)
                if b and (mejor is None or criterio(p, b) < criterio(*mejor)):
                    mejor = (p, b)
            if not mejor:
                break
            p, (_, x, y, w, h, giro) = mejor
            t.ocupar(x, y, w, h)
            t.colocadas.append((p, x, y, giro))
            pendientes.remove(p)
        if not t.colocadas:
            sys.exit(f"Hay piezas que no caben en un tablero de {ANCHO:g} x {ALTO:g}")
        tableros.append(t)
    return tableros


def main():
    lista = piezas()
    tableros = colocar(lista)
    n_base = [len(t.colocadas) for t in tableros]
    extras = probetas() + repuestos(lista)
    sobran = rellenar(tableros[-1], extras)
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
            if giro:
                f = affinity.rotate(f, 90, origin=(0, 0))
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
                if giro:
                    ax, ay = -ay, ax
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
    print(f"  extras: {len(extras) - len(sobran)} de {len(extras)} colocadas"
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
