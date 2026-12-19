import numpy as np
from scipy.optimize import brentq

k, L, W = 500.0, 1.0, 5 * 9.81      # N/m, m, N (Παράδειγμα 3.9)

def f(d):
    """Υπόλοιπο της ΣFy = 0 για βύθιση d (m)."""
    Lc = np.hypot(L, d)               # μήκος κάθε ελατηρίου
    Fs = k * (Lc - L)                 # δύναμη ελατηρίου, F = k s
    return 2 * Fs * d / Lc - W        # 2 F sinθ - W

d = brentq(f, 1e-6, 2.0)            # ρίζα ανάμεσα σε 0 και 2 m
Lc = np.hypot(L, d)
print(f"d = {d*1000:.2f} mm, F_s = {k*(Lc-L):.2f} N, "
      f"θ = {np.degrees(np.arctan(d/L)):.2f}°")
print("έλεγχος f(d) =", round(f(d), 9))
