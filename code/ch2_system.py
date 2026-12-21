import numpy as np
import sympy as sp

# Παράδειγμα 2.18: σημεία σε m, βάρος σε kN
A, B, C = np.array([2, 3, 6.]), np.array([-6, 3, 6.]), np.array([3, -2, 6.])
W = 6.0
u = lambda r: r / np.linalg.norm(r)

# Βήμα 3: οι στήλες του πίνακα είναι τα μοναδιαία διανύσματα
U = np.column_stack([u(A), u(B), u(C)])
b = np.array([0, 0, W])
print("det =", round(np.linalg.det(U), 4))
T = np.linalg.solve(U, b)               # Βήμα 5
print("T_A, T_B, T_C =", T.round(3), "kN")

# Βήμα 6: ανεξάρτητος έλεγχος, ακριβής λύση με sympy
TA, TB, TC = sp.symbols("T_A T_B T_C")
Us = sp.Matrix([[sp.Rational(2,7), -sp.Rational(6,9), sp.Rational(3,7)],
                [sp.Rational(3,7),  sp.Rational(3,9), -sp.Rational(2,7)],
                [sp.Rational(6,7),  sp.Rational(6,9),  sp.Rational(6,7)]])
sol = sp.solve(Us * sp.Matrix([TA, TB, TC]) - sp.Matrix([0, 0, 6]), [TA, TB, TC])
print(sol)
