# Κεφ. 8: κεντροειδή με τον υπολογιστή
import math

# 1. Σύνθετη επιφάνεια με πίνακα, Παράδειγμα 8.7: (A, x~, y~), οπές με A < 0
parts = [(240 * 160, 120, 80),                 # ορθογώνιο
         (120 * 160 / 2, 240 + 120 / 3, 160 / 3),  # τρίγωνο
         (-math.pi * 40**2, 80, 80)]           # οπή
A = sum(a for a, _, _ in parts)
xb = sum(a * x for a, x, _ in parts) / A
yb = sum(a * y for a, _, y in parts) / A
print(f"Παρ. 8.7: A = {A:.0f} mm2, x = {xb:.2f} mm, y = {yb:.2f} mm")

# 2. Κανόνας Simpson για μετρημένη καμπύλη y(x), n άρτιο
def simpson(f, h):
    n = len(f) - 1
    return h / 3 * (f[0] + f[-1] + 4 * sum(f[1:n:2]) + 2 * sum(f[2:n:2]))

def centroid(xs, ys):
    h = xs[1] - xs[0]
    A = simpson(ys, h)
    Qy = simpson([x * y for x, y in zip(xs, ys)], h)       # ∫ x y dx
    Qx = simpson([y * y / 2 for y in ys], h)                # ∫ y^2/2 dx
    return A, Qy / A, Qx / A

# έλεγχος με το Παράδειγμα 8.1 (y = x^2, 0..2): ακριβές 2,667 / 1,5 / 1,2
for n in (4, 8, 16):
    xs = [2 * i / n for i in range(n + 1)]
    A, xc, yc = centroid(xs, [x * x for x in xs])
    print(f"y=x^2, n={n:2d}: A = {A:.4f}, x = {xc:.4f}, y = {yc:.4f}")

# 3. Διατομή ρέματος από μετρήσεις βάθους κάθε 1 m (m)
xs = [0, 1, 2, 3, 4, 5, 6, 7, 8]
d = [0, 0.8, 1.5, 1.9, 2.1, 2.0, 1.6, 0.9, 0]
A, xc, yc = centroid(xs, d)
print(f"Ρέμα: A = {A:.3f} m2, x = {xc:.3f} m, βάθος κεντροειδούς = {yc:.3f} m")
print(f"Υδροστατική δύναμη στο φράγμα της διατομής: F = 9,81*{yc:.3f}*{A:.3f} = {9.81 * yc * A:.2f} kN")
