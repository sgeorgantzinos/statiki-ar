"""
paradeigmata.py - Παραδείγματα και αυτόματοι έλεγχοι του statiki.py.

Κάθε παράδειγμα συγκρίνεται με γνωστή αναλυτική λύση. Εκτέλεση:
    python paradeigmata.py
Τα διαγράμματα N, Q, M αποθηκεύονται ως PNG στον ίδιο φάκελο.
"""
import math
import os

from statiki import Beam, Truss, force

HERE = os.path.dirname(os.path.abspath(__file__))
ok_all = True


def check(label, got, expected, tol=1e-3):
    global ok_all
    good = abs(got - expected) <= tol * max(1.0, abs(expected))
    ok_all &= good
    print(f"    [{'OK ' if good else 'ΛΑΘΟΣ'}] {label}: {got:.3f} (αναμενόμενο {expected:.3f})")


print("\n=== Π1. Αμφιέρειστη δοκός με ομοιόμορφο φορτίο w = 10 kN/m, L = 6 m ===")
b = Beam(6).support("A", 0, "pin").support("B", 6, "roller").distributed(0, 6, 10)
r = b.solve()
check("Ay = wL/2", r["Ay"], 30)
check("By = wL/2", r["By"], 30)
check("M(3) = wL²/8", b.internal(3)[2], 45)
check("Q(0) = wL/2", b.internal(0)[1], 30)
b.plot(os.path.join(HERE, "P1_NQM.png"), "Π1: αμφιέρειστη, w = 10 kN/m")

print("\n=== Π2. Πρόβολος με τριγωνικό φορτίο 0 -> 6 kN/m, L = 4 m ===")
b = Beam(4).support("A", 0, "fixed").distributed(0, 4, 0, 6)
r = b.solve()
check("Ay = w0·L/2", r["Ay"], 12)
check("MA = (w0·L/2)(2L/3)", r["MA"], 32)
check("M(0) = -32 (αρνητική, εφελκυσμός πάνω)", b.internal(0)[2], -32)
b.plot(os.path.join(HERE, "P2_NQM.png"), "Π2: πρόβολος, τριγωνικό φορτίο")

print("\n=== Π3. Αμφιέρειστη δοκός με ζεύγος 8 kNm (↺) στο μέσο, L = 4 m ===")
b = Beam(4).support("A", 0, "pin").support("B", 4, "roller").couple(2, 8)
r = b.solve()
check("Ay", r["Ay"], 2)
check("By", r["By"], -2)
check("M αμέσως αριστερά του ζεύγους", b.internal(2 - 1e-9)[2], 4)
check("M αμέσως δεξιά του ζεύγους (άλμα -8)", b.internal(2)[2], -4)

print("\n=== Π4. Δοκός με κεκλιμένη δύναμη σε έκκεντρο (δομή Hibbeler, Παρ. 5.5) ===")
# Κύλιση στο A (x = 0), άρθρωση στο B (x = 7). Δύναμη 0.6 kN υπό 45° προς τα
# κάτω-δεξιά στο x = 2, εφαρμοσμένη 0.2 m πάνω από τον άξονα, 0.1 kN στο x = 5,
# 0.2 kN στο x = 7. Αναμενόμενα: Bx = -0.424 (προς τα αριστερά), Ay = 0.319, By = 0.405.
Fx, Fy = force(0.6, -45)
b = (Beam(7).support("A", 0, "roller").support("B", 7, "pin")
     .point_load(2, Fx, Fy, y=0.2).point_load(5, Fy=-0.1).point_load(7, Fy=-0.2))
r = b.solve()
check("Bx", r["Bx"], -0.6 * math.cos(math.radians(45)))
Ay = (0.1 * 2 + 0.6 * math.sin(math.radians(45)) * 5
      - 0.6 * math.cos(math.radians(45)) * 0.2) / 7
check("Ay", r["Ay"], Ay)
check("By", r["By"], 0.6 * math.sin(math.radians(45)) + 0.1 + 0.2 - Ay)

print("\n=== Π5. Τριγωνικό δικτύωμα, άνοιγμα 2 m, ύψος 1 m, P = 10 kN στην κορυφή ===")
t = (Truss().node("A", 0, 0).node("B", 2, 0).node("C", 1, 1)
     .member("A", "B").member("A", "C").member("B", "C")
     .support("A", "pin").support("B", "roller_y").load("C", Fy=-10))
f = t.solve()
check("AB = +P/2 (εφελκυσμός)", f["AB"], 5)
check("AC = -P/(2 sin45°) (θλίψη)", f["AC"], -10 / (2 * math.sin(math.radians(45))))
check("RAy = P/2", f["RAy"], 5)

print("\n=== Π6. Δικτύωμα Pratt 4 φατνωμάτων (3 m), ύψος 3 m, 10 kN σε κάθε κάτω κόμβο ===")
# Έλεγχος με τομή Ritter στο 2ο φάτνωμα: η άνω ράβδος ως προς τον κάτω κόμβο L2.
t = Truss()
for k in range(5):
    t.node(f"L{k}", 3 * k, 0)
for k in range(1, 4):
    t.node(f"U{k}", 3 * k, 3)
for k in range(4):
    t.member(f"L{k}", f"L{k+1}")
for k in range(1, 3):
    t.member(f"U{k}", f"U{k+1}")
for k in range(1, 4):
    t.member(f"L{k}", f"U{k}")
t.member("L0", "U1").member("U3", "L4")      # ακραίες διαγώνιοι
t.member("U1", "L2").member("U3", "L2")      # διαγώνιοι Pratt
t.support("L0", "pin").support("L4", "roller_y")
for k in (1, 2, 3):
    t.load(f"L{k}", Fy=-10)
f = t.solve()
# Ritter: ΣM ως προς L2: RA·6 - 10·3 + F_U1U2·3 = 0, με RA = 15 kN
check("U1U2 (Ritter) = -(15·6 - 10·3)/3", f["U1U2"], -(15 * 6 - 10 * 3) / 3)
check("L1L2 (Ritter ως προς U1) = 15·3/3", f["L1L2"], 15)
check("L2U2 (ράβδος μηδενικής δύναμης, κόμβος U2)", f["L2U2"], 0)

print("\n" + ("ΟΛΟΙ οι έλεγχοι πέρασαν." if ok_all else "ΚΑΠΟΙΟΣ έλεγχος απέτυχε."))
