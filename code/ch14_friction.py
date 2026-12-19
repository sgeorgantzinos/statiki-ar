# Κεφ. 14: τριβή — έλεγχος όλων των πιθανών κινήσεων και επιλογή της πρώτης που συμβαίνει
from math import pi, exp, atan, tan, degrees

# Παράδειγμα 14.17: A (400 N, 0,3 x 0,6 m) πάνω στο B (600 N), P στην κορυφή του A
WA, WB, b, h = 400.0, 600.0, 0.3, 0.6
mu_AB, mu_fl = 0.4, 0.15
cases = {
    "ολίσθηση A πάνω στο B":   mu_AB * WA,          # B ακίνητο
    "ολίσθηση A+B στο δάπεδο": mu_fl * (WA + WB),   # A, B μαζί
    "ανατροπή του A":          WA * (b / 2) / h,    # N_A στην ακμή, ΣM = 0
}
for name, P in cases.items():
    print(f"{name:26s} P = {P:6.1f} N")
first = min(cases, key=cases.get)
print("Συμβαίνει πρώτα:", first, f"(P = {cases[first]:.1f} N)")

# Έλεγχος: για την P αυτή οι άλλες επιφάνειες δεν φτάνουν το όριο
P = cases[first]
print(f"τριβή A-B: {P:.1f} <= {mu_AB*WA:.1f} N,  δάπεδο: {P:.1f} <= {mu_fl*(WA+WB):.1f} N")

# Κοχλίας (Παράδειγμα 14.9) και δέστρα (Παράδειγμα 14.10)
W, r, l, mu, arm = 20e3, 0.010, 0.004, 0.2, 0.3
th, phi = atan(l / (2 * pi * r)), atan(mu)
print(f"κοχλίας: θ = {degrees(th):.2f}°, φ = {degrees(phi):.2f}°, "
      f"F_ανύψ = {W*r*tan(th+phi)/arm:.1f} N, F_καθ = {W*r*tan(phi-th)/arm:.1f} N")
print(f"δέστρα: T1 = {2000/exp(0.3*3*pi):.1f} N για T2 = 2000 N")
