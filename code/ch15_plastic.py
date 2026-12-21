# Οριακή ανάλυση πλαισίου πύλης (Παράδειγμα 15.18)
Mp, L, h = 100.0, 6.0, 4.0        # kN·m, m, m
V0, H0 = 80.0, 40.0               # φορτία αναφοράς (kN)
# μηχανισμός: (έργο φορτίων ανά θ, έργο αρθρώσεων ανά θ)
mech = {"δοκού":     (V0*L/2,        4*Mp),
        "πλευρικός": (H0*h,          4*Mp),
        "σύνθετος":  (V0*L/2 + H0*h, 6*Mp)}
for name, (We, Wi) in mech.items():
    print(f"{name:10s} λ = {Wi/We:.3f}")
lam = min(Wi/We for We, Wi in mech.values())
V, H = lam*V0, lam*H0
# έλεγχος κάτω ορίου: στατική λύση με αρθρώσεις A, E, C, D
MC = ME = Mp
MB = 2*(V*L/4 - ME) - MC
QAB = (Mp - MB)/h; QDC = (Mp + Mp)/h
print(f"λc = {lam:.3f}, |MB| = {abs(MB):.1f} kN·m <= Mp")
print(f"ΣFx: {QAB:.1f} + {QDC:.1f} = {QAB+QDC:.1f} = H = {H:.1f} kN")
