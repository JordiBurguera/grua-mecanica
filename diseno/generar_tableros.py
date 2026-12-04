"""Tableros para exportar al láser: las piezas del despiece colocadas en tableros de 580 x 350 mm.

Coge las mismas piezas que generar_despiece.py (solo la variante A del brazo), sin nombres,
cotas ni marcas: solo los trazos de corte. Las coloca sin orden, para que quepan las máximas
en cada tablero (rectángulos con giro de 90°, algoritmo MaxRects), y dibuja un rectángulo por
tablero en la capa TABLERO para ver el borde (no se corta).

Uso:  python diseno/generar_tableros.py      (necesita shapely)
Salida: cad/cadcraft/excavadora_tableros.dwg
"""
import json, os, subprocess, sys
from shapely import affinity

sys.path.insert(0, os.path.dirname(__file__))
from generar_despiece import grupos, anillo_pts, r, CLI  # noqa

ANCHO, ALTO = 580.0, 350.0   # tablero 58 x 35 cm
MARGEN = 5.0                 # distancia al borde del tablero
HUECO = 3.0                  # separación entre piezas
SEP_TABLEROS = 60.0          # distancia entre tableros en el dibujo
SALIDA = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "excavadora_tableros.dwg")


def piezas():
    out = []
    for titulo, ps in grupos():
        if "VARIANTE B" in titulo:
            continue
        out += ps
    return out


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
    corte, borde, textos = [], [], []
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
            else:
                corte.append(("pline", {"vertices": anillo_pts(f.exterior), "closed": True}))
            for ring in f.interiors:
                corte.append(("pline", {"vertices": anillo_pts(ring), "closed": True}))
            for ax, ay, d in p.agujeros:
                if giro:
                    ax, ay = -ay, ax
                corte.append(("circle", {"center": [r(ax + dx), r(ay + dy)], "diameter": d}))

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
    area_t = ANCHO * ALTO
    print(f"{len(lista)} piezas en {len(tableros)} tableros de {ANCHO:g} x {ALTO:g} mm -> {os.path.abspath(SALIDA)}")
    for i, t in enumerate(tableros):
        a = sum(p.forma.area for p, *_ in t.colocadas)
        print(f"  tablero {i + 1}: {len(t.colocadas)} piezas, {100 * a / area_t:.0f} % de madera usada")


if __name__ == "__main__":
    main()
