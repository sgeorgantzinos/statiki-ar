# Κεφ. 11: πολυμελείς φορείς — 3 εξισώσεις ανά σώμα, ένα γραμμικό σύστημα
import numpy as np

def solve(bodies, unknowns, loads):
    """unknowns: [(όνομα, [(σώμα, (x, y), (ex, ey) ή 'M'), ...])]: κάθε άγνωστος με τα σημεία όπου δρα.
    loads: [(σώμα, (x, y), (Fx, Fy))]. Επιστρέφει {όνομα: τιμή}."""
    ib = {b: i for i, b in enumerate(bodies)}
    A = np.zeros((3 * len(bodies), len(unknowns))); P = np.zeros(3 * len(bodies))
    def put(v, b, p, e):
        i = 3 * ib[b]
        if e == "M": v[i + 2] += 1; return
        v[i] += e[0]; v[i + 1] += e[1]; v[i + 2] += p[0] * e[1] - p[1] * e[0]   # ροπή ως προς (0, 0)
    for j, (_, terms) in enumerate(unknowns):
        for b, p, e in terms: put(A[:, j], b, p, e)
    for b, p, F in loads: put(P, b, p, F)
    if A.shape[0] != A.shape[1] or np.linalg.matrix_rank(A) < A.shape[1]:
        raise ValueError("όχι στατικά ορισμένο ή κινητό")
    return dict(zip([u[0] for u in unknowns], np.linalg.solve(A, -P)))

def pin(name, p, b1, b2=None):      # άρθρωση: δύναμη στο b1, αντίθετη στο b2 (ή στήριξη)
    return [(name + k, [(b1, p, e)] + ([(b2, p, (-e[0], -e[1]))] if b2 else [])) for k, e in (("x", (1, 0)), ("y", (0, 1)))]

# Παράδειγμα 11.1: σκάλα με ελκυστήρα (εφελκυσμός θετικός)
u = (1.0, 0.0)                     # D(1,2) -> E(3,2)
U = pin("A", (0, 0), "AC") + [("By", [("BC", (4, 0), (0, 1))])] + pin("C", (2, 4), "AC", "BC") \
    + [("DE", [("AC", (1, 2), u), ("BC", (3, 2), (-u[0], -u[1]))])]
x = solve(["AC", "BC"], U, [("AC", (1.5, 3), (0, -12))])
print("11.1:", ", ".join(f"{k} = {v:.2f}" for k, v in x.items()))

# Παράδειγμα 11.8: τριαρθρωτό πλαίσιο, q = 5 kN/m στη ζύγωση, άνεμος 6 kN
U = pin("A", (0, 0), "L") + pin("B", (8, 0), "R") + pin("C", (4, 4), "R", "L")
x = solve(["L", "R"], U, [("L", (2, 4), (0, -20)), ("R", (6, 4), (0, -20)), ("L", (0, 4), (6, 0))])
print("11.8:", ", ".join(f"{k} = {v:.2f}" for k, v in x.items()))

# Παράδειγμα 11.11: παραβολικό τόξο, M(x) = M0(x) - H·y(x), φορτίο στο αριστερό μισό
L, f, q = 20.0, 5.0, 10.0
VA = q * L / 2 * (L - L / 4) / L; H = (VA * L / 2 - q * (L / 2) ** 2 / 2) / f
print(f"11.11: VA = {VA:.2f}, H = {H:.2f} kN")
for xx in (2.5, 5, 7.5, 10, 12.5, 15, 17.5):
    M0 = VA * xx - q * min(xx, L / 2) * (xx - min(xx, L / 2) / 2)
    y = 4 * f * xx * (L - xx) / L ** 2
    print(f"  x = {xx:5.1f}  y = {y:4.2f}  M0 = {M0:6.1f}  M = {M0 - H * y:6.1f} kNm")
