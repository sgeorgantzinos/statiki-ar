import numpy as np

def particle(A, ends, known):
    """Ισορροπία υλικού σημείου στο A με n άγνωστες δυνάμεις κατά
    τις γραμμές A->P (P στη λίστα ends) και γνωστές δυνάμεις known.
    Επιστρέφει τα μέτρα: θετικό σημαίνει εφελκυσμό."""
    A = np.asarray(A, float)
    U = np.column_stack([(P - A) / np.linalg.norm(P - A)
                         for P in np.asarray(ends, float)])   # Βήμα 3
    b = -np.sum(known, axis=0)                                # Σ F = 0
    if abs(np.linalg.det(U)) < 1e-9:
        raise ValueError("det = 0: ακατάλληλη διάταξη")
    return np.linalg.solve(U, b)                              # Βήμα 5

# Παράδειγμα 3.6: σημεία σε m, βάρος σε kN
T = particle([0, 0, 0], [[-4, -4, 7], [6, -2, 3], [-2, 6, 3]],
             [[0, 0, -3.0]])
print("T_B, T_C, T_D =", T.round(2), "kN")

# Παράδειγμα 3.8: τάσεις για W = 1 kN και μέγιστο βάρος
r = particle([0, 0, 0], [[-4, 0, 3], [2, -3, 6], [2, 3, 6]],
             [[0, 0, -1.0]])
print("T/W =", r.round(4), " W_max =", round(1.5 / r.max(), 2), "kN")
