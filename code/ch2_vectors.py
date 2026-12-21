import numpy as np

# Βήμα 1 του Παραδείγματος 2.10: σημεία σε m, τάσεις σε kN
A = np.array([0, 0, 8.0])
B = np.array([4, -3, 0.0])
C = np.array([-2, 5, 0.0])
T_AB, T_AC = 5.0, 6.0

# Βήμα 3: F = F u, με u = r / |r|
def force(F, P, Q):
    r = Q - P
    return F * r / np.linalg.norm(r)

T1 = force(T_AB, A, B)
T2 = force(T_AC, A, C)
R = T1 + T2
FR = np.linalg.norm(R)
ang = np.degrees(np.arccos(R / FR))
print("T1 =", T1.round(2), " T2 =", T2.round(2))
print("FR =", R.round(2), f"|FR| = {FR:.2f} kN")
print("γωνίες =", ang.round(2))

# Βήμα 6: έλεγχος, το άθροισμα των cos² των γωνιών είναι 1
print("έλεγχος:", round(float(np.sum((R / FR)**2)), 6))
