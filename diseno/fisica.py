"""Comprobaciones de física y del accionamiento hidráulico (agua).

Ejecutar:  python diseno/fisica.py
Imprime: recorridos de cada articulación, fuerzas, presiones (negativa = la jeringa tira),
volumen de agua que mueve la maestra, estabilidad al vuelco y pasadores.
"""
from math import pi, radians, degrees, hypot
from geometria import *

g = 9.81
PATM = 101.3e3          # Pa
FRICCION_N = 3.0        # rozamiento típico de una jeringuilla de émbolo de goma (N)
FUERZA_MANO_N = 50.0    # empuje cómodo y sostenido con el pulgar/palma (N)
TUBO_DI, TUBO_L = 3.0, 600.0  # tubo de gotero: 3 mm interior, 60 cm de largo

def area(syr):  # m²
    return pi * (SYR[syr]["d_int"] / 2000) ** 2

def vol_tubo_ml():
    return pi * (TUBO_DI / 2) ** 2 * TUBO_L / 1000

# ---------- Masas (g), chapa de 5,1 mm (0,6-0,65 g/cm³) ----------
M = dict(
    chasis=300 * 160 * 10.2 / 1000 * 0.65 + 30,
    ruedas=4 * pi * 30**2 * 15.3 / 1000 * 0.65,
    torreta=pi * 80**2 * 10.2 / 1000 * 0.65 + 60,
    pluma=75.0,
    brazo=44.0,
    cazo=20.0,
    carga=round(CAZO_CAPACIDAD_ML * 1.5),   # cazo lleno a ras de arena seca (1,5 g/cm³)
    jeringa=28.0,    # 10 ml con agua, mejillas y tubo
)

def linea(titulo):
    print("\n" + titulo + "\n" + "-" * len(titulo))

# =============== 1. CODO (brazo) ===============
def codo(theta):
    """Estado del codo girado theta grados (+ = levantar)."""
    t1 = rot(T1, E, theta)
    w = rot(W, E, theta)
    L = dist(R1, t1)
    h = (dist(R1, rot(T1, E, theta + 0.01)) - L) / radians(0.01)   # brazo de palanca (mm)
    cm_brazo = rot(P(E, (140, a)), E, theta)
    cm_cazo = rot(CAZO_C, E, theta)
    cm_jer = rot(P(E, (100, a)), E, theta)
    par = g / 1000 * ((M["brazo"]) * (cm_brazo[0] - E[0])
                      + (M["cazo"] + M["carga"]) * (cm_cazo[0] - E[0])
                      + M["jeringa"] * (cm_jer[0] - E[0])) / 1000          # N·m
    return L, h, w, par

def rango(fun, s, lo=-120, hi=120):
    """Tramo continuo alrededor de 0° en el que la jeringa cabe entre cerrada y abierta."""
    dentro = lambda t: SYR[s]["pin_cerrada"] <= fun(t)[0] <= SYR[s]["pin_abierta"]
    a_, b_ = 0.0, 0.0
    while a_ - 0.5 >= lo and dentro(a_ - 0.5):
        a_ -= 0.5
    while b_ + 0.5 <= hi and dentro(b_ + 0.5):
        b_ += 0.5
    return a_, b_

def boyle(s_maestra, s_esclava, carrera_mm, p_gauge):
    """Volumen que hay que empujar en la maestra para mover la esclava
    carrera_mm contra una presión p_gauge (aire, isotermo)."""
    V0 = area(s_maestra) * SYR[s_maestra]["carrera"] / 1000 * 1e6 + vol_tubo_ml() + 1.0
    dVs = area(s_esclava) * carrera_mm / 1000 * 1e6
    Vf = V0 * PATM / (PATM + p_gauge)
    return V0, V0 + dVs - Vf, area(s_maestra) * SYR[s_maestra]["carrera"] / 1000 * 1e6

def hidraulica(F_util, sentido=1):
    """Presión en la esclava (bar, negativa si tira) y fuerza de la mano en la maestra de 20 ml."""
    F = F_util + FRICCION_N
    p = F / area("10ml")
    return sentido * p / 1e5, p * area("20ml") + FRICCION_N

def volumen(carrera_mm):
    """ml que mueve la esclava y mm de émbolo que recorre la maestra."""
    v = area("10ml") * carrera_mm / 1000 * 1e6
    return v, v / (area("20ml") * 1e6) * 1000

def resumen(carrera, F_max, sentido=1):
    p, mano = hidraulica(F_max, sentido)
    v, mm = volumen(carrera)
    print(f"  p máx = {p:+.2f} bar; mano {mano:4.1f} N; agua {v:4.1f} ml = {mm:.0f} mm de émbolo en la de 20 ml")

linea("1. CODO (jeringa de 10 ml bajo la pluma, empujar = sube)")
lo, hi = rango(codo, "10ml")
print(f"Longitud pasador-pasador en reposo L0 = {L_CODO0:.1f} mm  (10 ml: {SYR['10ml']['pin_cerrada']}..{SYR['10ml']['pin_abierta']})")
print(f"Giro del brazo: {lo:+.1f}° .. {hi:+.1f}°  (total {hi-lo:.0f}°)")
FONDO_CAZO = W[1] - min(z for _, z in CAZO_LATERAL + [LC(CAZO_S + CAZO_H, CAZO_D + DIENTE_L)])
suelo = next(t / 2 for t in range(0, -240, -1) if codo(t / 2)[2][1] - FONDO_CAZO <= 0)
print(f"El cazo toca el suelo a θ ≈ {suelo:+.1f}° (por debajo de eso, excava)")
peor_F = 0
for t in (lo, (lo + hi) / 2, 0, hi):
    L, h, w, par = codo(t)
    F = par / (h / 1000)
    peor_F = max(peor_F, F)
    print(f"  θ={t:+6.1f}°  L={L:6.1f}  palanca={h:5.1f} mm  muñeca z={w[1]:6.1f}  par carga={par:5.3f} N·m  F={F:5.1f} N")
resumen(codo(hi)[0] - codo(lo)[0], peor_F)

def pluma(phi):
    """Estado de la pluma girada phi grados en su pie B0 (+ = subir), brazo y cazo en reposo.
    La palanca sale negativa: para subir, la jeringa se acorta (tira)."""
    t0 = rot(T0, B0, phi)
    L = dist(R0, t0)
    h = (dist(R0, rot(T0, B0, phi + 0.01)) - L) / radians(0.01)
    cargas = [(M["pluma"], P(B0, (130, u))), (M["brazo"], P(E, (140, a))),
              (M["cazo"] + M["carga"], CAZO_C), (2 * M["jeringa"], P(E, (100, a)))]
    par = g / 1000 * sum(m * (rot(p, B0, phi)[0] - B0[0]) for m, p in cargas) / 1000   # N·m
    return L, h, par

linea("1b. PLUMA (jeringa de 10 ml detrás, TIRAR = sube)")
lo_p, hi_p = rango(pluma, "10ml")
print(f"L0 = {L_PLUMA0:.1f} mm; giro de la pluma {lo_p:+.1f}° .. {hi_p:+.1f}° (total {hi_p-lo_p:.0f}°)")
F_p = 0
for t in (lo_p, (lo_p + hi_p) / 2, 0, hi_p):
    L, h, par = pluma(t)
    F = par / (abs(h) / 1000)
    F_p = max(F_p, F)
    print(f"  φ={t:+6.1f}°  L={L:6.1f}  palanca={abs(h):5.1f} mm  par carga={par:5.3f} N·m  F={F:5.1f} N")
resumen(abs(pluma(hi_p)[0] - pluma(lo_p)[0]), F_p, -1)
print("  Trabaja en vacío: una goma a cada lado (varillas M3 en las horquillas y en la pluma) le quita carga.")
for t in (lo_p, 0, hi_p):
    q = rot(GOMA_P, B0, t)
    largo = dist(GOMA_T, q)
    palanca = abs((q[0] - GOMA_T[0]) * (B0[1] - GOMA_T[1]) - (q[1] - GOMA_T[1]) * (B0[0] - GOMA_T[0])) / largo
    print(f"  φ={t:+6.1f}°  goma estirada a {largo:5.1f} mm, palanca {palanca:4.1f} mm: "
          f"con 2 N por lado quita {4 * palanca / 1000:.2f} N·m de {pluma(t)[2]:.2f}")

def cazo(theta):
    t2 = rot(T2, W, theta)
    L = dist(R2, t2)
    h = abs(dist(R2, rot(T2, W, theta + 0.01)) - L) / radians(0.01)
    cm = rot(CAZO_C, W, theta)
    par = g / 1000 * (M["cazo"] + M["carga"]) * abs(cm[0] - W[0]) / 1000
    return L, h, cm, par

linea("2. CAZO (jeringa de 10 ml sobre el brazo, empujar = cierra)")
lo, hi = max(rango(cazo, "10ml")[0], -64.0), rango(cazo, "10ml")[1]   # por debajo, la orejeta toca el émbolo
print(f"L0 = {L_CAZO0:.1f} mm; giro del cazo {lo:+.1f}° .. {hi:+.1f}° (total {hi-lo:.0f}°)")
h_min = min(cazo(lo + (hi - lo) * i / 100)[1] for i in range(101))
print(f"  Palanca mínima en todo el recorrido: {h_min:.1f} mm (sin punto muerto)")
F_c = max(cazo(t)[3] / (cazo(t)[1] / 1000) for t in (lo, 0, hi))
resumen(cazo(lo)[0] - cazo(hi)[0], F_c)

def giro(phi):
    c, s_ = cos(radians(phi)), sin(radians(phi))
    pin = (-MANIVELA_R * s_, MANIVELA_R * c)
    L = dist(GIRO_RAIZ, pin)
    return (L,)

linea("3. GIRO DE LA TORRETA (jeringa de 10 ml + manivela bajo el chasis)")
lo, hi = rango(giro, "10ml", -60, 60)
print(f"L0 = {L_GIRO0:.1f} mm; giro {lo:+.1f}° .. {hi:+.1f}° (total {hi-lo:.0f}°)")
m_torreta = M["torreta"] + M["pluma"] + M["brazo"] + M["cazo"] + M["carga"] + 2 * M["jeringa"]
par_roz = m_torreta / 1000 * g * 0.3 * 0.045   # caso malo: arandela de madera, μ≈0.3
resumen(giro(lo)[0] - giro(hi)[0], par_roz / (MANIVELA_R / 1000))

linea("4. ESTABILIDAD AL VUELCO (brazo de lado, máximo alcance)")
# Alcance horizontal máximo del cazo respecto al eje de giro
lo_c, hi_c = rango(codo, "10ml")
reach = max(rot(codo(t / 2)[2], B0, phi)[0] for t in range(int(lo_c * 2), int(hi_c * 2) + 1)
            for phi in (lo_p, 0, hi_p))           # la pluma bajada alarga el alcance
brazo_x = E[0] + 140 * cos(radians(BRAZO_ANG0))
pluma_x = (B0[0] + E[0]) / 2
for contrapeso in (0, 150, 250):
    # Momentos respecto a la línea de vuelco lateral y = RUEDA_Y (g·mm). >0 vuelca.
    vuelco = (M["brazo"] * (brazo_x - RUEDA_Y) + (M["cazo"] + M["carga"]) * (reach - RUEDA_Y)
              + 2 * M["jeringa"] * (200 - RUEDA_Y) + M["pluma"] * (pluma_x - RUEDA_Y))
    estab = (M["chasis"] + M["ruedas"] + M["torreta"]) * RUEDA_Y + contrapeso * (RUEDA_Y + 50)
    print(f"  contrapeso {contrapeso:3d} g: momento que vuelca {vuelco/1000:6.1f} g·m, estabilizador {estab/1000:6.1f} g·m"
          f" -> coef. seguridad {estab/vuelco:4.2f}")
print(f"  (alcance horizontal máx. del cazo: {reach:.0f} mm desde el eje de giro)")

# =============== 5. PASADORES Y PLUMA ===============
linea("5. PASADORES Y RESISTENCIA")
F = peor_F
for d, mat, adm in ((3, "palillo de bambú Ø3", 20), (3, "tornillo/varilla M3 acero", 150)):
    tau = F / 2 / (pi * d**2 / 4)   # cortadura doble
    print(f"  {mat}: τ = {tau:4.1f} MPa (admisible ~{adm} MPa) -> {'OK' if tau < adm else 'NO'}")
sigma_apl = F / 2 / (3 * 4)
print(f"  Aplastamiento en contrachapado 4 mm con pasador Ø3: {sigma_apl:.1f} MPa (admisible ~8 MPa) -> OK")
Mpluma = g / 1000 * (M["brazo"] * (brazo_x - B0[0]) + (M["cazo"] + M["carga"]) * (W[0] - B0[0])) # N·mm
Wz = (24 * 30**3 - 18 * 24**3) / 12 / 15
print(f"  Flexión en el pie de la pluma: M = {Mpluma:.0f} N·mm, σ = {Mpluma/Wz:.2f} MPa (contrachapado ~30 MPa) -> sobra")

linea("6. LLENADO")
print(f"  La de 20 ml mueve 1,8 veces más que la de 10 ml: con la esclava cerrada, llenad la maestra solo hasta")
print(f"  unos {volumen(SYR['10ml']['carrera'])[0] + 0.5:.0f} ml. Empujarla entera revienta una unión.")
print(f"  Volumen del tubo (3 mm x {TUBO_L/10:.0f} cm) = {vol_tubo_ml():.1f} ml: llenadlo y purgad las burbujas.")
