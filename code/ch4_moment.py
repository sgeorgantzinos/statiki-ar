import numpy as np

def moment(r, F):
    """Ροπή της F (στο σημείο r) ως προς την αρχή: M = r x F."""
    return np.cross(r, F)

def moment_axis(P, Q, r, F):
    """Ροπή της F (στο r) ως προς τον άξονα PQ: u . ((r-P) x F)."""
    P, Q, r = (np.asarray(v, float) for v in (P, Q, r))
    u = (Q - P) / np.linalg.norm(Q - P)
    Ma = u @ np.cross(r - P, F)
    return Ma, Ma * u                    # βαθμωτό και διάνυσμα

# Παράδειγμα 4.5: σωληνωτός φορέας
F = 200 * np.array([2, -3, 6]) / 7
print("M_O =", moment([0.3, 0.4, -0.2], F).round(2), "N.m")
print("M_A =", moment(np.array([0.3, 0.4, -0.2]) - [0, 0.4, 0], F).round(2))
print("M_O . F =", round(moment([0.3, 0.4, -0.2], F) @ F, 9))

# Παράδειγμα 4.7: ροπή ως προς τον άξονα OA
Ma, Mv = moment_axis([0, 0, 0], [3, 4, 0], [3, 0, 2], [-2, 1, 5])
print("M_OA =", round(Ma, 2), "kN.m  διάνυσμα", Mv.round(2) + 0.0)
Ma2, _ = moment_axis([3, 4, 0], [0, 0, 0], [3, 0, 2], [-2, 1, 5])
print("από το A, άξονας AO:", round(Ma2, 2))
