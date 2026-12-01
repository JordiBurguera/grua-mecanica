"""Geometría única de la excavadora (mm, grados).

Sistema de ejes (igual que SolidCraft):
  X = hacia delante (hacia el cazo), Y = izquierda, Z = arriba. Suelo en z = 0.
Las articulaciones del brazo trabajan en el plano XZ (y = 0).
Todo lo demás (física, CAD) importa los números de aquí.
"""
from math import cos, sin, radians, hypot, degrees, atan2

# ---------- Jeringuillas (medidas típicas; MEDID LAS VUESTRAS) ----------
# pin_cerrada: distancia de pasador a pasador con el émbolo dentro del todo
SYR = {
    "5ml":  dict(d_int=12.5, d_ext=14.5, carrera=40, pin_cerrada=78, cuerpo=58, vastago=73),
    "10ml": dict(d_int=14.5, d_ext=17.0, carrera=55, pin_cerrada=95, cuerpo=70, vastago=90),
    "20ml": dict(d_int=19.5, d_ext=22.0, carrera=60, pin_cerrada=110, cuerpo=80, vastago=105),
    "60ml": dict(d_int=26.7, d_ext=30.0, carrera=95, pin_cerrada=150, cuerpo=110, vastago=140),
}
for s in SYR.values():
    s["pin_abierta"] = s["pin_cerrada"] + s["carrera"]

# ---------- Chasis y ruedas ----------
CH_L, CH_W, CH_T, CH_Z0 = 300.0, 160.0, 9.0, 40.0      # placa 300x160x9, cara inferior z=40
CH_TOP = CH_Z0 + CH_T                                   # 49
RUEDA_R, RUEDA_ANCHO = 30.0, 12.0
EJE_Z, EJE_X = 30.0, 110.0                              # ejes en x=±110, z=30
RUEDA_Y = 89.0                                          # centro de rueda en y=±89 (vía 178)

# ---------- Torreta ----------
ROD_D, ROD_T = 100.0, 4.0                               # rodamiento "lazy susan" z 49..53
TOR_D, TOR_T = 160.0, 9.0
TOR_Z0 = CH_TOP + ROD_T                                 # 53
TOR_TOP = TOR_Z0 + TOR_T                                # 62
MANIVELA_R = 25.0                                       # manivela de giro bajo el chasis
SYR_GIRO_Z = 31.0                                       # altura del eje de la jeringa de giro
GIRO_RAIZ = (-98.0, 25.0)                               # pasador fijo (x, y) en el chasis
GIRO_PIN0 = (0.0, MANIVELA_R)                           # pasador de la manivela a 0 grados

# ---------- Pluma (gira en su pie B0: sube y baja con una jeringa de 5 ml) ----------
B0 = (10.0, 70.0)                                       # pie de la pluma (x, z)
PLUMA_ANG, PLUMA_L, PLUMA_ANCHO, PLUMA_GROSOR = 60.0, 260.0, 30.0, 24.0
u = (cos(radians(PLUMA_ANG)), sin(radians(PLUMA_ANG)))  # dirección de la pluma
n_up = (-u[1], u[0])                                    # normal hacia arriba-atrás
E = (B0[0] + PLUMA_L * u[0], B0[1] + PLUMA_L * u[1])    # CODO

# ---------- Brazo (balancín) ----------
BRAZO_ANG0, BRAZO_L, BRAZO_ANCHO = -30.0, 280.0, 22.0
BRAZO_Y_IN, BRAZO_T = 12.5, 4.0                         # dos placas en |y| 12.5..16.5
a = (cos(radians(BRAZO_ANG0)), sin(radians(BRAZO_ANG0)))
a_dn = (a[1], -a[0])                                    # perpendicular hacia abajo
a_up = (-a[1], a[0])
W = (E[0] + BRAZO_L * a[0], E[1] + BRAZO_L * a[1])      # MUÑECA

def P(p, *terms):
    x, z = p
    for k, v in terms:
        x += k * v[0]; z += k * v[1]
    return (x, z)

# Jeringa del codo (10 ml), bajo la pluma, empuja el brazo hacia arriba
CODO_BASE = P(B0, (130, u))
R1 = P(CODO_BASE, (-20, n_up))                          # raíz en la pluma (cara inferior)
T1 = P(E, (40, a), (8, a_dn))                           # punta en el brazo

# Jeringa del cazo (10 ml), sobre el brazo
CAZO_BASE = P(E, (160, a))
R2 = P(CAZO_BASE, (14, a_up))
T2 = P(W, (25, a_up))                                   # orejeta del cazo

# ---------- Cazo de retroexcavadora, solo con placas planas ----------
# Abre hacia la máquina, como en las excavadoras normales: empujar la jeringa = cierra y recoge.
# Coordenadas locales (e1, e2): e1 a lo largo del brazo desde la muñeca W, e2 = a_dn (lado de la máquina).
CAZO_ANCHO = 60.0                                       # más ancho que el brazo (33 mm por fuera)
CAZO_E = 3.0                                            # contrachapado 3 mm
CAZO_S = 12.0                                           # del pasador de la muñeca a la placa trasera
CAZO_H = 45.0                                           # largo de la placa trasera (sigue al brazo)
CAZO_D = 40.0                                           # fondo del suelo (hacia la máquina)
DIENTES_N, DIENTE_L = 5, 10.0                           # 5 dientes triangulares de 10 mm

def LC(e1, e2):
    """Punto local del cazo -> mundo (x, z), con la muñeca a 0°."""
    return P(W, (e1, a), (e2, a_dn))

# Lateral: trasera, suelo y una boca en dos tramos rectos (el "arco" del dibujo, sin curvas)
CAZO_LATERAL_L = [(CAZO_S, 0), (CAZO_S + CAZO_H, 0), (CAZO_S + CAZO_H, CAZO_D),
                  (CAZO_S + CAZO_H / 2, 0.4 * CAZO_D)]
CAZO_LATERAL = [LC(*p) for p in CAZO_LATERAL_L]

def _area_centro(pts):
    A = cx = cz = 0.0
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        k = x0 * z1 - x1 * z0
        A += k; cx += (x0 + x1) * k; cz += (z0 + z1) * k
    return A / 2, (cx / (3 * A), cz / (3 * A))

CAZO_AREA_LATERAL, CAZO_C = _area_centro(CAZO_LATERAL)  # CAZO_C: centro de la carga (y casi del cazo)
CAZO_AREA_LATERAL = abs(CAZO_AREA_LATERAL)
CAZO_CAPACIDAD_ML = CAZO_AREA_LATERAL * (CAZO_ANCHO - 2 * CAZO_E) / 1000
# Orejas del pasador (a los lados del brazo) y orejeta de la jeringa (en el centro), polígonos
CAZO_OREJA_L = [(-6, -6), (CAZO_S + 18, -6), (CAZO_S + 18, 0.5), (6, 6), (-6, 6)]
CAZO_OREJETA_L = [(-5, -31), (5, -31), (CAZO_S + 10, -1), (CAZO_S + 10, 0.5), (CAZO_S, 0.5), (-5, -20)]
CAZO_Y_OREJA = 17.0                                     # orejas en |y| 17..20, por fuera del brazo

# Jeringa de la pluma (5 ml): raíz en una horquilla delante de la torreta, punta bajo la pluma.
# Empujar = sube la pluma. (Posición elegida por búsqueda: máximo recorrido con < 0,75 bar
# y raíz dentro del radio de la torreta, para no chocar con las ruedas al girar.)
u_dn = (-n_up[0], -n_up[1])                             # normal hacia abajo-delante de la pluma
R0 = (87.0, 56.0)                                       # raíz (x, z) en la horquilla de la torreta
PIE_BASE = P(B0, (100, u))
T0 = P(PIE_BASE, (18, u_dn))                            # punta en las orejetas bajo la pluma
PIE_R_BOSS = 7.0                                        # el pie de la pluma se recorta a una lengüeta R7

def dist(p, q):
    return hypot(q[0] - p[0], q[1] - p[1])

def rot(p, c, ang_deg):
    """Gira p alrededor de c (plano XZ, CCW = levantar)."""
    t = radians(ang_deg)
    dx, dz = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * cos(t) - dz * sin(t), c[1] + dx * sin(t) + dz * cos(t))

L_GIRO0 = dist(GIRO_RAIZ, GIRO_PIN0)
L_CODO0 = dist(R1, T1)
L_CAZO0 = dist(R2, T2)
L_PLUMA0 = dist(R0, T0)

if __name__ == "__main__":
    f = lambda p: f"({p[0]:7.1f}, {p[1]:7.1f})"
    print("Codo E", f(E), " Muñeca W", f(W))
    print("Codo: raíz R1", f(R1), " punta T1", f(T1), f" L0={L_CODO0:.1f}")
    print("Cazo: raíz R2", f(R2), " punta T2", f(T2), f" L0={L_CAZO0:.1f}")
    print(f"Giro: L0={L_GIRO0:.1f}")
    print("Pluma: raíz R0", f(R0), " punta T0", f(T0), f" L0={L_PLUMA0:.1f}")
