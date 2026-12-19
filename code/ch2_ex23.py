import numpy as np

# Παράδειγμα 2.8: τρεις δυνάμεις στο επίπεδο, σε kN
def polar(F, theta_deg):
    t = np.radians(theta_deg)
    return F * np.array([np.cos(t), np.sin(t)])

F1 = polar(6, 30)
F2 = polar(4, 135)
F3 = 5 * np.array([3/5, -4/5])      # κλίση 3-4-5 προς τα κάτω δεξιά

R = F1 + F2 + F3                     # Βήμα 5: άθροισμα συνιστωσών
print("FR =", R.round(2), "kN")
print(f"|FR| = {np.linalg.norm(R):.2f} kN, θ = {np.degrees(np.arctan2(R[1], R[0])):.2f}°")
