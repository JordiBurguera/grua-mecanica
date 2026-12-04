"""Tableros para exportar al láser: las piezas del despiece colocadas en tableros de 580 x 350 mm.

Coge las mismas piezas que generar_despiece.py (solo la variante A del brazo), sin nombres,
cotas ni marcas: solo los trazos de corte. Las coloca sin orden, para que quepan las máximas
en cada tablero (rectángulos con giro de 90°, algoritmo MaxRects), y dibuja un rectángulo por
tablero en la capa TABLERO para ver el borde (no se corta).

El tablero 2 (el último) se rellena después con REPUESTOS (una copia de cada pieza pequeña)
y con la PROBETA para medir el kerf y el ajuste de los agujeros, sin tocar lo ya colocado.

Uso:  python diseno/generar_tableros.py      (necesita shapely)
Salida: cad/cadcraft/excavadora_tableros.dwg y cad/cadcraft/svg/tablero_N.svg
        (un SVG por tablero, 1:1 en mm, solo los trazos de corte, sin ninguna marca)
"""
import json, os, subprocess, sys
from shapely import affinity

sys.path.insert(0, os.path.dirname(__file__))
from generar_despiece import grupos, anillo_pts, r, CLI, Pieza, rect, union, T  # noqa

ANCHO, ALTO = 580.0, 350.0   # tablero 58 x 35 cm
MARGEN = 5.0                 # distancia al borde del tablero
HUECO = 3.0                  # separación entre piezas
SEP_TABLEROS = 60.0          # distancia entre tableros en el dibujo
SALIDA = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "excavadora_tableros.dwg")
DIR_SVG = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "svg")
REPUESTO_MAX = 40.0          # piezas con el lado largo hasta 40 mm llevan una copia de repuesto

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


def colocar(lista):
    """Llena los tableros uno a uno: en cada tablero entra la pieza que mejor encaja, la que sea."""
    util_w, util_h = ANCHO - 2 * MARGEN + HUECO, ALTO - 2 * MARGEN + HUECO
    pendientes = sorted(lista, key=lambda p: -p.forma.area)
    tableros = []
    while pendientes:
        t = Tablero(util_w, util_h)
        while True:
            mejor = None
            for p in pendientes:
                x0, y0, x1, y1 = p.forma.bounds
                b = t.buscar(x1 - x0 + HUECO, y1 - y0 + HUECO)
                if b and (mejor is None or b[0] < mejor[1][0]):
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
    corte, borde, textos = [], [], []
    svgs = [[] for _ in tableros]
    for i, t in enumerate(tableros):
        ox = i * (ANCHO + SEP_TABLEROS)
        borde.append(("rectang", {"p1": [r(ox), 0], "p2": [r(ox + ANCHO), ALTO]}))
        textos.append(("text", {"at": [r(ox), ALTO + 8], "height": 8, "justify": "BL",
                                "text": f"TABLERO {i + 1}  ({len(t.colocadas)} piezas)"}))
        for p, x, y, giro in t.colocadas:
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
            for ax, ay, d in p.agujeros:
                if giro:
                    ax, ay = -ay, ax
                corte.append(("circle", {"center": [r(ax + dx), r(ay + dy)], "diameter": d}))
                svgs[i].append(("c", ax + dx - ox, ay + dy, d / 2))

    cmds = [("layer.new", {"name": "CORTE", "color": "red"}),
            ("layer.new", {"name": "TABLERO", "color": "white"}),
            ("layer.new", {"name": "TEXTOS", "color": "yellow"})]
    for capa, l in (("TABLERO", borde), ("TEXTOS", textos), ("CORTE", corte)):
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
    for i, trazos in enumerate(svgs):
        escribir_svg(os.path.join(DIR_SVG, f"tablero_{i + 1}.svg"), trazos)
    area_t = ANCHO * ALTO
    print(f"{len(lista)} piezas en {len(tableros)} tableros de {ANCHO:g} x {ALTO:g} mm -> {os.path.abspath(SALIDA)}")
    for i, t in enumerate(tableros):
        a = sum(p.forma.area for p, *_ in t.colocadas)
        print(f"  tablero {i + 1}: {len(t.colocadas)} piezas ({n_base[i]} + {len(t.colocadas) - n_base[i]} extra), "
              f"{100 * a / area_t:.0f} % de madera usada")
    print(f"  extras: {len(extras) - len(sobran)} de {len(extras)} colocadas"
          + (": no caben " + ", ".join(p.nombre for p in sobran) if sobran else ""))
    print(f"  SVG -> {os.path.abspath(DIR_SVG)}")


def escribir_svg(ruta, trazos):
    """SVG 1:1 en mm del tamaño del tablero: solo trazos rojos finos, sin relleno ni textos."""
    def y(v):
        return ALTO - v
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO:g}mm" height="{ALTO:g}mm" '
           f'viewBox="0 0 {ANCHO:g} {ALTO:g}">',
           '<g fill="none" stroke="#ff0000" stroke-width="0.1">']
    for t in trazos:
        if t[0] == "c":
            _, cx, cy, rad = t
            out.append(f'<circle cx="{cx:.3f}" cy="{y(cy):.3f}" r="{rad:.3f}"/>')
        else:
            pts = " ".join(f"{px:.3f},{y(py):.3f}" for px, py in t[1])
            out.append(f'<polygon points="{pts}"/>')
    out += ["</g>", "</svg>"]
    with open(ruta, "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
