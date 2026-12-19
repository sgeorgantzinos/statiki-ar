# Κεφ. 6: κινητό φορτίο στον γερανό τοίχου και ανατροπή γερανού σε ράγες
import numpy as np

# Γερανός τοίχου (Παρ. 6.5): ΣM_A = 0 -> 2,4 T = 2*2 + 12 x
L, W, P, Tall = 4.0, 2.0, 12.0, 20.0
arm = 4 * 0.6                     # μοχλοβραχίονας της T ως προς το A
for x in np.linspace(0, L, 5):
    T = (W * L / 2 + P * x) / arm
    print(f"x = {x:4.1f} m   T = {T:6.2f} kN")
print(f"x_max για T = {Tall} kN: {(Tall * arm - W * L / 2) / P:.3f} m")

# Γερανός σε ράγες (Θέμα 6.Θ2): A στο 0, B στο 3 m
def reactions(P, Wc):
    By = (60 * 1.2 + P * 7 - Wc * 1.5) / 3
    Ay = 60 + P + Wc - By
    return Ay, By

def bisect(f, a, b, tol=1e-8):
    fa = f(a)
    while b - a > tol:
        m = 0.5 * (a + b)
        if fa * f(m) <= 0: b = m
        else: a, fa = m, f(m)
    return 0.5 * (a + b)

Wmin = bisect(lambda Wc: reactions(40, Wc)[0], 0, 200)   # φορτωμένος: A_y >= 0
Wmax = bisect(lambda Wc: reactions(0, Wc)[1], 0, 200)    # άφορτος:   B_y >= 0
print(f"αντίβαρο: {Wmin:.2f} <= W <= {Wmax:.2f} kN")
print("P = 40, W = 30:", [round(r, 2) for r in reactions(40, 30)])
