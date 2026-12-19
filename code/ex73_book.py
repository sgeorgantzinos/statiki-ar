# Παράδειγμα 7.3: καταπακτή με δύο έδρανα και καλώδιο, τα 6 βήματα σε κώδικα
import sympy as sp
V, h = sp.Matrix, sp.Rational(1, 2)
# Βήμα 1: άγνωστοι του ΔΕΣ (έδρανο A: 2, ωστικό έδρανο B: 3, καλώδιο: 1)
Ay, Az, Bx, By, Bz, T = sp.symbols("A_y A_z B_x B_y B_z T")
# Βήμα 2: συντεταγμένες των σημείων (m)
A, B, C = V([h, 0, 0]), V([5*h, 0, 0]), V([3, 2, 0])
E, G = V([1, 0, 1]), V([3*h, 1, 0])
# Βήμα 3: οι δυνάμεις ως καρτεσιανά διανύσματα (kN)
u_CE = (E - C) / (E - C).norm()            # μοναδιαίο κατά το καλώδιο
F_A, F_B = V([0, Ay, Az]), V([Bx, By, Bz])
F_T, W = T * u_CE, V([0, 0, -6])
# Βήμα 4: ΣF = 0 και ΣM_A = Σ r x F = 0
SF = F_A + F_B + F_T + W
SM = (B - A).cross(F_B) + (C - A).cross(F_T) + (G - A).cross(W)
# Βήμα 5: επίλυση των έξι εξισώσεων
sol = sp.solve(list(SF) + list(SM), [Ay, Az, Bx, By, Bz, T], dict=True)[0]
print("Αποτελέσματα:", sol)
# Βήμα 6: έλεγχος με ροπές ως προς άλλο σημείο, το C
SM_C = (A - C).cross(F_A) + (B - C).cross(F_B) + (G - C).cross(W)
print("ΣM_C =", list(SM_C.subs(sol)))
# Συντόμευση: ροπή ως προς τον άξονα των εδράνων (μόνο T και W)
M_x = V([1, 0, 0]).dot((C - A).cross(F_T) + (G - A).cross(W))
print("M_x = 0  =>  T =", sp.solve(M_x, T))
# Έλεγχος με τη βιβλιοθήκη του βιβλίου (Παράρτημα Γ)
from statiki3d import Body3D
b = Body3D().point("A", .5, 0, 0).point("B", 2.5, 0, 0).point("C", 3, 2, 0).point("G", 1.5, 1, 0)
b.bearing("A", "x").thrust("B", "x").cable("C", (1, 0, 1), "T").force("G", (0, 0, -6))
print("statiki3d:", {k: round(v, 3) for k, v in b.solve().items() if k[0] != "_"})
