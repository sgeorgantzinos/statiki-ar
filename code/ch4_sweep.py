import numpy as np
import matplotlib.pyplot as plt

# Θέμα 4.Θ1: ροπή ως προς O της F = 600 N στο A(0,4; 0,3) υπό γωνία θ
x, y, F = 0.4, 0.3, 600.0
th = np.radians(np.arange(0, 360.1, 0.1))
M = x * F * np.sin(th) - y * F * np.cos(th)        # M = x Fy - y Fx
k = np.argmax(M)
print(f"M_max = {M[k]:.2f} N.m για θ = {np.degrees(th[k]):.1f}°")
z = np.where(np.diff(np.sign(M)))[0]
print("M = 0 για θ ≈", np.degrees(th[z]).round(1))
plt.plot(np.degrees(th), M); plt.xlabel("θ (°)"); plt.ylabel("M_O (N.m)")
plt.grid(); plt.savefig("ch4_sweep.png", dpi=150)
