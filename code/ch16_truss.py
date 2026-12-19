# Κεφ. 16: επίπεδο δικτύωμα με τη μέθοδο δυσκαμψίας (numpy)
import numpy as np

def truss(nodes, bars, EA, fixed, loads):
    n = len(nodes); K = np.zeros((2*n, 2*n)); data = []
    for (i, j), ea in zip(bars, EA):
        (x1, y1), (x2, y2) = nodes[i], nodes[j]
        L = np.hypot(x2 - x1, y2 - y1); c, s = (x2 - x1)/L, (y2 - y1)/L
        t = np.array([-c, -s, c, s]); dof = [2*i, 2*i+1, 2*j, 2*j+1]
        K[np.ix_(dof, dof)] += ea/L*np.outer(t, t)          # συναρμολόγηση
        data.append((ea/L, t, dof))
    F = np.zeros(2*n)
    for d, v in loads.items(): F[d] = v
    free = [d for d in range(2*n) if d not in fixed]
    u = np.zeros(2*n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    N = [k*t @ u[dof] for k, t, dof in data]                # δύναμη ράβδου
    R = K @ u - F                                            # αντιδράσεις
    return K[np.ix_(free, free)], u, N, R

# Παράδειγμα 16.10: στηρίξεις A(-2,3), B(0,3), C(3,3), κόμβος D(0,0)
nodes = [(-2, 3), (0, 3), (3, 3), (0, 0)]
bars = [(0, 3), (1, 3), (2, 3)]
EA = [200e9*600e-6]*3                                        # N
Kff, u, N, R = truss(nodes, bars, EA, fixed=[0, 1, 2, 3, 4, 5],
                     loads={6: 10e3, 7: -50e3})              # 10 kN δεξιά, 50 kN κάτω
print("Kff (MN/m) =\n", np.round(Kff/1e6, 2))
print("u_D, v_D (mm) =", np.round(u[6:]*1e3, 3))
for name, n in zip(["AD", "BD", "CD"], N):
    print(f"N_{name} = {n/1e3:7.2f} kN", "εφελκυσμός" if n > 0 else "θλίψη")
print("Rx, Ry (kN):", np.round(R[:6].reshape(3, 2)/1e3, 2).tolist())
print("Έλεγχος ΣFx, ΣFy:", round((R[0::2][:3].sum() + 10e3)/1e3, 6), round((R[1::2][:3].sum() - 50e3)/1e3, 6))
