# Κεφ. 12: διαγράμματα με συναρτήσεις ιδιομορφίας (Macaulay) και περιβάλλουσα κινητού φορτίου
import numpy as np

def mac(x, a, n):
    """<x-a>^n: μηδέν πριν από το a, (x-a)^n μετά."""
    return np.where(x >= a, (x - a) ** n if n > 0 else 1.0, 0.0)

# Παράδειγμα 12.13: A άρθρωση (0), B κύλιση (6), w = 10 στο [1, 4], P = 15 στο 8
Ay, By = 12.5, 32.5
M = lambda x: Ay*x - 5*mac(x, 1, 2) + 5*mac(x, 4, 2) + By*mac(x, 6, 1)
Q = lambda x: Ay - 10*mac(x, 1, 1) + 10*mac(x, 4, 1) + By*mac(x, 6, 0)

x = np.linspace(0, 8, 8001)
print("Έλεγχος άκρου M(8) =", round(float(M(np.array(8.0))), 6))
i = np.argmax(M(x)); j = np.argmin(M(x))
print(f"M+max = {M(x)[i]:.2f} kNm στο x = {x[i]:.3f} m")
print(f"M-max = {M(x)[j]:.2f} kNm στο x = {x[j]:.3f} m")
m = M(x); k = np.where(m[1:-1] * m[2:] < 0)[0] + 1   # αλλαγή προσήμου της M
x0 = x[k] - m[k] * (x[k+1] - x[k]) / (m[k+1] - m[k])  # γραμμική παρεμβολή
print("M = 0 στο x =", np.round(x0, 3))

# Παράδειγμα 12.19: περιβάλλουσα κινητού P = 50 kN σε αμφιέρειστη L = 10, μόνιμο g = 5 kN/m
L, g, P = 10.0, 5.0, 50.0
xs = np.linspace(0, L, 201)
Menv = np.zeros_like(xs)
for a in np.linspace(0, L, 401):                   # το P σε κάθε θέση a
    Ma = g*xs*(L - xs)/2 + np.where(xs <= a, P*(L - a)*xs/L, P*a*(L - xs)/L)
    Menv = np.maximum(Menv, Ma)                     # κρατάμε το χειρότερο για κάθε x
print(f"Περιβάλλουσα: M(2) = {Menv[40]:.1f}, M(5) = {Menv[100]:.1f} kNm")
