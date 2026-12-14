"""Geometría única de la excavadora (mm, grados).

Sistema de ejes (igual que SolidCraft):
  X = hacia delante (hacia el cazo), Y = izquierda, Z = arriba. Suelo en z = 0.
Las articulaciones del brazo trabajan en el plano XZ (y = 0).
Todo lo demás (física, CAD) importa los números de aquí.
"""
from math import cos, sin, radians, hypot, degrees, atan2

# ---------- Jeringuillas (hidráulicas: agua) ----------
# Disponemos de 10 ml (en la máquina) y 20 ml (en el mando), marca SFM. No publican medidas: MEDIDLAS.
# pin_cerrada: distancia de pasador a pasador con el émbolo dentro del todo. En las de 10 ml la fijan
# las mejillas, así que las piezas grandes no dependen de la jeringa real: si mide distinto, se cambian
# las medidas de ANC y solo se vuelven a cortar las mejillas.
SYR = {
    "10ml": dict(d_int=14.5, d_ext=17.0, carrera=50, pin_cerrada=105),
    "20ml": dict(d_int=19.5, d_ext=22.0, carrera=60, pin_cerrada=120),
}
for s in SYR.values():
    s["pin_abierta"] = s["pin_cerrada"] + s["carrera"]

# Anclajes de las jeringas de 10 ml: 2 mejillas en la base (abrazan el cuerpo y atrapan la aleta) y
# 2 en la punta (atrapan el disco del émbolo). s = distancia desde el pasador de la base.
ANC = dict(
    t=5.1,                                   # grosor de las mejillas
    s_cuerpo=5.0, s_aleta=74.0, aleta_e=2.0, aleta_d=27.0,
    disco_punta=12.0, disco_e=2.0, disco_d=19.0, d_vastago=10.0,
    base_s0=-6.0, base_s1=81.0, base_h=12.0, # contorno de la mejilla de la base (h = media altura)
    punta_atras=19.0, punta_delante=6.0, punta_h=11.0,
)
ANC_BASE_P = (SYR["10ml"]["d_ext"] / 2, SYR["10ml"]["d_ext"] / 2 + ANC["t"])   # 8,5..13,6
ANC_PUNTA_P = (ANC["d_vastago"] / 2, ANC["d_vastago"] / 2 + ANC["t"])          # 5..10,1
OREJ_Y0 = 14.0                              # orejetas por fuera de las mejillas de la base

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
MANIVELA_CODO, MANIVELA_ANCHO = (12.0, 13.0), 10.0      # acodada para no tocar el disco del émbolo
SYR_GIRO_Z = 25.0                                       # altura del eje de la jeringa de giro
GIRO_RAIZ = (-127.5, 25.0)                               # pasador fijo (x, y) en el chasis
GIRO_PIN0 = (0.0, MANIVELA_R)                           # pasador de la manivela a 0 grados

# ---------- Pluma (gira en su pie B0: sube y baja con una jeringa de 5 ml) ----------
B0 = (10.0, 70.0)                                       # pie de la pluma (x, z)
PLUMA_ANG, PLUMA_L, PLUMA_ANCHO, PLUMA_GROSOR = 60.0, 260.0, 30.0, 24.0
u = (cos(radians(PLUMA_ANG)), sin(radians(PLUMA_ANG)))  # dirección de la pluma
n_up = (-u[1], u[0])                                    # normal hacia arriba-atrás
E = (B0[0] + PLUMA_L * u[0], B0[1] + PLUMA_L * u[1])    # CODO

# ---------- Brazo (balancín) ----------
BRAZO_ANG0, BRAZO_L, BRAZO_ANCHO = -30.0, 280.0, 22.0
BRAZO_Y_IN, BRAZO_T = 14.0, 4.0                         # dos placas; hueco de 28 para las mejillas
a = (cos(radians(BRAZO_ANG0)), sin(radians(BRAZO_ANG0)))
a_dn = (a[1], -a[0])                                    # perpendicular hacia abajo
a_up = (-a[1], a[0])
W = (E[0] + BRAZO_L * a[0], E[1] + BRAZO_L * a[1])      # MUÑECA

def P(p, *terms):
    x, z = p
    for k, v in terms:
        x += k * v[0]; z += k * v[1]
    return (x, z)

# Jeringa del codo, bajo la pluma, empuja el brazo hacia arriba
CODO_S, CODO_N = 133.2, 38.0                            # raíz: a lo largo de la pluma y por debajo del eje
CODO_BASE = P(B0, (CODO_S, u))
R1 = P(CODO_BASE, (-CODO_N, n_up))                      # raíz en las orejetas bajo la pluma
BRAZO_T1 = (35.4, 4.4)                                  # punta en el brazo: (desde E, por encima del eje)
BRAZO_R2 = (150.0, 14.0)                                # raíz de la jeringa del cazo, en el brazo
BRAZO_CENTRO = (230.0, -7.0)                            # M3 con espaciador, por debajo de la jeringa del cazo
T1 = P(E, (BRAZO_T1[0], a), (BRAZO_T1[1], a_up))

# Jeringa del cazo, sobre el brazo
R2 = P(E, (BRAZO_R2[0], a), (BRAZO_R2[1], a_up))
T2 = P(W, (27, a_up))                                   # orejeta del cazo

# Orejetas de la raíz del codo (s, n) respecto a (CODO_S, eje de la pluma): 2 tornillos a la pluma
OREJETA_CODO_L = [(-18, -1), (18, -1), (18, -11), (7, -CODO_N - 2), (4, -CODO_N - 6), (-4, -CODO_N - 6),
                  (-7, -CODO_N - 2), (-18, -11)]
OREJETA_CODO_TORN = [(-12, -4.5), (12, -4.5)]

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
CAZO_OREJETA_L = [(-5, -33), (5, -33), (CAZO_S + 10, -1), (CAZO_S + 10, 0.5), (CAZO_S, 0.5), (-5, -22)]
CAZO_T2_L = (0.3, -27.0)                                # agujero de la orejeta del cazo

# Agujero donde la rosca del M3 AGARRA en la madera (raíces de las jeringas: no caben tuercas)
D_ROSCA = 2.6
CAZO_Y_OREJA = 19.5                                     # orejas por fuera de las placas del brazo

# Jeringa de la pluma: DETRÁS de la pluma. La raíz va en dos horquillas altas sobre el contrapeso y la
# punta en una orejeta encima de la pluma. TIRAR del émbolo (meterlo) = SUBE la pluma.
# (Delante no cabe una de 10 ml: chocaba con la jeringa del codo.)
u_dn = (-n_up[0], -n_up[1])                             # normal hacia abajo-delante de la pluma
R0 = (-62.0, 125.0)                                     # raíz (x, z) sobre el contrapeso
PIE_S, PIE_N = 135.0, 28.0                              # punta: a lo largo de la pluma y por encima del eje
PIE_BASE = P(B0, (PIE_S, u))
T0 = P(PIE_BASE, (PIE_N, n_up))
PIE_R_BOSS = 7.0                                        # el pie de la pluma se recorta a una lengüeta R7
# Orejeta central de la punta (s, n) respecto a PIE_S: atraviesa la tapa y la sujeta un M3 en n = 3,5
OREJETA_PLUMA_L = [(-8, -1), (8, -1), (8, 12), (6, PIE_N), (3, PIE_N + 6), (-3, PIE_N + 6), (-6, PIE_N), (-8, 12)]
OREJETA_PLUMA_TORN = (0, 3.5)
# Horquillas de la raíz: atraviesan el fondo del contrapeso y entran en la torreta
HPLUMA_X = (-68.0, -35.0)
# Goma de ayuda (una a cada lado) entre 2 varillas M3: una cruza las horquillas y otra la pluma
GOMA_T = (-55.0, 100.0)                                 # en las horquillas (x, z)
GOMA_S = 200.0                                          # en la pluma, sobre su eje
GOMA_P = P(B0, (GOMA_S, u))
GOMA_Y = (30.0, 25.0)                                   # media longitud de las varillas: torreta, pluma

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
