import numpy as np
from scipy.optimize import brentq

k, L, W = 500.0, 1.0, 5 * 9.81      # N/m, m, N του Παραδείγματος 3.9

def f(d):
    """Υπόλοιπο της ΣFy = 0 για βύθιση d (m)."""
    Lc = np.hypot(L, d)               # μήκος κάθε ελατηρίου
    Fs = k * (Lc - L)                 # δύναμη ελατηρίου, F = k s
    return 2 * Fs * d / Lc - W        # 2 F sin(theta) - W

d = brentq(f, 1e-6, 2.0)            # [0, 2] m· και το 0 θα έκανε: f(0)=-W<0
Lc = np.hypot(L, d)
print(f"δ = {d*1000:.2f} mm, F_s = {k*(Lc-L):.2f} N, "
      f"θ = {np.degrees(np.arctan(d/L)):.2f}°")
print("έλεγχος f(δ) =", round(f(d), 9))
