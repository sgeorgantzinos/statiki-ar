import numpy as np

def reduce(forces, couples=(), P=(0, 0, 0)):
    """Αναγωγή στο P: forces = [(r, F), ...], couples = [M, ...].
    Επιστρέφει F_R, M_RP και τον κοχλία (M_par, βήμα p, σημείο άξονα)."""
    P = np.asarray(P, float)
    FR = sum(np.asarray(F, float) for _, F in forces)
    M = sum(np.cross(np.asarray(r, float) - P, F) for r, F in forces)
    M = M + sum((np.asarray(c, float) for c in couples), np.zeros(3))
    F2 = FR @ FR
    if F2 < 1e-12:                      # μόνο ζεύγος
        return FR, M, None
    p = (M @ FR) / F2                   # βήμα του κοχλία
    rP = P + np.cross(FR, M) / F2       # σημείο του άξονα
    return FR, M, (p * np.sqrt(F2), p, rP)

# Παράδειγμα 5.2: φορέας OABC
FR, M, w = reduce([([0, 0, 4], [0, 3, 0]), ([3, 0, 4], [0, 0, -6]),
                   ([3, 2, 4], [-3, 2, -4])], couples=[[-4, 0, 0]])
print("5.2  F_R =", FR, " M_RO =", M)
# Παράδειγμα 5.5: κοχλίας
FR, M, (Mp, p, rP) = reduce([([0, 0, 2], [8, 0, 0]), ([3, 0, 0], [0, 6, 0]),
                             ([3, 2, 0], [0, 0, -4])])
print("5.5  M_par = %.2f kN.m, p = %.4f m, P =" % (Mp, p), rP.round(3))
# Παράδειγμα 5.3 στο επίπεδο (z = 0): τομή με τον άξονα x
s, c = np.sin(np.radians(60)), np.cos(np.radians(60))
FR, M, _ = reduce([([1, 0, 0], [0, -6, 0]), ([3, 0, 0], [4 * c, -4 * s, 0]),
                   ([5, 0, 0], [0, -8, 0]), ([8, 0, 0], [0, -3, 0])],
                  couples=[[0, 0, -10]])
print("5.3  x = M_z / F_y = %.2f m" % (M[2] / FR[1]))
