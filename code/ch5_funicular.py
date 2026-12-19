import numpy as np

def funicular(lines, F, pole, y0):
    """Σχοινοπολύγωνο: lines = σημεία των γραμμών δράσης, F = δυνάμεις,
    pole = πόλος, y0 = ύψος του πρώτου σημείου στη γραμμή της F1.
    Επιστρέφει την τομή x της συνισταμένης με τον άξονα x."""
    a = np.vstack([[0, 0], np.cumsum(F, axis=0)])       # κορυφές δυναμοπολυγώνου
    rays = a - pole                                       # ακτίνες 0..n
    def meet(p, d, q, e):                                 # τομή δύο ευθειών
        s = np.linalg.solve(np.column_stack([d, -e]), q - p)[0]
        return p + s * d
    S = [lines[0] + F[0] / np.linalg.norm(F[0]) * -y0]   # κορυφή στη γραμμή της F1
    for i in range(1, len(F)):
        S.append(meet(S[-1], rays[i], lines[i], F[i]))
    R = meet(S[0], rays[0], S[-1], rays[-1])              # πρώτη και τελευταία πλευρά
    return meet(R, a[-1], np.zeros(2), np.array([1.0, 0]))[0]

c, s = np.cos(np.radians(60)), np.sin(np.radians(60))
F = np.array([[0, -4], [-6 * c, -6 * s], [0, -3.0]])     # Παράδειγμα 5.6
lines = np.array([[1, 0], [3, 0], [5, 0.0]])
for pole in ([6, -5], [8, -2], [-7, -6]):
    x = funicular(lines, F, np.array(pole, float), 2.8)
    print("πόλος", pole, " ->  x_R = %.4f m" % x)
M = sum(r[0] * f[1] - r[1] * f[0] for r, f in zip(lines, F))
print("αναλυτικά: x_R = %.4f m" % (M / F[:, 1].sum()))
