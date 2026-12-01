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

# Pluma móvil: pasador en el pie, base convertida en horquilla y pie recortado a una lengüeta
# para que no roce el disco al subir y bajar (gira -10,5°..+20,5° alrededor de B0).
def anillo_xz(c0, r_in, r_out, a0, a1, n=24):
    ang = [radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return ([(c0[0] + r_out * cos(t), c0[1] + r_out * sin(t)) for t in ang]
            + [(c0[0] + r_in * cos(t), c0[1] + r_in * sin(t)) for t in reversed(ang)])

torreta += [
    box("Ranura_Base_Pluma", (B0[0], 0, TOR_TOP + 9), (52, 25, 16)),
    c("solid.combine", target="Base_Pluma", tools=["Ranura_Base_Pluma"], operation="cut", name="Ranura_Base_Pluma_Corte"),
    c("sketch.create", plane="XZ", offset=-13, name="Pie_Pluma_Recorte_Boceto"),
    c("sketch.line", points=[xz(p) for p in anillo_xz(B0, PIE_R_BOSS, 17, 160, 380)], closed=True),
    c("sketch.finish"),
    c("solid.extrude", distance=26, operation="cut", targets=["Pluma"], name="Pie_Pluma_Recorte"),
    ycyl("Pasador_Pluma", B0[0], B0[1], -19, 19, 4),
    # Horquilla de la raíz de la jeringa de la pluma, en el frente de la torreta, y muesca en el disco
    box("Muesca_Disco", (R0[0] + 1, 0, TOR_Z0 + 4.5), (20, 16, 11)),
    c("solid.combine", target="Torreta_Disco", tools=["Muesca_Disco"], operation="cut", name="Muesca_Disco_Corte"),
]
for nm, yy in (("Horquilla_Pluma_1", 9.5), ("Horquilla_Pluma_2", -9.5)):
    torreta.append(box(nm, (R0[0] - 1, yy, TOR_Z0 + 4), (20, 3, 10)))
torreta.append(ycyl("Pasador_Pluma_Raiz", R0[0], R0[1], -12, 12, 3))
# Orejetas bajo la pluma para la punta de la jeringa
torreta += slot_xz("Orejeta_Pluma_I", PIE_BASE, T0, 10, 8, 3, extra=[(-11, "Orejeta_Pluma_D")])
torreta.append(ycyl("Pasador_Pluma_Punta", T0[0], T0[1], -12, 12, 3))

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
    ycyl("Pasador_Muneca", W[0], W[1], -(CAZO_Y_OREJA + 4), CAZO_Y_OREJA + 4, 4),   # pasa por las orejas del cazo
]

# ------------------------------------------------------------------ 4. CAZO (solo placas planas)
hw = CAZO_ANCHO / 2
rect = lambda e1a, e1b, e2a, e2b: [LC(e1a, e2a), LC(e1b, e2a), LC(e1b, e2b), LC(e1a, e2b)]
Sx, Hx, Dx, Ex = CAZO_S, CAZO_H, CAZO_D, CAZO_E
cazo = poly_xz("Cazo_Trasera", rect(Sx, Sx + Hx, 0, Ex), -hw, CAZO_ANCHO)
cazo += poly_xz("Cazo_Suelo", rect(Sx + Hx - Ex, Sx + Hx, 0, Dx), -hw, CAZO_ANCHO)
cazo += poly_xz("Cazo_Lateral_D", CAZO_LATERAL, -hw, Ex, extra=[(hw - Ex, "Cazo_Lateral_I")])
oreja = [LC(*q) for q in CAZO_OREJA_L]
cazo += poly_xz("Cazo_Oreja_D", oreja, -(CAZO_Y_OREJA + 3), 3, extra=[(CAZO_Y_OREJA, "Cazo_Oreja_I")])
cazo += poly_xz("Cazo_Orejeta", [LC(*q) for q in CAZO_OREJETA_L], -2, 4)
# Dientes: triángulos dibujados en el plano del suelo (x del boceto = hacia la boca, y = Y) y unidos al suelo
o3 = LC(Sx + Hx - Ex, 0)
paso = CAZO_ANCHO / DIENTES_N
cazo.append(c("sketch.create", plane={"origin": [r(o3[0]), 0, r(o3[1])], "x_dir": [r(a_dn[0]), 0, r(a_dn[1])],
                                      "y_dir": [0, 1, 0]}, name="Cazo_Dientes_Boceto"))
for i in range(DIENTES_N):
    y0 = -hw + i * paso + 0.5
    cazo.append(c("sketch.line", points=[[Dx - 1, r(y0)], [Dx + DIENTE_L, r(y0 + (paso - 1) / 2)],
                                         [Dx - 1, r(y0 + paso - 1)]], closed=True))
cazo += [c("sketch.finish"),
         c("solid.extrude", distance=Ex, operation="join", targets=["Cazo_Suelo"], name="Cazo_Dientes")]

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
                      (GIRO_PIN0[0], GIRO_PIN0[1], SYR_GIRO_Z), "5ml")
            + jeringa("J_Pluma", w3(R0), w3(T0), "5ml"))

for nombre, pasos in (("1_chasis", chasis), ("2_torreta_pluma", torreta), ("3_brazo", brazo),
                      ("4_cazo", cazo), ("5_jeringas", jeringas)):
    with open(os.path.join(OUT, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump({"commands": pasos}, f, indent=1)
    print(nombre, len(pasos), "pasos")
