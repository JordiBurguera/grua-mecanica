"""Componentes y articulaciones (juntas) de la excavadora para SolidCraft.

Convención de giros: el codo y el cazo usan z = -Y, así que un valor positivo
es LEVANTAR (giro antihorario visto desde la izquierda, +Y). En el cazo: + = abre / descarga, − = cierra / recoge.
"""
import json, os
from geometria import *
from fisica import rango, codo, cazo, giro, pluma

OUT = os.path.join(os.path.dirname(__file__), "..", "cad")
def c(cmd, **p): return {"command": cmd, "params": p}
def r3(p): return [round(v, 3) for v in p]
def w3(p): return [round(p[0], 3), 0.0, round(p[1], 3)]

COMPONENTES = {
    "Chasis": ["Chasis_Placa", "Soporte_A", "Soporte_B", "Soporte_C", "Soporte_D", "Eje_Delantero",
               "Pasador_Giro_Raiz"],
    "Rueda_A": ["Rueda_A"], "Rueda_B": ["Rueda_B"],
    "Rueda_C": ["Rueda_C", "Eje_C", "Polea_C"], "Rueda_D": ["Rueda_D", "Eje_D", "Polea_D"],
    "Torreta": ["Rodamiento", "Torreta_Disco", "Eje_Giro", "Manivela_Giro", "Pasador_Manivela", "Contrapeso",
                "Base_Pluma", "Pasador_Pluma", "Horquilla_Pluma_1", "Horquilla_Pluma_2", "Pasador_Pluma_Raiz", "Pasador_Pluma_Raiz_2", "Pasador_Goma_Torreta"],
    "Pluma": ["Pluma", "Orejeta_Codo_I", "Orejeta_Codo_D", "Pasador_Codo_Raiz", "Pasador_Codo_Raiz_2",
              "Orejeta_Pluma", "Pasador_Pluma_Punta", "Pasador_Goma_Pluma"],
    "Brazo": ["Brazo_Placa_D", "Brazo_Placa_I", "Orejeta_Cazo_D", "Orejeta_Cazo_I", "Pasador_Codo",
              "Espaciador_Codo", "Espaciador_Cazo", "Espaciador_Cazo_2", "Espaciador_Centro", "Pasador_Muneca"],
    "Cazo": ["Cazo_Trasera", "Cazo_Suelo", "Cazo_Lateral_D", "Cazo_Lateral_I", "Cazo_Oreja_D", "Cazo_Oreja_I",
             "Cazo_Orejeta"],
}
for j in ("J_Codo", "J_Cazo", "J_Giro", "J_Pluma"):
    COMPONENTES[j + "_Cuerpo"] = [f"{j}_Cuerpo", f"{j}_Boquilla", f"{j}_Aleta",
                                  f"{j}_Mejilla_Base_1", f"{j}_Mejilla_Base_2"]
    COMPONENTES[j + "_Embolo"] = [f"{j}_Vastago", f"{j}_Pulsador",
                                  f"{j}_Mejilla_Punta_1", f"{j}_Mejilla_Punta_2"]

comp = []
for nombre, cuerpos in COMPONENTES.items():
    comp.append(c("component.create", name=nombre, parent="root", activate=False))
    comp.append(c("component.move_bodies", bodies=cuerpos, component=nombre))
comp.append(c("occurrence.ground", occurrence="Chasis:1", grounded=True))

def o(occ, p, z): return {"occurrence": occ, "point": r3(p), "z": r3(z)}
Y_NEG = [0, -1, 0]

lim_codo, lim_cazo, lim_giro = rango(codo, "10ml"), (-64.0, rango(cazo, "10ml")[1]), rango(giro, "10ml", -60, 60)
lim_pluma = rango(pluma, "10ml")
juntas = [
    c("joint.as_built", type="revolute", a="Chasis:1", b="Torreta:1", name="Giro_Torreta",
      at=o("Chasis:1", (0, 0, CH_TOP), (0, 0, 1)), limits=[list(lim_giro)]),
    c("joint.as_built", type="revolute", a="Torreta:1", b="Pluma:1", name="Pie_Pluma",
      at=o("Torreta:1", w3(B0), Y_NEG), limits=[list(lim_pluma)]),
    c("joint.as_built", type="revolute", a="Pluma:1", b="Brazo:1", name="Codo",
      at=o("Pluma:1", w3(E), Y_NEG), limits=[list(lim_codo)]),
    c("joint.as_built", type="revolute", a="Brazo:1", b="Cazo:1", name="Muneca",
      at=o("Brazo:1", w3(W), Y_NEG), limits=[list(lim_cazo)]),
]
for rueda, x in (("Rueda_A", EJE_X), ("Rueda_B", EJE_X), ("Rueda_C", -EJE_X), ("Rueda_D", -EJE_X)):
    juntas.append(c("joint.as_built", type="revolute", a="Chasis:1", b=f"{rueda}:1", name=f"Eje_{rueda}",
                    at=o("Chasis:1", (x, 0, EJE_Z), (0, 1, 0))))

# Actuadores: pasador raíz (revoluta) + deslizadera cuerpo/émbolo; el pasador de punta cierra el lazo
ACT = [  # nombre, pieza base, pieza movida, raíz 3D, punta 3D, eje de los pasadores, tipo
    ("J_Codo", "Pluma:1", "Brazo:1", w3(R1), w3(T1), Y_NEG, "10ml"),
    ("J_Cazo", "Brazo:1", "Cazo:1", w3(R2), w3(T2), Y_NEG, "10ml"),
    ("J_Giro", "Chasis:1", "Torreta:1", (GIRO_RAIZ[0], GIRO_RAIZ[1], SYR_GIRO_Z),
     (GIRO_PIN0[0], GIRO_PIN0[1], SYR_GIRO_Z), [0, 0, 1], "10ml"),
    ("J_Pluma", "Torreta:1", "Pluma:1", w3(R0), w3(T0), Y_NEG, "10ml"),
]
cierres = []
for nom, base, movida, R, T, eje, tipo in ACT:
    d = [T[i] - R[i] for i in range(3)]
    L0 = sum(v * v for v in d) ** 0.5
    u3 = [v / L0 for v in d]
    s = SYR[tipo]
    juntas.append(c("joint.as_built", type="revolute", a=base, b=f"{nom}_Cuerpo:1", name=f"{nom}_Raiz",
                    at=o(base, R, eje)))
    juntas.append(c("joint.as_built", type="slider", a=f"{nom}_Cuerpo:1", b=f"{nom}_Embolo:1",
                    name=f"{nom}_Carrera", at=o(f"{nom}_Cuerpo:1", R, u3),
                    limits=[[round(s["pin_cerrada"] - L0, 2), round(s["pin_abierta"] - L0, 2)]]))
    cierres.append(c("joint.as_built", type="revolute", a=f"{nom}_Embolo:1", b=movida, name=f"{nom}_Punta",
                     at=o(f"{nom}_Embolo:1", T, eje)))

with open(os.path.join(OUT, "6_componentes.json"), "w", encoding="utf-8") as f:
    json.dump({"commands": comp}, f, indent=1)
with open(os.path.join(OUT, "7_juntas.json"), "w", encoding="utf-8") as f:
    json.dump({"commands": juntas}, f, indent=1)
for i, cmd in enumerate(cierres):
    with open(os.path.join(OUT, f"8_cierre_{i+1}.json"), "w", encoding="utf-8") as f:
        json.dump({"commands": [cmd]}, f, indent=1)
print("límites pluma", lim_pluma, "codo", lim_codo, "cazo", lim_cazo, "giro", lim_giro)
