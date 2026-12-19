# Κεφ. 6: γενικός λύτης ισορροπίας στερεού στο επίπεδο
import numpy as np

def solve(unknowns, loads=(), couples=(), O=(0, 0)):
    """unknowns: (όνομα, 'F', σημείο, διεύθυνση) ή (όνομα, 'M').
    loads: (σημείο, (Fx, Fy)), couples: ροπές ζευγών (+ αριστερόστροφα).
    Γράφει ΣFx = 0, ΣFy = 0, ΣM_O = 0 και λύνει το 3x3 σύστημα."""
    O = np.array(O, float); A = np.zeros((3, len(unknowns))); b = np.zeros(3)
    for j, q in enumerate(unknowns):
        if q[1] == 'M':
            A[:, j] = [0, 0, 1]
        else:
            e = np.array(q[3], float); e /= np.linalg.norm(e)
            r = np.array(q[2], float) - O
            A[:, j] = [e[0], e[1], r[0] * e[1] - r[1] * e[0]]
    for p, F in loads:
        r = np.array(p, float) - O
        b -= [F[0], F[1], r[0] * F[1] - r[1] * F[0]]
    b[2] -= sum(couples)
    if abs(np.linalg.det(A)) < 1e-9:
        raise ValueError("ιδιόμορφο σύστημα: ακατάλληλες δεσμεύσεις")
    return dict(zip([q[0] for q in unknowns], np.linalg.solve(A, b)))

# Παράδειγμα 6.2: αμφιέρειστη δοκός 6 m
c, s = np.cos(np.radians(60)), np.sin(np.radians(60))
pin = [("Ax", 'F', (0, 0), (1, 0)), ("Ay", 'F', (0, 0), (0, 1))]
R = solve(pin + [("By", 'F', (6, 0), (0, 1))],
          loads=[((2, 0), (0, -10)), ((4, 0), (-8 * c, -8 * s))],
          couples=[-6])
for k, v in R.items():
    print(f"{k} = {v:8.3f} kN")

# Παράδειγμα 6.4: κύλιση σε κεκλιμένο επίπεδο 30°
n = (-np.sin(np.radians(30)), np.cos(np.radians(30)))
R = solve(pin + [("NB", 'F', (4, 0), n)],
          loads=[((1.5, 0), (0, -6)), ((0, 3), (4, 0))])
print({k: round(float(v), 3) for k, v in R.items()})

# Ακατάλληλες δεσμεύσεις: τρεις κατακόρυφες κυλίσεις
try:
    rollers = [(k, 'F', (x, 0), (0, 1)) for k, x in (("A", 0), ("B", 3), ("C", 6))]
    solve(rollers, [((2, 0), (1, -5))])
except ValueError as e:
    print("Σφάλμα:", e)
