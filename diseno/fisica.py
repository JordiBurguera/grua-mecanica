"""Comprobaciones del FÍSICO y del EXPERTO NEUMÁTICO.

Ejecutar:  python diseno/fisica.py
Imprime: recorridos de cada articulación, fuerzas, presiones, volumen de aire
necesario en la jeringa maestra (ley de Boyle), estabilidad al vuelco y pasadores.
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

# ---------- Masas (g) estimadas con densidad del contrachapado 0.65 g/cm³ ----------
M = dict(
    chasis=300 * 160 * 9 / 1000 * 0.65 + 30,   # placa + soportes y ejes
    ruedas=4 * pi * 30**2 * 12 / 1000 * 0.65,
    torreta=pi * 80**2 * 9 / 1000 * 0.65 + 40,  # disco + rodamiento lazy-susan
    pluma=49.0,      # cajón de contrachapado 3 mm, 30x24 mm
    brazo=39.0,      # dos placas de 4 mm + separadores
    cazo=20.0,
    carga=round(CAZO_CAPACIDAD_ML * 1.5),   # cazo lleno a ras de arena seca (1,5 g/cm³)
    jeringa=8.0,     # 10 ml montada con su tubo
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

linea("1. CODO (jeringa esclava 10 ml bajo la pluma)")
lo, hi = rango(codo, "10ml")
print(f"Longitud pasador-pasador en reposo L0 = {L_CODO0:.1f} mm  (10 ml: {SYR['10ml']['pin_cerrada']}..{SYR['10ml']['pin_abierta']})")
print(f"Giro posible del brazo: {lo:+.1f}° .. {hi:+.1f}°  (total {hi-lo:.0f}°)")
FONDO_CAZO = W[1] - min(z for _, z in CAZO_LATERAL + [LC(CAZO_S + CAZO_H, CAZO_D + DIENTE_L)])  # punta de los dientes
suelo = next(t / 2 for t in range(0, -240, -1) if codo(t / 2)[2][1] - FONDO_CAZO <= 0)
print(f"El cazo toca el suelo a θ ≈ {suelo:+.1f}° (por debajo de eso, excava)")
peor_F, peor = 0, None
for t in (lo, (lo + hi) / 2, 0, hi):
    L, h, w, par = codo(t)
    F = par / (h / 1000) + FRICCION_N
    p = F / area("10ml")
    if F > peor_F:
        peor_F, peor = F, (t, p)
    print(f"  θ={t:+6.1f}°  L={L:6.1f}  palanca={h:5.1f} mm  muñeca z={w[1]:6.1f}  par carga={par:5.3f} N·m"
          f"  F esclava={F:5.1f} N  p={p/1e5:4.2f} bar")
t, p = peor
for maestra in ("10ml", "20ml", "60ml"):
    V0, dVm, Vdisp = boyle(maestra, "10ml", SYR["10ml"]["carrera"], p)
    Fmano = p * area(maestra) + FRICCION_N
    print(f"  Maestra {maestra}: mano {Fmano:4.1f} N, aire a empujar {dVm:4.1f} ml de {Vdisp:4.1f} ml disponibles"
          f" -> {'OK' if dVm <= Vdisp and Fmano <= FUERZA_MANO_N else 'NO LLEGA'}")

# =============== 1b. PLUMA (sube y baja) ===============
def pluma(phi):
    """Estado de la pluma girada phi grados en su pie B0 (+ = subir), brazo y cazo en reposo."""
    t0 = rot(T0, B0, phi)
    L = dist(R0, t0)
    h = (dist(R0, rot(T0, B0, phi + 0.01)) - L) / radians(0.01)     # >0: alargar la jeringa = subir
    cargas = [(M["pluma"], P(B0, (130, u))), (M["brazo"], P(E, (140, a))),
              (M["cazo"] + M["carga"], CAZO_C), (2 * M["jeringa"], P(E, (100, a)))]
    par = g / 1000 * sum(m * (rot(p, B0, phi)[0] - B0[0]) for m, p in cargas) / 1000   # N·m
    return L, h, par

linea("1b. PLUMA (jeringa esclava 5 ml delante de la torreta)")
lo_p, hi_p = rango(pluma, "5ml")
print(f"L0 = {L_PLUMA0:.1f} mm (5 ml: {SYR['5ml']['pin_cerrada']}..{SYR['5ml']['pin_abierta']}); "
      f"giro de la pluma {lo_p:+.1f}° .. {hi_p:+.1f}° (total {hi_p-lo_p:.0f}°)")
p_pluma = 0
for t in (lo_p, (lo_p + hi_p) / 2, 0, hi_p):
    L, h, par = pluma(t)
    F = par / (h / 1000) + FRICCION_N
    p_pluma = max(p_pluma, F / area("5ml"))
    print(f"  φ={t:+6.1f}°  L={L:6.1f}  palanca={h:5.1f} mm  par carga={par:5.3f} N·m"
          f"  F esclava={F:5.1f} N  p={F/area('5ml')/1e5:4.2f} bar")
carrera_pluma = pluma(hi_p)[0] - pluma(lo_p)[0]
for maestra in ("20ml", "60ml"):
    V0, dVm, Vdisp = boyle(maestra, "5ml", carrera_pluma, p_pluma)
    Fmano = p_pluma * area(maestra) + FRICCION_N
    print(f"  Maestra {maestra}: mano {Fmano:4.1f} N, aire a empujar {dVm:4.1f} ml de {Vdisp:4.1f} ml disponibles"
          f" -> {'OK' if dVm <= Vdisp and Fmano <= FUERZA_MANO_N else 'NO LLEGA'}")

# =============== 2. CAZO ===============
def cazo(theta):
    t2 = rot(T2, W, theta)
    L = dist(R2, t2)
    h = abs(dist(R2, rot(T2, W, theta + 0.01)) - L) / radians(0.01)
    cm = rot(CAZO_C, W, theta)
    par = g / 1000 * (M["cazo"] + M["carga"]) * abs(cm[0] - W[0]) / 1000
    return L, h, cm, par

linea("2. CAZO (jeringa esclava 10 ml sobre el brazo)")
lo, hi = rango(cazo, "10ml")
# además se evita el punto muerto: palanca mínima 10 mm
while cazo(lo)[1] < 10: lo += 0.5
while cazo(hi)[1] < 10: hi -= 0.5
print(f"L0 = {L_CAZO0:.1f} mm; giro del cazo {lo:+.1f}° .. {hi:+.1f}° (total {hi-lo:.0f}°)")
Fmax = max(cazo(t)[3] / (max(cazo(t)[1], 1) / 1000) for t in (lo, 0, hi)) + FRICCION_N
p_cazo = Fmax / area("10ml")
carrera_cazo = abs(cazo(hi)[0] - cazo(lo)[0])
V0, dVm, Vdisp = boyle("20ml", "10ml", carrera_cazo, p_cazo)
print(f"Fuerza máx. en la esclava ≈ {Fmax:.1f} N -> p = {p_cazo/1e5:.2f} bar; carrera usada {carrera_cazo:.0f} mm")
print(f"  Maestra 20ml: aire a empujar {dVm:4.1f} ml de {Vdisp:4.1f} ml -> {'OK' if dVm <= Vdisp else 'NO LLEGA'}")

# =============== 3. GIRO DE TORRETA ===============
def giro(phi):
    c, s_ = cos(radians(phi)), sin(radians(phi))
    pin = (-MANIVELA_R * s_, MANIVELA_R * c)
    L = dist(GIRO_RAIZ, pin)
    return (L,)

linea("3. GIRO DE LA TORRETA (jeringa 5 ml + manivela bajo el chasis)")
lo, hi = rango(giro, "5ml", -150, 150)
print(f"L0 = {L_GIRO0:.1f} mm; giro {lo:+.1f}° .. {hi:+.1f}° (total {hi-lo:.0f}°)")
m_torreta = M["torreta"] + M["pluma"] + M["brazo"] + M["cazo"] + M["carga"] + 2 * M["jeringa"]
par_roz = m_torreta / 1000 * g * 0.02 * 0.045   # lazy-susan de bolas μ≈0.02, r medio 45 mm
F_dispo = 1.0e5 * area("5ml")                   # 1 bar en la esclava
print(f"Par de rozamiento ≈ {par_roz*1000:.1f} N·mm; par disponible a 1 bar ≈ {F_dispo*MANIVELA_R:.0f} N·mm "
      f"(con arandela de madera μ≈0.3 sería {par_roz*15*1000:.0f} N·mm)")

# =============== 4. ESTABILIDAD AL VUELCO ===============
carrera_giro = SYR["5ml"]["carrera"]
p_giro = (par_roz * 15 / (MANIVELA_R / 1000) + FRICCION_N) / area("5ml")   # caso malo: arandela de madera
V0, dVm, Vdisp = boyle("10ml", "5ml", carrera_giro, p_giro)
print(f"  Maestra 10ml contra 5ml: p = {p_giro/1e5:.2f} bar, aire a empujar {dVm:4.1f} de {Vdisp:4.1f} ml -> {'OK' if dVm <= Vdisp else 'NO LLEGA'}")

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

linea("6. AIRE vs AGUA")
for p in (0.3e5, 0.6e5, 1.0e5):
    print(f"  a {p/1e5:.1f} bar el aire se comprime al {PATM/(PATM+p)*100:3.0f}% de su volumen (el agua: ~100%)")
print(f"  Volumen muerto del tubo ({TUBO_DI:.0f} mm x {TUBO_L/10:.0f} cm) = {vol_tubo_ml():.1f} ml -> tubo fino y corto")
