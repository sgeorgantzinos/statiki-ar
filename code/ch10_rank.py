import numpy as np
from scipy.linalg import null_space

def eq_matrix(X, bars, sup):
    """Μητρώο ισορροπίας A: στήλες = ράβδοι και αντιδράσεις, γραμμές = 2j."""
    X = np.asarray(X, float); j = len(X)
    A = np.zeros((2*j, len(bars) + len(sup)))
    for k, (a, b) in enumerate(bars):
        e = (X[b] - X[a]) / np.linalg.norm(X[b] - X[a])
        A[2*a:2*a+2, k] += e; A[2*b:2*b+2, k] -= e
    for k, (n, d) in enumerate(sup):
        A[2*n + d, len(bars) + k] = 1.0
    return A

def count(A):
    rho = np.linalg.matrix_rank(A)
    s, mu = A.shape[1] - rho, A.shape[0] - rho
    return int(rho), int(s), int(mu)

# Παράδειγμα 10.13: δύο φατνώματα, διπλή διαγώνιος στο πρώτο
X = [(0,0), (3,0), (6,0), (0,3), (3,3), (6,3)]
bars = [(0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5),(0,4),(1,3)]
sup = [(0,0), (0,1), (2,1)]          # άρθρωση στο 0, κύλιση στο 2
A = eq_matrix(X, bars, sup)
print("m+r-2j =", A.shape[1] - A.shape[0], " (rho, s, mu) =", count(A))
S = null_space(A)[:, 0]; S /= S[7]    # κλίμακα: διαγώνιος 0-4 = +1
print("αυτοένταση:", np.round(S[:len(bars)], 3) + 0.0)
D = null_space(A.T)[:, 0]; D /= D[6]  # κλίμακα: u του κόμβου 3 = 1
print("μηχανισμός u, v:", np.round(D[0::2], 2) + 0.0, np.round(D[1::2], 2) + 0.0)

# Επίπεδο tensegrity: τετράγωνο με δύο διαγώνιες, χωρίς στηρίξεις
X = [(0,0), (1,0), (1,1), (0,1)]
bars = [(0,1),(1,2),(2,3),(3,0),(0,2),(1,3)]
A = eq_matrix(X, bars, [])
print("tensegrity (rho, s, mu) =", count(A))
S = null_space(A)[:, 0]; S /= S[0]
print("αυτοένταση:", np.round(S, 3) + 0.0)
