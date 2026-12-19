# Κεφ. 15: δυνατά έργα και ευστάθεια με συμβολικό υπολογισμό (sympy)
import sympy as sp
th = sp.symbols("theta")

# Παράδειγμα 15.1: δυνατό έργο = (γενικευμένη δύναμη)·δθ
a, W, P = sp.symbols("a W P", positive=True)
xC, yB = 2*a*sp.cos(th), a*sp.sin(th)
dU = -P*sp.diff(xC, th) - W*sp.diff(yB, th)      # P προς τα αριστερά, W προς τα κάτω
Psol = sp.solve(sp.Eq(dU, 0), P)[0]
print("P =", sp.simplify(Psol), "=", float(Psol.subs({W: 600, th: sp.pi/6})), "N")

# Παράδειγμα 15.14: V(θ) = ελατήριο + βάρος, ισορροπία και ευστάθεια
k, s0, Wb, L, h = 400, 0.5, 100, 1.0, 1.0
s = sp.sqrt(L**2 + h**2 - 2*L*h*sp.sin(th))       # μήκος ελατηρίου AB
V = sp.Rational(1, 2)*k*(s - s0)**2 + Wb*L/2*sp.sin(th)
dV, d2V = sp.diff(V, th), sp.diff(V, th, 2)
f, g = sp.lambdify(th, dV), sp.lambdify(th, d2V)
import numpy as np
qs = np.linspace(-1.55, 1.55, 3101); vals = f(qs)
for i in np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]:
    q = float(sp.nsolve(dV, th, qs[i]))
    print(f"ισορροπία θ = {np.degrees(q):.2f}°, V'' = {g(q):.1f} ->",
          "ευσταθής" if g(q) > 0 else "ασταθής")
