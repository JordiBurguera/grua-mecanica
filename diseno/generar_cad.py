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
# Raíz de la jeringa de giro: M3 vertical por el chasis y la mejilla de arriba (sin horquillas)
gx, gy = GIRO_RAIZ
chasis += [
    cyl("Agujero_Giro_Raiz", (gx, gy, CH_Z0 - 1), 3.2, CH_T + 2, op="cut", targets=["Chasis_Placa"]),
    cyl("Pasador_Giro_Raiz", (gx, gy, SYR_GIRO_Z + ANC_BASE_P[0] - 2), 3, CH_TOP + 3 - (SYR_GIRO_Z + ANC_BASE_P[0] - 2)),
]

# ------------------------------------------------------------------ 2. TORRETA + PLUMA
MAN_T = ANC["t"]
MAN_Z0 = SYR_GIRO_Z - MAN_T / 2                         # la manivela va entre las 2 mejillas de la punta
torreta = [
    cyl("Rodamiento", (0, 0, CH_TOP), ROD_D, ROD_T),
    cyl("Torreta_Disco", (0, 0, TOR_Z0), TOR_D, TOR_T),
    cyl("Eje_Giro", (0, 0, MAN_Z0 - 2), 6, TOR_TOP + 4 - (MAN_Z0 - 2)),
    c("sketch.create", plane="XY", offset=r(MAN_Z0), name="Manivela_Boceto"),
    c("sketch.slot.center_to_center", p0=[0, 0], p1=list(MANIVELA_CODO), width=MANIVELA_ANCHO),
    c("sketch.finish"),
    c("solid.extrude", distance=MAN_T, operation="new", body_name="Manivela_Giro", name="Manivela_Giro"),
    c("sketch.create", plane="XY", offset=r(MAN_Z0), name="Manivela_Boceto_2"),
    c("sketch.slot.center_to_center", p0=list(MANIVELA_CODO), p1=[0, MANIVELA_R], width=MANIVELA_ANCHO),
    c("sketch.finish"),
    c("solid.extrude", distance=MAN_T, operation="join", targets=["Manivela_Giro"], name="Manivela_Giro_2"),
    cyl("Pasador_Manivela", (0, MANIVELA_R, SYR_GIRO_Z - ANC_PUNTA_P[1] - 1), 3, 2 * ANC_PUNTA_P[1] + 2),
    box("Contrapeso", (-50, 0, TOR_TOP + 12.5), (50, 100, 25)),
    box("Base_Pluma", (B0[0], 0, TOR_TOP + 8), (50, 34, 16)),
]
torreta += slot_xz("Pluma", B0, E, PLUMA_ANCHO, -PLUMA_GROSOR / 2, PLUMA_GROSOR)
# Orejetas de la raíz del codo: por fuera de la pluma (|y| 14..19,1), sujetas con 2 tornillos
def orejeta_codo_pts():
    return [P(B0, (CODO_S + ds, u), (n, n_up)) for ds, n in OREJETA_CODO_L]
torreta += poly_xz("Orejeta_Codo_I", orejeta_codo_pts(), OREJ_Y0, ANC["t"], extra=[(-(OREJ_Y0 + ANC["t"]), "Orejeta_Codo_D")])
torreta.append(ycyl("Pasador_Codo_Raiz", R1[0], R1[1], -OREJ_Y0 - ANC["t"] - 1, -ANC_BASE_P[0] + 2, 3))
torreta.append(ycyl("Pasador_Codo_Raiz_2", R1[0], R1[1], ANC_BASE_P[0] - 2, OREJ_Y0 + ANC["t"] + 1, 3))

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
]
# Horquillas de la raíz de la jeringa de la pluma: detrás, sobre la torreta, atravesando el fondo del contrapeso
for nm, y0 in (("Horquilla_Pluma_1", OREJ_Y0), ("Horquilla_Pluma_2", -(OREJ_Y0 + ANC["t"]))):
    pts = [(HPLUMA_X[0], TOR_TOP), (HPLUMA_X[1], TOR_TOP), (R0[0] + 7, R0[1]), (R0[0] + 5, R0[1] + 6),
           (R0[0] - 5, R0[1] + 6), (R0[0] - 6, R0[1])]
    torreta += poly_xz(nm, pts, y0, ANC["t"])
    torreta += poly_xz(nm + "_Hueco", pts, y0, ANC["t"])
    torreta.append(c("solid.combine", target="Contrapeso", tools=[nm + "_Hueco"], operation="cut", name=nm + "_Corte"))
torreta.append(ycyl("Pasador_Pluma_Raiz", R0[0], R0[1], -OREJ_Y0 - ANC["t"] - 1, -ANC_BASE_P[0] + 2, 3))
torreta.append(ycyl("Pasador_Pluma_Raiz_2", R0[0], R0[1], ANC_BASE_P[0] - 2, OREJ_Y0 + ANC["t"] + 1, 3))
# Orejeta central encima de la pluma para la punta de la jeringa (entre las 2 mejillas de la punta)
pl = lambda ds, n: P(B0, (PIE_S + ds, u), (n, n_up))
torreta += poly_xz("Orejeta_Pluma", [pl(ds, n) for ds, n in OREJETA_PLUMA_L], -ANC["t"] / 2, ANC["t"])
torreta.append(ycyl("Pasador_Pluma_Punta", T0[0], T0[1], -ANC_PUNTA_P[1] - 1, ANC_PUNTA_P[1] + 1, 3))

torreta.append(ycyl("Pasador_Goma_Torreta", GOMA_T[0], GOMA_T[1], -GOMA_Y[0], GOMA_Y[0], 3))
torreta.append(ycyl("Pasador_Goma_Pluma", GOMA_P[0], GOMA_P[1], -GOMA_Y[1], GOMA_Y[1], 3))

# ------------------------------------------------------------------ 3. BRAZO
yo = BRAZO_Y_IN
brazo = slot_xz("Brazo_Placa_D", E, W, BRAZO_ANCHO, -(yo + BRAZO_T), BRAZO_T, extra=[(yo, "Brazo_Placa_I")])
R2_S = BRAZO_R2[0]
brazo += slot_xz("Orejeta_Cazo_D", P(E, (R2_S, a)), R2, 10, -(yo + BRAZO_T), BRAZO_T, extra=[(yo, "Orejeta_Cazo_I")])
lim = yo + BRAZO_T
brazo += [
    ycyl("Pasador_Codo", E[0], E[1], -lim - 2, lim + 2, 4),
    ycyl("Espaciador_Codo", T1[0], T1[1], -lim, lim, 3),
    ycyl("Espaciador_Cazo", R2[0], R2[1], -lim, -ANC_BASE_P[0] + 2, 3),
    ycyl("Espaciador_Cazo_2", R2[0], R2[1], ANC_BASE_P[0] - 2, lim, 3),
    ycyl("Espaciador_Centro", *P(E, (BRAZO_CENTRO[0], a), (BRAZO_CENTRO[1], a_up)), -lim, lim, 6),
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
cazo += poly_xz("Cazo_Orejeta", [LC(*q) for q in CAZO_OREJETA_L], -ANC["t"] / 2, ANC["t"])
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

# ------------------------------------------------------------------ 5. JERINGUILLAS (10 ml) Y SUS MEJILLAS
def jeringa(nombre, raiz3, punta3, p):
    """p = eje de los pasadores (Y en el plano XZ, Z en el giro). Devuelve los pasos."""
    s = SYR["10ml"]
    d = [punta3[i] - raiz3[i] for i in range(3)]
    L = sum(v * v for v in d) ** 0.5
    u3 = [v / L for v in d]
    q3 = [p[1] * u3[2] - p[2] * u3[1], p[2] * u3[0] - p[0] * u3[2], p[0] * u3[1] - p[1] * u3[0]]
    at = lambda k: [raiz3[i] + k * u3[i] for i in range(3)]
    A = ANC
    s_disco = L - A["disco_punta"]
    pasos = [
        cyl(f"{nombre}_Cuerpo", at(A["s_cuerpo"]), s["d_ext"], A["s_aleta"] - A["s_cuerpo"], u3),
        cyl(f"{nombre}_Boquilla", at(A["s_cuerpo"] - 8), 6, 8, u3),
        cyl(f"{nombre}_Aleta", at(A["s_aleta"]), A["aleta_d"], A["aleta_e"], u3),
        cyl(f"{nombre}_Vastago", at(A["s_aleta"] + A["aleta_e"]), A["d_vastago"], s_disco - A["disco_e"] - A["s_aleta"] - A["aleta_e"], u3),
        cyl(f"{nombre}_Pulsador", at(s_disco - A["disco_e"]), A["disco_d"], A["disco_e"], u3),
    ]
    def placa(nm, s0, s1, h, p0, p1, extra):
        """Pletina normal a p, de |p| = p0..p1 (p0 < p1 con signo)."""
        o = [raiz3[i] + p0 * p[i] for i in range(3)]
        plano = {"origin": [r(v) for v in o], "x_dir": [round(v, 6) for v in u3], "y_dir": [round(v, 6) for v in q3]}
        n = [u3[1] * q3[2] - u3[2] * q3[1], u3[2] * q3[0] - u3[0] * q3[2], u3[0] * q3[1] - u3[1] * q3[0]]
        signo = 1 if sum(n[i] * p[i] for i in range(3)) > 0 else -1
        out = [c("sketch.create", plane=plano, name=nm + "_Boceto"),
               c("sketch.line", points=[[r(s0), -h], [r(s1), -h], [r(s1), h], [r(s0), h]], closed=True),
               c("sketch.finish"),
               c("solid.extrude", distance=r(signo * (p1 - p0)), operation="new", body_name=nm, name=nm)]
        for k, (tipo, args) in enumerate(extra):
            h_nm = f"{nm}_Hueco{k}"
            if tipo == "ventana":
                x0, x1, q = args
                out += [c("sketch.create", plane=plano, name=h_nm + "_Boceto"),
                        c("sketch.line", points=[[r(x0), -q], [r(x1), -q], [r(x1), q], [r(x0), q]], closed=True),
                        c("sketch.finish"),
                        c("solid.extrude", distance=r(signo * (p1 - p0)), operation="cut", targets=[nm], name=h_nm)]
            else:                                   # agujero del pasador, en s = args
                base = [raiz3[i] + args * u3[i] + (min(p0, p1) - 1) * p[i] for i in range(3)]
                out.append(cyl(h_nm, base, 3.2, abs(p1 - p0) + 2, p, op="cut", targets=[nm]))
        return out
    q_al = ((A["aleta_d"] / 2) ** 2 - ANC_BASE_P[0] ** 2) ** 0.5 + 0.2
    q_di = ((A["disco_d"] / 2) ** 2 - ANC_PUNTA_P[0] ** 2) ** 0.5 + 0.2
    base_extra = [("ventana", (A["s_aleta"] - 0.2, A["s_aleta"] + A["aleta_e"] + 0.2, r(q_al))), ("agujero", 0.0)]
    punta_extra = [("ventana", (s_disco - A["disco_e"] - 0.2, s_disco + 0.2, r(q_di))), ("agujero", L)]
    for i, sg in ((1, 1), (2, -1)):
        pasos += placa(f"{nombre}_Mejilla_Base_{i}", A["base_s0"], A["base_s1"], A["base_h"],
                       sg * ANC_BASE_P[0], sg * ANC_BASE_P[1], base_extra)
        pasos += placa(f"{nombre}_Mejilla_Punta_{i}", L - A["punta_atras"], L + A["punta_delante"], A["punta_h"],
                       sg * ANC_PUNTA_P[0], sg * ANC_PUNTA_P[1], punta_extra)
    return pasos

def w3(p): return (p[0], 0.0, p[1])
Y3, Z3 = (0, 1, 0), (0, 0, 1)
jeringas = (jeringa("J_Codo", w3(R1), w3(T1), Y3)
            + jeringa("J_Cazo", w3(R2), w3(T2), Y3)
            + jeringa("J_Giro", (GIRO_RAIZ[0], GIRO_RAIZ[1], SYR_GIRO_Z),
                      (GIRO_PIN0[0], GIRO_PIN0[1], SYR_GIRO_Z), Z3)
            + jeringa("J_Pluma", w3(R0), w3(T0), Y3))

for nombre, pasos in (("1_chasis", chasis), ("2_torreta_pluma", torreta), ("3_brazo", brazo),
                      ("4_cazo", cazo), ("5_jeringas", jeringas)):
    with open(os.path.join(OUT, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump({"commands": pasos}, f, indent=1)
    print(nombre, len(pasos), "pasos")
