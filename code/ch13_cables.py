# Κεφ. 13: καλώδια — πολυγωνικό με το θεώρημα του καλωδίου και αλυσοειδής με διχοτόμηση
from math import cosh, sinh, asinh, sqrt

def bisect(f, a, b, tol=1e-10):
    fa = f(a)
    while b - a > tol:
        m = (a + b) / 2
        if fa * f(m) <= 0: b = m
        else: a, fa = m, f(m)
    return (a + b) / 2

# 1. Πολυγωνικό καλώδιο (Παράδειγμα 13.1): d(x) = M0(x) / H
L, loads = 12.0, [(3, 20.0), (8, 30.0)]          # (x, P) σε m, kN
RA = sum(P * (L - x) for x, P in loads) / L
M0 = lambda x: RA * x - sum(P * (x - xi) for xi, P in loads if xi < x)
H = M0(3) / 2.0                                  # το Γ είναι 2 m κάτω από τις στηρίξεις
ys = [0] + [-M0(x) / H for x, _ in loads] + [0]
xs = [0] + [x for x, _ in loads] + [L]
T = [H * sqrt(1 + ((ys[i+1] - ys[i]) / (xs[i+1] - xs[i]))**2) for i in range(3)]
print(f"H = {H:.2f} kN, y = {[round(y, 3) for y in ys]}, T = {[round(t, 2) for t in T]}")

# 2. Αλυσοειδής με δοσμένο μήκος (Παράδειγμα 13.6): 2c sinh(L/2c) = s
Lc, s, w0 = 16.0, 20.0, 50.0
c = bisect(lambda c: 2 * c * sinh(Lc / (2 * c)) - s, Lc / 600, 1e4)
h = c * (cosh(Lc / (2 * c)) - 1)
print(f"c = {c:.3f} m, H = {w0 * c:.1f} N, h = {h:.3f} m, Tmax = {w0 * (c + h):.1f} N")

# 3. Άνισες στηρίξεις και δοσμένο μήκος (Παράδειγμα 13.10)
L3, dy, s3, w3 = 80.0, 15.0, 90.0, 25.0
def shape(c):                                    # x0: θέση του χαμηλότερου σημείου
    x0 = L3 / 2 - c * asinh(dy / (2 * c * sinh(L3 / (2 * c))))
    return x0, c * (sinh((L3 - x0) / c) + sinh(x0 / c))   # μήκος
c3 = bisect(lambda c: shape(c)[1] - s3, L3 / 600, 1e4)
x0 = shape(c3)[0]; yA = c3 * (cosh(x0 / c3) - 1)        # βέλος κάτω από την A
print(f"H = {w3 * c3:.1f} N, x0 = {x0:.2f} m, hA = {yA:.2f} m, "
      f"TA = {w3 * (c3 + yA):.1f} N, TB = {w3 * (c3 + yA + dy):.1f} N")
