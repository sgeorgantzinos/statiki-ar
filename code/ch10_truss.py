# Κεφ. 10: δικτύωμα με τη μέθοδο των κόμβων σε μορφή μητρώου
import numpy as np

def truss(nodes, members, supports, loads):
    """nodes: {όνομα: (x, y)}, members: [(a, b)], supports: {κόμβος: [(ux, uy), ...]},
    loads: {κόμβος: (Px, Py)}. Επιστρέφει δυνάμεις ράβδων (+ εφελκυσμός) και αντιδράσεις."""
    names = list(nodes); i = {n: k for k, n in enumerate(names)}
    cols = []
    for a, b in members:                       # στήλη ράβδου: μοναδιαίο διάνυσμα από τον κόμβο προς τον άλλο
        e = np.subtract(nodes[b], nodes[a]); e = e / np.linalg.norm(e)
        c = np.zeros(2 * len(names)); c[2*i[a]:2*i[a]+2] = e; c[2*i[b]:2*i[b]+2] = -e
        cols.append(c)
    R = [(n, u) for n, dirs in supports.items() for u in dirs]
    for n, u in R:                             # στήλη αντίδρασης
        c = np.zeros(2 * len(names)); c[2*i[n]:2*i[n]+2] = u; cols.append(c)
    A = np.array(cols).T                       # 2j x (m + r)
    if A.shape[0] != A.shape[1] or np.linalg.matrix_rank(A) < A.shape[1]:
        raise ValueError(f"m + r = {A.shape[1]}, 2j = {A.shape[0]}: όχι στατικά ορισμένο ή κινητό")
    P = np.zeros(2 * len(names))
    for n, f in loads.items(): P[2*i[n]:2*i[n]+2] = f
    x = np.linalg.solve(A, -P)                 # ΣF = 0 σε κάθε κόμβο
    return dict(zip(members, x[:len(members)])), list(zip(R, x[len(members):]))

# Παράδειγμα 10.2: Pratt 4 x 4 m, ύψος 3 m, 20 kN στα L1, L2, L3
N = {"L0": (0, 0), "L1": (4, 0), "L2": (8, 0), "L3": (12, 0), "L4": (16, 0),
     "U1": (4, 3), "U2": (8, 3), "U3": (12, 3)}
M = [("L0","L1"), ("L1","L2"), ("L2","L3"), ("L3","L4"), ("U1","U2"), ("U2","U3"),
     ("L0","U1"), ("U3","L4"), ("U1","L1"), ("U2","L2"), ("U3","L3"), ("U1","L2"), ("U3","L2")]
S = {"L0": [(1, 0), (0, 1)], "L4": [(0, 1)]}
F, R = truss(N, M, S, {"L1": (0, -20), "L2": (0, -20), "L3": (0, -20)})
for (a, b), v in F.items():
    print(f"{a}{b:<3} {abs(v):7.2f} kN {'Ε' if v > 1e-9 else ('Θ' if v < -1e-9 else '0')}")
print("Αντιδράσεις:", ", ".join(f"{n}{u}: {v:.2f}" for (n, u), v in R))

# Κινητό φορτίο 40 kN στα L1, L2, L3: ποια θέση δίνει τη μέγιστη δύναμη στη διαγώνιο U1L2;
for n in ("L1", "L2", "L3"):
    F, _ = truss(N, M, S, {n: (0, -40)})
    print(f"φορτίο στο {n}: U1L2 = {F[('U1', 'L2')]:6.2f} kN")
