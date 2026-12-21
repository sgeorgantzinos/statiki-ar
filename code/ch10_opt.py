import numpy as np
from scipy.optimize import minimize_scalar

# Παράδειγμα 10.14: πρόβολος δύο ράβδων, P στο άκρο, άνοιγμα a
f = lambda t: (1 + np.cos(t)**2) / (np.sin(t) * np.cos(t))   # V*σ/(P a)
r = minimize_scalar(f, bounds=(0.1, 1.5), method="bounded")
print(f"θ_opt = {np.degrees(r.x):.2f}°, Vσ/(Pa) = {r.fun:.3f}, h/a = {np.tan(r.x):.3f}")
for deg in (30, 45, 60):
    print(f"  θ = {deg}°: Vσ/(Pa) = {f(np.radians(deg)):.3f}")

# Καλώδιο: όγκος ~ T_max * μήκος, n = f/L
g = lambda n: np.sqrt(1 + 16*n**2) * (1 + 8*n**2/3) / (8*n)
r = minimize_scalar(g, bounds=(0.02, 1.0), method="bounded")
print(f"καλώδιο: n_opt = f/L = {r.x:.3f}, g = {r.fun:.3f}, g(0,1) = {g(0.1):.3f}")
