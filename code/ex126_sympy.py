import sympy as sp
x, Ay, By, Q, M = sp.symbols("x A_y B_y Q M")

# Βήμα 1: αντιδράσεις
R = sp.solve([Ay + By - 32 - 10,              # ΣFy = 0
              4*By - 32*2 - 10*6], [Ay, By])  # ΣM_A = 0
print("Αντιδράσεις:", R)
A, B = R[Ay], R[By]

# Βήματα 2-4: τομή σε θέση x, ισορροπία του αριστερού μέρους
AB = sp.solve([A - 8*x - Q,                        # ΣFy = 0
               M - A*x + 8*x*x/2], [Q, M])         # ΣM στην τομή = 0
BC = sp.solve([A - 32 + B - Q,
               M - A*x + 32*(x - 2) - B*(x - 4)], [Q, M])
print("AB, 0 <= x <= 4:  Q =", AB[Q], "  M =", sp.expand(AB[M]))
print("BC, 4 <= x <= 6:  Q =", BC[Q], "  M =", sp.expand(BC[M]))

# Βήμα 5: ακρότατο όπου dM/dx = 0, τιμές στα άκρα
xm = sp.solve(sp.diff(AB[M], x), x)[0]
print("x =", xm, " Mmax =", AB[M].subs(x, xm), " MB =", AB[M].subs(x, 4))

# Βήμα 6: έλεγχος (πρέπει να τυπωθούν μηδενικά)
print("dM/dx-Q:", sp.simplify(sp.diff(AB[M], x) - AB[Q]),
      sp.simplify(sp.diff(BC[M], x) - BC[Q]), " M(6):", BC[M].subs(x, 6))

# Χάραξη: Q και M από τις συναρτήσεις (θετική ροπή κάτω)
import numpy as np, matplotlib.pyplot as plt
fig, (a1, a2) = plt.subplots(2, 1, sharex=True)
for rng, F in (((0, 4), AB), ((4, 6), BC)):
    xs = np.linspace(*rng, 50)
    a1.plot(xs, sp.lambdify(x, F[Q])(xs) + 0*xs, "b")
    a2.plot(xs, sp.lambdify(x, F[M])(xs) + 0*xs, "m")
a2.invert_yaxis(); a1.set_ylabel("Q [kN]"); a2.set_ylabel("M [kNm]")
fig.savefig("nqm.png")
