"""Genera los lotes de comandos SolidCraft (cad/*.json) desde geometria.py.

Plano XZ de SolidCraft: x de boceto = X, y de boceto = -Z, normal +Y (offset = y).
"""
import json, os
from math import cos, sin, radians
from geometria import *

OUT = os.path.join(os.path.dirname(__file__), "..", "cad")
os.makedirs(OUT, exist_ok=True)

def r(v): return round(v, 3)
def xz(p): return [r(p[0]), r(-p[1])]          # punto mundo (x,z) -> boceto XZ
def c(cmd, **params): return {"command": cmd, "params": params}

def box(name, center, size):
    return c("solid.box", center=[r(v) for v in center], length=size[0], width=size[1],
             height=size[2], operation="new", body_name=name, name=name)

def cyl(name, base, d, h, axis=(0, 0, 1), op="new", targets=None):
    p = dict(diameter=d, height=r(h), base=[r(v) for v in base], axis=[r(v) for v in axis],
             operation=op, name=name)
    if op == "new": p["body_name"] = name
    if targets: p["targets"] = targets
    return c("solid.cylinder", **p)

def ycyl(name, x, z, y0, y1, d, **kw):          # cilindro a lo largo de Y en (x, z)
    return cyl(name, (x, y0, z), d, y1 - y0, (0, 1, 0), **kw)

def slot_xz(name, p0, p1, width, y0, thick, extra=None):
    """Pletina con extremos redondos de p0 a p1 (mundo XZ), de y0 a y0+thick."""
    steps = [c("sketch.create", plane="XZ", offset=r(y0), name=name + "_Boceto"),
             c("sketch.slot.center_to_center", p0=xz(p0), p1=xz(p1), width=width),
             c("sketch.finish")]
    steps.append(c("solid.extrude", distance=thick, operation="new", body_name=name, name=name))
    for i, (yy, nm) in enumerate(extra or []):   # mismas pletinas desplazadas
        steps.append(c("solid.extrude", sketch=name + "_Boceto", distance=thick, start_offset=r(yy - y0),
                       operation="new", body_name=nm, name=nm))
    return steps

def poly_xz(name, pts, y0, thick, extra=None):
    steps = [c("sketch.create", plane="XZ", offset=r(y0), name=name + "_Boceto"),
             c("sketch.line", points=[xz(p) for p in pts], closed=True),
             c("sketch.finish"),
             c("solid.extrude", distance=thick, operation="new", body_name=name, name=name)]
    for yy, nm in extra or []:
        steps.append(c("solid.extrude", sketch=name + "_Boceto", distance=thick, start_offset=r(yy - y0),
                       operation="new", body_name=nm, name=nm))
    return steps

# ------------------------------------------------------------------ 1. CHASIS + RUEDAS
chasis = [
    box("Chasis_Placa", (0, 0, CH_Z0 + CH_T / 2), (CH_L, CH_W, CH_T)),
    cyl("Agujero_Eje_Giro", (0, 0, CH_Z0 - 1), 6.5, CH_T + 2, op="cut", targets=["Chasis_Placa"]),
]
for nm, x, y in (("Soporte_A", EJE_X, 75), ("Soporte_B", EJE_X, -75),
                 ("Soporte_C", -EJE_X, 75), ("Soporte_D", -EJE_X, -75)):
    chasis.append(box(nm, (x, y, (EJE_Z - 10 + CH_Z0) / 2), (24, 10, CH_Z0 - (EJE_Z - 10))))
chasis += [
    ycyl("Agujero_Eje_Del", EJE_X, EJE_Z, -90, 90, 4.4, op="cut", targets=["Soporte_A", "Soporte_B"]),
    ycyl("Agujero_Eje_Tras", -EJE_X, EJE_Z, -90, 90, 4.4, op="cut", targets=["Soporte_C", "Soporte_D"]),
    ycyl("Eje_Delantero", EJE_X, EJE_Z, -97, 97, 4),
]
y_r0 = RUEDA_Y - RUEDA_ANCHO / 2
for nm, x, sgn in (("Rueda_A", EJE_X, 1), ("Rueda_B", EJE_X, -1), ("Rueda_C", -EJE_X, 1), ("Rueda_D", -EJE_X, -1)):
    y0 = y_r0 if sgn > 0 else -(y_r0 + RUEDA_ANCHO)
    chasis.append(ycyl(nm, x, EJE_Z, y0, y0 + RUEDA_ANCHO, 2 * RUEDA_R))
    chasis.append(c("solid.fillet", edges=[[x, y0, EJE_Z + RUEDA_R], [x, y0 + RUEDA_ANCHO, EJE_Z + RUEDA_R]],
                    radius=3, body=nm, name=nm + "_Redondeo"))
# Ejes traseros independientes (tracción C y D) con polea para la transmisión
chasis += [
    ycyl("Eje_C", -EJE_X, EJE_Z, 62, 97, 4), ycyl("Eje_D", -EJE_X, EJE_Z, -97, -62, 4),
    ycyl("Polea_C", -EJE_X, EJE_Z, 62, 66, 22), ycyl("Polea_D", -EJE_X, EJE_Z, -66, -62, 22),
]
# Horquilla de la jeringa de giro (bajo el chasis)
gx, gy = GIRO_RAIZ
for nm, dy in (("Horquilla_Giro_1", 9.5), ("Horquilla_Giro_2", -9.5)):
    chasis.append(box(nm, (gx, gy + dy, (SYR_GIRO_Z - 6 + CH_Z0) / 2), (10, 3, CH_Z0 - SYR_GIRO_Z + 6)))
chasis.append(ycyl("Pasador_Giro_Raiz", gx, SYR_GIRO_Z, gy - 12, gy + 12, 3))

# ------------------------------------------------------------------ 2. TORRETA + PLUMA
mx, mz = MANIVELA_R, SYR_GIRO_Z
torreta = [
    cyl("Rodamiento", (0, 0, CH_TOP), ROD_D, ROD_T),
    cyl("Torreta_Disco", (0, 0, TOR_Z0), TOR_D, TOR_T),
    cyl("Eje_Giro", (0, 0, SYR_GIRO_Z - 5), 6, TOR_TOP + 4 - (SYR_GIRO_Z - 5)),
    c("sketch.create", plane="XY", offset=CH_Z0 - 6, name="Manivela_Boceto"),
    c("sketch.slot.center_to_center", p0=[0, 0], p1=[0, MANIVELA_R], width=12),
    c("sketch.finish"),
    c("solid.extrude", distance=4, operation="new", body_name="Manivela_Giro", name="Manivela_Giro"),
    cyl("Pasador_Manivela", (0, MANIVELA_R, SYR_GIRO_Z - 5), 3, CH_Z0 - 2 - (SYR_GIRO_Z - 5)),
    box("Contrapeso", (-50, 0, TOR_TOP + 12.5), (50, 100, 25)),
    box("Base_Pluma", (B0[0], 0, TOR_TOP + 8), (50, 34, 16)),
]
torreta += slot_xz("Pluma", B0, E, PLUMA_ANCHO, -PLUMA_GROSOR / 2, PLUMA_GROSOR)
# Orejetas en la pluma para la raíz de la jeringa del codo (a ambos lados de la jeringa)
torreta += slot_xz("Orejeta_Codo_I", CODO_BASE, R1, 12, 9, 3, extra=[(-12, "Orejeta_Codo_D")])
torreta.append(ycyl("Pasador_Codo_Raiz", R1[0], R1[1], -13, 13, 3))

# ------------------------------------------------------------------ 3. BRAZO
yo = BRAZO_Y_IN
brazo = slot_xz("Brazo_Placa_D", E, W, BRAZO_ANCHO, -(yo + BRAZO_T), BRAZO_T, extra=[(yo, "Brazo_Placa_I")])
brazo += slot_xz("Orejeta_Cazo_D", CAZO_BASE, R2, 10, -(yo + BRAZO_T), BRAZO_T, extra=[(yo, "Orejeta_Cazo_I")])
lim = yo + BRAZO_T
brazo += [
    ycyl("Pasador_Codo", E[0], E[1], -lim - 2, lim + 2, 4),
    ycyl("Espaciador_Codo", T1[0], T1[1], -lim, lim, 5),
    ycyl("Espaciador_Cazo", R2[0], R2[1], -lim, lim, 5),
    ycyl("Espaciador_Centro", *P(E, (230, a)), -lim, lim, 6),
    ycyl("Pasador_Muneca", W[0], W[1], -lim - 2, lim + 2, 4),
]

# ------------------------------------------------------------------ 4. CAZO
def arco(rad, a0, a1, n=24):
    return [(CAZO_C[0] + rad * cos(radians(a0 + (a1 - a0) * i / n)),
             CAZO_C[1] + rad * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
ro, ri = CAZO_R + CAZO_E / 2, CAZO_R - CAZO_E / 2
casco = arco(ro, CAZO_A0, CAZO_A1) + arco(ri, CAZO_A1, CAZO_A0)
lateral = arco(ro, CAZO_A0, CAZO_A1)
hw = CAZO_ANCHO / 2
cazo = poly_xz("Cazo_Casco", casco, -(hw - 2), CAZO_ANCHO - 4)
cazo += poly_xz("Cazo_Lateral_D", lateral, -hw, 2, extra=[(hw - 2, "Cazo_Lateral_I")])
cazo += slot_xz("Cazo_Orejeta", W, T2, 10, -2, 4)
cazo += [ycyl("Cazo_Buje", W[0], W[1], -hw, hw, 10)]
# Dientes: tres puntas en el labio del cazo
lab = (CAZO_C[0] + ro * cos(radians(CAZO_A1)), CAZO_C[1] + ro * sin(radians(CAZO_A1)))
for i, yy in enumerate((-8, 0, 8)):
    cazo.append(cyl(f"Diente_{i+1}", (lab[0] - 1, yy, lab[1] - 1), 4, 10,
                    (cos(radians(CAZO_A1 + 90)), 0, sin(radians(CAZO_A1 + 90)))))

# ------------------------------------------------------------------ 5. JERINGUILLAS (esclavas)
def jeringa(nombre, raiz3, punta3, tipo):
    s = SYR[tipo]
    d = [punta3[i] - raiz3[i] for i in range(3)]
    L = sum(v * v for v in d) ** 0.5
    u3 = [v / L for v in d]
    at = lambda base, k: [base[i] + k * u3[i] for i in range(3)]
    return [
        cyl(f"{nombre}_Cuerpo", at(raiz3, 3), s["d_ext"], s["cuerpo"], u3),
        cyl(f"{nombre}_Boquilla", at(raiz3, -3), 6, 6, u3),
        cyl(f"{nombre}_Aleta", at(raiz3, 3 + s["cuerpo"]), s["d_ext"] + 10, 2, u3),
        cyl(f"{nombre}_Vastago", at(punta3, -s["vastago"]), 7, s["vastago"] - 4, u3),
        cyl(f"{nombre}_Pulsador", at(punta3, -6), s["d_ext"] - 2, 3, u3),
        cyl(f"{nombre}_Ojal", at(punta3, -3), 6, 6, u3),
    ]

def w3(p): return (p[0], 0.0, p[1])
jeringas = (jeringa("J_Codo", w3(R1), w3(T1), "10ml")
            + jeringa("J_Cazo", w3(R2), w3(T2), "10ml")
            + jeringa("J_Giro", (GIRO_RAIZ[0], GIRO_RAIZ[1], SYR_GIRO_Z),
                      (GIRO_PIN0[0], GIRO_PIN0[1], SYR_GIRO_Z), "5ml"))

for nombre, pasos in (("1_chasis", chasis), ("2_torreta_pluma", torreta), ("3_brazo", brazo),
                      ("4_cazo", cazo), ("5_jeringas", jeringas)):
    with open(os.path.join(OUT, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump({"commands": pasos}, f, indent=1)
    print(nombre, len(pasos), "pasos")
