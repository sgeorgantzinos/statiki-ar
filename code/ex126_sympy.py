import sympy as sp
x, Ay, By, Q, M = sp.symbols("x A_y B_y Q M")

# Βήμα 1: αντιδράσεις (ΣFy = 0, ΣM_A = 0)
R = sp.solve([Ay + By - 8*4 - 10,
              4*By - 8*4*2 - 10*6], [Ay, By])
print("Βήμα 1:", R)

# Βήματα 2-4: τομή σε θέση x, αριστερό μέρος, ισορροπία
tm = {
 "AB": ((0, 4), [R[Ay] - 8*x - Q,                 # ΣFy = 0
                 M - R[Ay]*x + 8*x*x/2]),         # ΣM = 0 στην τομή
 "BC": ((4, 6), [R[Ay] - 32 + R[By] - Q,
                 M - R[Ay]*x + 32*(x - 2) - R[By]*(x - 4)]),
}
f = {}
for k, (rng, eqs) in tm.items():
    s = sp.solve(eqs, [Q, M])
    f[k] = (rng, sp.expand(s[Q]), sp.expand(s[M]))
    print(f"Βήμα 4, {k} {rng}: Q =", f[k][1], ",  M =", f[k][2])

# Βήμα 5: ακρότατο όπου dM/dx = 0, τιμές στα άκρα
(a, b), Qab, Mab = f["AB"]
xm = sp.solve(sp.diff(Mab, x), x)[0]
print("Βήμα 5: x =", xm, " M_max =", Mab.subs(x, xm), " M_B =", Mab.subs(x, 4))

# Βήμα 6: έλεγχος dM/dx = Q και M = 0 στο ελεύθερο άκρο
for k, (rng, Qk, Mk) in f.items():
    assert sp.simplify(sp.diff(Mk, x) - Qk) == 0
print("Βήμα 6: dM/dx = Q σε όλα τα τμήματα, M(6) =", f["BC"][2].subs(x, 6))
