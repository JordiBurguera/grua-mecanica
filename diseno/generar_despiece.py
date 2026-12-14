"""Despiece para láser: todas las placas de madera de la excavadora, en chapa de 5,1 mm.

Lee las medidas de geometria.py (las mismas que el 3D de SolidCraft), dibuja cada placa
en su propio plano y genera el plano de taller en CadCraft (DWG nativo) con 4 capas:
  CORTE   lo único que corta el láser (contornos, agujeros y ranuras)
  MARCAS  cruces en los centros de los agujeros
  TEXTOS  nombre de cada pieza, cantidad y a qué pieza gruesa pertenece cada capa
  COTAS   medidas

Uso:  python diseno/generar_despiece.py      (necesita shapely: pip install shapely)
Notas, cambios respecto al 3D y preguntas: cad/cadcraft/DESPIECE.md
"""
import json, os, subprocess, sys
from math import cos, sin, radians, pi, hypot, atan2, degrees
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

sys.path.insert(0, os.path.dirname(__file__))
from geometria import *  # noqa

T = float(os.environ.get("GROSOR", 5.1))   # grosor de la chapa (calibrate/calibrar.py lo cambia)
QS = 16                    # segmentos por cuarto de círculo en los contornos curvos
CLI = "/Applications/artcraft/cadcraft-cli"
SALIDA = os.path.join(os.path.dirname(__file__), "..", "cad", "cadcraft", "excavadora_despiece.dwg")


# ---------------------------------------------------------------- utilidades de geometría
def rect(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

def ranura(p0, p1, ancho):
    """Pletina de extremos redondos (stadium) de p0 a p1."""
    return LineString([p0, p1]).buffer(ancho / 2, quad_segs=QS)

def disco(c, r):
    return Point(c).buffer(r, quad_segs=QS)

def union(*g):
    return unary_union(list(g))


class Pieza:
    def __init__(self, nombre, forma, agujeros=(), cant=1, nota="", circulo=None, cotas_extra=(), texto_ancho=None):
        self.nombre = nombre
        self.forma = forma            # Polygon (con huecos interiores = ranuras cerradas)
        self.agujeros = list(agujeros)  # (x, y, diámetro): se dibujan como círculos reales
        self.cant = cant
        self.nota = nota              # segunda línea de texto (capa, conjunto...)
        self.circulo = circulo        # contorno circular exacto (radio) en lugar de polígono
        self.cotas_extra = list(cotas_extra)  # (p1, p2, "h"|"v"|"a", desplazamiento)
        self.texto_ancho = texto_ancho        # texto de la cota de ancho y alto (p. ej. "Ø160")

    def comprobar(self):
        f = self.forma
        assert f.is_valid, f"{self.nombre}: forma no válida"
        assert isinstance(f, Polygon), f"{self.nombre}: la pieza queda partida en {len(f.geoms)} trozos"
        for x, y, d in self.agujeros:
            p = Point(x, y)
            assert f.contains(p), f"{self.nombre}: agujero ({x:.1f},{y:.1f}) fuera de la pieza"
            margen = f.exterior.distance(p) - d / 2
            for i in f.interiors:
                margen = min(margen, Polygon(i).exterior.distance(p) - d / 2)
            assert margen >= 1.0, f"{self.nombre}: agujero ({x:.1f},{y:.1f}) a {margen:.2f} mm del borde"


# ---------------------------------------------------------------- 1. CHASIS (2 capas = 10,2 mm; el 3D tiene 9)
SOP_Y = (66.8, 66.8 + 2 * T)       # soportes de eje: 2 capas, a 3 mm del borde del chasis

def chasis(capa):
    f = rect(-CH_L / 2, -CH_W / 2, CH_L / 2, CH_W / 2)
    for x in (EJE_X, -EJE_X):
        for s in (1, -1):
            f = f.difference(rect(x - 5, s * SOP_Y[0], x + 5, s * SOP_Y[1]))
    return Pieza(f"CHASIS capa {capa}", f, [(0, 0, 6.5), (GIRO_RAIZ[0], GIRO_RAIZ[1], 3.2)],
                 nota=f"capa {capa} de 2 del CHASIS (pegar las 2 con las ranuras alineadas)")

def soporte(letra, capa):
    f = union(rect(-12, 0, 12, 20), rect(-5, 20, 5, 20 + 2 * T))
    return Pieza(f"SOPORTE EJE {letra} capa {capa}", f, [(0, 10, 4.4)],
                 nota=f"capa {capa} de 2 del soporte {letra} (el diente entra en el chasis)")

# ---------------------------------------------------------------- 2. RUEDAS (3 capas = 15,3 mm) Y POLEAS
N_TACOS, R_BASE, R_TACO = 14, 27.6, 30.0

def banda_rodadura(desfase):
    """Contorno con tacos tipo 4x4: tacos rectos de 2,4 mm, la mitad del paso."""
    paso = 2 * pi / N_TACOS
    pts = []
    for k in range(N_TACOS):
        a0 = k * paso + desfase * paso
        for j in range(5):
            t = a0 + 0.5 * paso * j / 4
            pts.append((R_TACO * cos(t), R_TACO * sin(t)))
        for j in range(5):
            t = a0 + 0.5 * paso + 0.5 * paso * j / 4
            pts.append((R_BASE * cos(t), R_BASE * sin(t)))
    return Polygon(pts)

def rueda(letra, capa):
    if capa == 2:      # capa central: tacos desfasados medio paso -> dibujo en bloques alternos
        f, ag, txt = banda_rodadura(0.5), [(0, 0, 4)], "central (tacos desfasados)"
    else:
        f, ag = banda_rodadura(0.0), [(0, 0, 4)]
        txt = "exterior (con llanta)" if capa == 1 else "interior"
        if capa == 1:  # llanta: 5 aligeramientos en la cara de fuera
            ag += [(15 * cos(radians(90 + 72 * i)), 15 * sin(radians(90 + 72 * i)), 9) for i in range(5)]
    return Pieza(f"RUEDA {letra} capa {capa}", f, ag, nota=f"capa {capa} de 3 de la rueda {letra}: {txt}")

def polea(letra, capa):
    r = 9.0 if capa != 2 else 6.0
    return Pieza(f"POLEA {letra} capa {capa}", disco((0, 0), r), [(0, 0, 4)], circulo=r,
                 nota=f"capa {capa} de 3 de la polea {letra} ({'pestaña' if capa != 2 else 'garganta'})")


# ---------------------------------------------------------------- 3. TORRETA (2 capas) Y LO QUE VA ENCIMA
TOR_R = TOR_D / 2
CONTRA = dict(x0=-75.0, x1=-25.0, y0=-50.0, y1=50.0, h=25.0)
TAB_XW = ((-15, -5), (5, 15))       # dientes de las paredes X del contrapeso (en y)
TAB_YW = (-55, -45)                 # diente de las paredes Y del contrapeso (en x)
BASE_TABS = ((-10, 0), (20, 30))    # dientes de las mejillas de la base de la pluma (en x)
BASE_Y = (12.5, 12.5 + T)           # mejillas por fuera de la pluma (24 de ancho) con 0,5 de holgura
HP_Y = (OREJ_Y0, OREJ_Y0 + T)       # horquillas de la jeringa de la pluma, detrás
HP_TABS = ((-66, -58), (-48, -40))

def torreta(capa):
    f = disco((0, 0), TOR_R)
    if capa == 2:
        c = CONTRA
        for s in (1, -1):
            for x0, x1 in BASE_TABS:
                f = f.difference(rect(x0, s * BASE_Y[0], x1, s * BASE_Y[1]))
            for x0, x1 in HP_TABS:
                f = f.difference(rect(x0, s * HP_Y[0], x1, s * HP_Y[1]))
            for y0, y1 in TAB_XW:
                f = f.difference(rect(c["x0"], y0, c["x0"] + T, y1))
                f = f.difference(rect(c["x1"] - T, y0, c["x1"], y1))
            f = f.difference(rect(TAB_YW[0], s * (c["y1"] - T), TAB_YW[1], s * c["y1"]))
    txt = "abajo, sobre el rodamiento" if capa == 1 else "arriba: ranuras de la base de la pluma, horquillas y contrapeso"
    return Pieza(f"TORRETA capa {capa}", f, [(0, 0, 6)], texto_ancho="Ø160", nota=f"capa {capa} de 2 de la TORRETA ({txt})")

def manivela():
    f = union(ranura((0, 0), MANIVELA_CODO, MANIVELA_ANCHO), ranura(MANIVELA_CODO, (0, MANIVELA_R), MANIVELA_ANCHO))
    return Pieza("MANIVELA GIRO", f, [(0, 0, 6), (0, MANIVELA_R, 3.2)],
                 nota="bajo el chasis, en el M6 del giro; va entre las 2 mejillas de la punta")

def mejilla_base(n):
    f = union(rect(-15, 0, 35, 16), *[rect(a, -T, b, 0) for a, b in BASE_TABS])
    return Pieza(f"BASE PLUMA mejilla {n}", f, [(B0[0], B0[1] - TOR_TOP, 4.4)],
                 nota="las 2 mejillas forman la horquilla del pie de la pluma (sustituyen al listón)")

def horquilla_pluma(n):
    zr = R0[1] - TOR_TOP          # altura de la raíz respecto a la cara de arriba de la torreta
    f = union(Polygon([(HPLUMA_X[0], 0), (HPLUMA_X[1], 0), (R0[0] + 7, zr), (R0[0] + 5, zr + 6),
                       (R0[0] - 5, zr + 6), (R0[0] - 6, zr)]), *[rect(a, -T, b, 0.01) for a, b in HP_TABS])
    return Pieza(f"HORQUILLA PLUMA {n}", f, [(R0[0], zr, D_ROSCA), (GOMA_T[0], GOMA_T[1] - TOR_TOP, 3.2)],
                 nota="detrás: atraviesa el fondo del contrapeso; raíz de la jeringa de la pluma")

def contrapeso():
    c, h = CONTRA, CONTRA["h"]
    segs = [T + i * (h - T) / 3 for i in range(4)]      # 3 dedos en las esquinas verticales
    base = rect(c["x0"], c["y0"], c["x1"], c["y1"])
    for s in (1, -1):
        for y0, y1 in TAB_XW:
            base = base.difference(rect(c["x0"], y0, c["x0"] + T, y1)).difference(rect(c["x1"] - T, y0, c["x1"], y1))
        base = base.difference(rect(TAB_YW[0], s * (c["y1"] - T), TAB_YW[1], s * c["y1"]))
        base = base.difference(rect(HPLUMA_X[0], s * HP_Y[0], HPLUMA_X[1], s * HP_Y[1]))
    # pared X (perpendicular a x): coordenadas (y, z)
    px = rect(c["y0"], T, c["y1"], h)
    for y0, y1 in ((c["y0"], c["y0"] + T), (c["y1"] - T, c["y1"])):
        px = px.difference(rect(y0, segs[1], y1, segs[2]))
    px = union(px, *[rect(a, -T, b, T) for a, b in TAB_XW])
    # pared Y (perpendicular a y): coordenadas (x, z)
    py = rect(c["x0"], T, c["x1"], h)
    for x0, x1 in ((c["x0"], c["x0"] + T), (c["x1"] - T, c["x1"])):
        py = py.difference(rect(x0, segs[0], x1, segs[1])).difference(rect(x0, segs[2], x1, segs[3]))
    py = union(py, rect(TAB_YW[0], -T, TAB_YW[1], T))
    nota = "caja del contrapeso (250 g): los dientes de abajo cruzan el fondo y entran en la torreta"
    return ([Pieza("CONTRAPESO fondo", base, nota=nota)]
            + [Pieza(f"CONTRAPESO pared larga {i}", px, nota=nota) for i in (1, 2)]
            + [Pieza(f"CONTRAPESO pared corta {i}", py, nota=nota) for i in (1, 2)])


# ---------------------------------------------------------------- 4. PLUMA (cajón: 2 laterales 1:1 + tapa y fondo)
# Coordenadas propias: s a lo largo de la pluma desde el pie B0, n hacia arriba-atrás (n_up).
PL_L, PL_W = PLUMA_L, PLUMA_ANCHO
TIRA_S = (22.0, 238.0)
TABS_ARRIBA = (49, 103, 157, 211)
TABS_ABAJO = (40, 72, 170, 215)          # libres de las orejetas del codo

def lateral_pluma(n):
    f = ranura((0, 0), (PL_L, 0), PL_W)
    sector = Polygon([(0, 0)] + [(17.5 * cos(radians(t)), 17.5 * sin(radians(t)))
                                 for t in [100 + 220 * i / 44 for i in range(45)]])
    f = f.difference(sector.difference(disco((0, 0), PIE_R_BOSS)))      # pie redondeado a R7
    h = PL_W / 2
    for c in TABS_ARRIBA:
        f = f.difference(rect(c - 10, h - T, c + 10, h + 1))
    for c in TABS_ABAJO:
        f = f.difference(rect(c - 10, -h - 1, c + 10, -h + T))
    ag = ([(0, 0, 4.4), (PL_L, 0, 4.4), (PIE_S + OREJETA_PLUMA_TORN[0], OREJETA_PLUMA_TORN[1], 3.2)]
          + [(CODO_S + s, n_, 3.2) for s, n_ in OREJETA_CODO_TORN] + [(GOMA_S, 0, 3.2)])
    return Pieza(f"PLUMA lateral {n}", f, ag, cotas_extra=[((0, 0), (PL_L, 0), "a", 22)],
                 nota="lateral 1:1 del 3D con el pie a R7; el pasador Ø4 del pie y del codo pasan por aquí")

def tira_pluma(cual):
    tabs = TABS_ARRIBA if cual == "tapa" else TABS_ABAJO
    w = PL_W * 0 + (24 - 2 * T) / 2       # media anchura interior (13,8 / 2)
    f = rect(TIRA_S[0], -w, TIRA_S[1], w)
    f = union(f, *[rect(c - 10, -12, c + 10, 12) for c in tabs])
    if cual == "tapa":
        f = f.difference(rect(PIE_S - 8, -T / 2, PIE_S + 8, T / 2))    # la atraviesa la orejeta de la jeringa
    return Pieza(f"PLUMA {cual}", f, nota="cierra el cajón entre los 2 laterales; los dientes entran en sus muescas")

def orejeta_codo(n):
    f = Polygon([(CODO_S + s, v) for s, v in OREJETA_CODO_L])
    ag = [(CODO_S + s, v, 3.2) for s, v in OREJETA_CODO_TORN] + [(CODO_S, -CODO_N, D_ROSCA)]
    return Pieza(f"OREJETA CODO {n}", f, ag,
                 nota="por fuera del lateral, con 2 M3 que pasan la pluma y 2 mm de arandelas; raíz de la jeringa del codo")

def orejeta_jeringa_pluma():
    f = Polygon([(PIE_S + s, v) for s, v in OREJETA_PLUMA_L])
    ag = [(PIE_S + OREJETA_PLUMA_TORN[0], OREJETA_PLUMA_TORN[1], 3.2), (PIE_S, PIE_N, 3.2)]
    return Pieza("OREJETA JERINGA PLUMA", f, ag,
                 nota="en el centro: atraviesa la tapa y la sujeta un M3; punta de la jeringa de la pluma")

# ---------------------------------------------------------------- 5. BRAZO (2 placas), en 2 variantes
# Coordenadas propias: s desde el codo E hacia la muñeca W, n = a_up.
BR_L, BR_W = BRAZO_L, BRAZO_ANCHO
T1_L, R2_L, CENTRO_L = BRAZO_T1, BRAZO_R2, BRAZO_CENTRO
TRAVESANOS = ((95.0, 115.0), (200.0, 220.0))
TRAV_N = (-8.0, -8.0 + T)
BR_Y = (BRAZO_Y_IN, BRAZO_Y_IN + T)

def placa_brazo(n, variante):
    f = union(ranura((0, 0), (BR_L, 0), BR_W), ranura((R2_L[0], 0), R2_L, 10), ranura((T1_L[0], 0), T1_L, 10))
    if variante == "A":
        for s0, s1 in TRAVESANOS:
            f = f.difference(rect(s0 + 5, TRAV_N[0], s1 - 5, TRAV_N[1]))
    ag = [(0, 0, 4.4), (BR_L, 0, 4.4), (*T1_L, 3.2), (*R2_L, D_ROSCA), (*CENTRO_L, 3.2)]
    txt = ("con travesaños de madera" if variante == "A" else "sin espaciadores de madera: tubos/arandelas")
    return Pieza(f"BRAZO placa {n} ({variante})", f, ag, cotas_extra=[((0, 0), (BR_L, 0), "a", 18)],
                 nota=f"variante {variante}: {txt}; lleva la orejeta del cazo incorporada")

def travesano(n):
    f = union(rect(0, -BR_Y[0], 20, BR_Y[0]), rect(5, -BR_Y[1], 15, BR_Y[1]))
    return Pieza(f"BRAZO travesaño {n}", f, nota="variante A: une las 2 placas del brazo por debajo")

def anillo_espaciador(n):
    return Pieza(f"ESPACIADOR {n}", disco((0, 0), 5), [(0, 0, 3.2)], circulo=5,
                 nota="variante A: apilados en el M3 del centro del brazo (más arandelas)")


# ---------------------------------------------------------------- 6. CAZO (5 placas + orejas)
# Coordenadas propias: e1 a lo largo del brazo desde la muñeca W, e2 hacia la máquina; y = ancho.
CS, CH, CD = CAZO_S, CAZO_H, CAZO_D
HW = CAZO_ANCHO / 2                 # 30: ancho exterior del cazo como en el 3D
HI = HW - T                         # 24,9: la trasera y el suelo van entre los laterales
TRAS_TABS = ((32.0, 40.0), (46.0, 54.0))
SUELO_TABS = ((8.0, 16.0), (22.0, 30.0))
OREJA_Y0 = max(18.0, BR_Y[1] + 0.4)
OREJA_Y = (OREJA_Y0, OREJA_Y0 + T)  # por fuera de las placas del brazo
OREJA_TAB = (24.0, 30.0)
OREJETA_TAB = (13.5, 20.5)
e1_fin = CS + CH                    # 57
dedos = [-HI + i * (2 * HI) / 5 for i in range(6)]   # 5 dedos en la esquina trasera-suelo

def cazo_trasera():
    f = rect(CS, -HI, e1_fin, HI)
    for k in (1, 3):
        f = f.difference(rect(e1_fin - T, dedos[k], e1_fin + 1, dedos[k + 1]))
    f = union(f, *[rect(a, -HW, b, HW) for a, b in TRAS_TABS])
    for s in (1, -1):
        f = f.difference(rect(OREJA_TAB[0], s * OREJA_Y[0], OREJA_TAB[1], s * (HI + 1)))   # muesca abierta
    f = f.difference(rect(OREJETA_TAB[0], -T / 2, OREJETA_TAB[1], T / 2))
    return Pieza("CAZO trasera", f, nota="muescas para las 2 orejas, ranura de la orejeta; dedos con el suelo")

def cazo_suelo():
    f = rect(0, -HI, CD, HI)
    for k in (0, 2, 4):
        f = f.difference(rect(-1, dedos[k], T, dedos[k + 1]))
    f = union(f, *[rect(a, -HW, b, HW) for a, b in SUELO_TABS], rect(CD, -HW, CD + 1, HW))
    paso = CAZO_ANCHO / DIENTES_N
    for i in range(DIENTES_N):
        y0 = -HW + i * paso + 0.5
        f = union(f, Polygon([(CD + 1, y0), (CD + 1 + DIENTE_L, y0 + (paso - 1) / 2), (CD + 1, y0 + paso - 1)]))
    return Pieza("CAZO suelo", f, nota="5 dientes de 10 mm, como en el 3D")

def cazo_lateral(n):
    f = Polygon(CAZO_LATERAL_L)
    for a, b in TRAS_TABS:
        f = f.difference(rect(a, -1, b, T))
    for a, b in SUELO_TABS:
        f = f.difference(rect(e1_fin - T, a, e1_fin + 1, b))
    return Pieza(f"CAZO lateral {n}", f, nota="boca en 2 rectas como en el 3D; los 2 laterales son iguales (uno se da la vuelta)")

def cazo_oreja(n):
    f = union(Polygon([(-6, -6), (30, -6), (30, 0), (12, 0), (6, 6), (-6, 6)]),
              rect(OREJA_TAB[0], 0, OREJA_TAB[1], T))
    return Pieza(f"CAZO oreja {n}", f, [(0, 0, 4.4)], nota="pasador de la muñeca; por fuera de las placas del brazo")

def cazo_orejeta():
    f = union(Polygon([(-5, -33), (5, -33), (22, -1), (22, 0), (12, 0), (-5, -22)]),
              rect(OREJETA_TAB[0], 0, OREJETA_TAB[1], T))
    return Pieza("CAZO orejeta", f, [(*CAZO_T2_L, 3.2)],
                 nota="punta de la jeringa del cazo; en el centro, entre sus 2 mejillas")


# ---------------------------------------------------------------- 6b. MEJILLAS DE LAS 4 JERINGAS DE 10 ml
def mejilla_jeringa_base(nombre, n):
    A = ANC
    f = rect(A["base_s0"], -A["base_h"], A["base_s1"], A["base_h"])
    q = ((A["aleta_d"] / 2) ** 2 - ANC_BASE_P[0] ** 2) ** 0.5 + 0.2
    f = f.difference(rect(A["s_aleta"] - 0.2, -q, A["s_aleta"] + A["aleta_e"] + 0.2, q))
    for s in (15, 55):                                  # muescas para el hilo que abraza el cuerpo (no caben bridas)
        for sg in (1, -1):
            f = f.difference(rect(s - 2, sg * (A["base_h"] - 1.5), s + 2, sg * (A["base_h"] + 1)))
    return Pieza(f"MEJILLA BASE {nombre} {n}", f, [(0, 0, 3.2)],
                 nota="atrapa la aleta de la jeringa de 10 ml; MEDIR la jeringa antes de cortar")

def mejilla_jeringa_punta(nombre, n):
    A = ANC
    f = rect(-A["punta_atras"], -A["punta_h"], A["punta_delante"], A["punta_h"])
    q = ((A["disco_d"] / 2) ** 2 - ANC_PUNTA_P[0] ** 2) ** 0.5 + 0.2
    f = f.difference(rect(-A["disco_punta"] - A["disco_e"] - 0.2, -q, -A["disco_punta"] + 0.2, q))
    return Pieza(f"MEJILLA PUNTA {nombre} {n}", f, [(0, 0, 3.2)],
                 nota="atrapa el disco del émbolo de la jeringa de 10 ml; MEDIR la jeringa antes de cortar")


# ---------------------------------------------------------------- 7. PANEL DE MANDO (soporte de las 4 maestras)
MAESTRAS = [(f"{n} 20 ml", x, SYR["20ml"]["d_ext"]) for n, x in (("GIRO", 30.0), ("PLUMA", 80.0), ("CODO", 125.0), ("CAZO", 170.0))]
PANEL_L, PANEL_H, PANEL_Z = 200.0, 45.0, 30.0
PANEL_TABS = ((20, 40), (90, 110), (160, 180))
PANEL_Y = {"tope": (10.0, 10.0 + T), "apoyo": (60.0, 60.0 + T)}

def panel_placa(cual):
    f = union(rect(0, 0, PANEL_L, PANEL_H), *[rect(a, -T, b, 0) for a, b in PANEL_TABS])
    for _, x, d in MAESTRAS:
        w = d + 0.6
        f = f.difference(union(rect(x - w / 2, PANEL_Z, x + w / 2, PANEL_H + 1), disco((x, PANEL_Z), w / 2)))
    txt = ("la aleta de cada maestra apoya detrás de esta placa: al empujar no se va" if cual == "tope"
           else "sostiene el cuerpo de las maestras por delante")
    return Pieza(f"PANEL placa {cual}", f, nota=txt)

def panel_base():
    f = rect(0, 0, PANEL_L, 80)
    for y0, y1 in PANEL_Y.values():
        for a, b in PANEL_TABS:
            f = f.difference(rect(a, y0, b, y1))
    return Pieza("PANEL base", f, nota="soporte de las 4 jeringas maestras; atornillar o pegar a una tabla")


# ---------------------------------------------------------------- lista completa
def grupos():
    g = []
    g.append(("CHASIS", [chasis(1), chasis(2)]
              + [soporte(l, c) for l in "ABCD" for c in (1, 2)]
              + [manivela()]))
    g.append(("RUEDAS Y POLEAS", [rueda(l, c) for l in "ABCD" for c in (1, 2, 3)]
              + [polea(l, c) for l in "CD" for c in (1, 2, 3)]))
    g.append(("TORRETA", [torreta(1), torreta(2), mejilla_base(1), mejilla_base(2),
                          horquilla_pluma(1), horquilla_pluma(2)] + contrapeso()))
    g.append(("PLUMA", [lateral_pluma(1), lateral_pluma(2), tira_pluma("tapa"), tira_pluma("fondo"),
                        orejeta_codo(1), orejeta_codo(2), orejeta_jeringa_pluma()]))
    g.append(("BRAZO · VARIANTE A (con travesaños y espaciadores de madera)",
              [placa_brazo(1, "A"), placa_brazo(2, "A"), travesano(1), travesano(2)]
              + [anillo_espaciador(i) for i in range(1, 6)]))
    g.append(("BRAZO · VARIANTE B (sin espaciadores de madera)", [placa_brazo(1, "B"), placa_brazo(2, "B")]))
    g.append(("CAZO", [cazo_trasera(), cazo_suelo(), cazo_lateral(1), cazo_lateral(2),
                       cazo_oreja(1), cazo_oreja(2), cazo_orejeta()]))
    g.append(("JERINGAS DE 10 ml (mejillas)",
              [f(j, i) for j in ("CODO", "CAZO", "GIRO", "PLUMA")
               for f in (mejilla_jeringa_base, mejilla_jeringa_punta) for i in (1, 2)]))
    g.append(("PANEL DE MANDO (maestras)", [panel_base(), panel_placa("tope"), panel_placa("apoyo")]))
    return g


# ---------------------------------------------------------------- dibujo en CadCraft
def r(v):
    return round(v, 3)

def anillo_pts(ring):
    pts = [(r(x), r(y)) for x, y in ring.coords[:-1]]
    return [list(p) for p in pts]

def dibujar(grupos_, ancho_max=1000.0, hueco=34.0):
    corte, marcas, textos, cotas = [], [], [], []
    y_cursor = 0.0
    textos.append(("text", {"at": [0, 40], "height": 10, "justify": "BL",
                            "text": "EXCAVADORA NEUMÁTICA · DESPIECE PARA LÁSER · chapa de madera 5,1 mm"}))
    textos.append(("text", {"at": [0, 26], "height": 5, "justify": "BL",
                            "text": "Capa CORTE = lo único que se corta. MARCAS, TEXTOS y COTAS son solo para el plano. Notas: cad/cadcraft/DESPIECE.md"}))
    vistos = set()
    for titulo, piezas in grupos_:
        y_cursor -= 30
        textos.append(("text", {"at": [0, y_cursor], "height": 8, "justify": "BL", "text": titulo}))
        y_cursor -= 22
        x_cursor, fila_alto = 0.0, 0.0
        fila = []
        for p in piezas:
            p.comprobar()
            minx, miny, maxx, maxy = p.forma.bounds
            w, h = maxx - minx, maxy - miny
            if x_cursor > 0 and x_cursor + max(w + 14, 78.0) > ancho_max:
                y_cursor -= fila_alto + 52
                x_cursor, fila_alto = 0.0, 0.0
            celda = max(w + 14, 78.0)          # sitio mínimo para que los textos no se pisen
            dx, dy = x_cursor + (celda - w) / 2 + 7 - minx, y_cursor - maxy
            fila_alto = max(fila_alto, h)
            x_cursor += celda + hueco
            forma = affinity.translate(p.forma, dx, dy)
            ag = [(x + dx, y + dy, d) for x, y, d in p.agujeros]
            bx0, by0, bx1, by1 = forma.bounds
            # contorno y ranuras
            if p.circulo:
                corte.append(("circle", {"center": [r(dx), r(dy)], "radius": p.circulo}))
            else:
                corte.append(("pline", {"vertices": anillo_pts(forma.exterior), "closed": True}))
            for i in forma.interiors:
                corte.append(("pline", {"vertices": anillo_pts(i), "closed": True}))
            for x, y, d in ag:
                corte.append(("circle", {"center": [r(x), r(y)], "diameter": d}))
                m = d / 2 + 1.5
                marcas.append(("line", {"points": [[r(x - m), r(y)], [r(x + m), r(y)]]}))
                marcas.append(("line", {"points": [[r(x), r(y - m)], [r(x), r(y + m)]]}))
            # textos
            cx = (bx0 + bx1) / 2
            textos.append(("text", {"at": [r(cx), r(by0 - 16)], "height": 3.5, "justify": "TC", "text": p.nombre}))
            textos.append(("mtext", {"at": [r(cx), r(by0 - 21)], "height": 2.2, "width": max(bx1 - bx0 + 10, 74.0),
                                     "justify": "TC", "align": "center", "text": p.nota}))
            # cotas: solo en la primera de las piezas iguales
            clave = (round(forma.area, 1), round(bx1 - bx0, 2), round(by1 - by0, 2), len(ag))
            if clave in vistos:
                continue
            vistos.add(clave)
            extra = {"text": p.texto_ancho} if p.texto_ancho else {}
            if bx1 - bx0 > 6:
                cotas.append(("dimlinear", {"p1": [r(bx0), r(by0)], "p2": [r(bx1), r(by0)], "at": [r(cx), r(by0 - 6)], **extra}))
            if by1 - by0 > 6:
                cotas.append(("dimlinear", {"p1": [r(bx0), r(by0)], "p2": [r(bx0), r(by1)], "at": [r(bx0 - 6), r((by0 + by1) / 2)], **extra}))
            for d in sorted({d for _, _, d in ag}):
                x, y, _ = next(a for a in ag if a[2] == d)
                cotas.append(("dimdiameter", {"center": [r(x), r(y)], "point": [r(x + d / 2 * 0.7071), r(y + d / 2 * 0.7071)]}))
            for p1, p2, modo, off in p.cotas_extra:
                q1, q2 = (p1[0] + dx, p1[1] + dy), (p2[0] + dx, p2[1] + dy)
                cotas.append(("dimaligned", {"p1": [r(q1[0]), r(q1[1])], "p2": [r(q2[0]), r(q2[1])],
                                             "at": [r((q1[0] + q2[0]) / 2), r((q1[1] + q2[1]) / 2 + off)]}))
        y_cursor -= fila_alto + 52
    return corte, marcas, textos, cotas


def main():
    g = grupos()
    corte, marcas, textos, cotas = dibujar(g)
    cmds = [("layer.new", {"name": "CORTE", "color": "red", "current": False}),
            ("layer.new", {"name": "MARCAS", "color": "green"}),
            ("layer.new", {"name": "TEXTOS", "color": "yellow"}),
            ("layer.new", {"name": "COTAS", "color": "cyan"}),
            ("dimstyle", {"name": "Taller", "current": True, "DIMTXT": 2.5, "DIMASZ": 1.5, "DIMEXO": 1,
                          "DIMEXE": 1, "DIMDEC": 1, "DIMDSEP": ",", "DIMGAP": 0.6})]
    for capa, lista in (("CORTE", corte), ("MARCAS", marcas), ("TEXTOS", textos), ("COTAS", cotas)):
        cmds.append(("layer.current", {"name": capa}))
        cmds += lista
    cmds += [("layer.current", {"name": "0"}), ("zoom", {"mode": "extents"})]
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    args = [CLI, "run", "--metric"]
    for cid, prm in cmds:
        args += ["--cmd", f"{cid} {json.dumps(prm, ensure_ascii=False)}"]
    args += ["--save", os.path.abspath(SALIDA)]
    res = subprocess.run(args, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout[-2000:], res.stderr[-2000:])
        sys.exit(1)
    n = sum(len(ps) for _, ps in g)
    print(f"{n} piezas, {len(corte)} trazos de corte, {len(cotas)} cotas -> {os.path.abspath(SALIDA)}")
    for titulo, ps in g:
        print(f"  {titulo}: {len(ps)} piezas")


if __name__ == "__main__":
    main()
