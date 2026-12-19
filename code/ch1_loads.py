def strip_load(gamma, t, finish, live, b=1.0):
    """Φορτίο λωρίδας πλάκας [kN/m] από ειδικό βάρος [kN/m3], πάχος [m],
    επικάλυψη και κινητό [kN/m2] και πλάτος λωρίδας b [m]."""
    q_tot = gamma * t + finish + live      # kN/m2
    return q_tot * b                       # kN/m, w = q b

w = strip_load(25, 0.15, 1.2, 4.0)         # Παράδειγμα 1.6
P, L, length = 1.0, 1.5, 4.0
F = (w * L + P) * length
print(f"w = {w:.2f} kN/m, F = {F:.2f} kN")
# έλεγχος: όλο το εμβαδόν μαζί
print(f"έλεγχος: {(25*0.15 + 1.2 + 4.0)*L*length + P*length:.2f} kN")
