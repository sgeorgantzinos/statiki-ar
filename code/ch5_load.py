import numpy as np
from scipy.integrate import quad, simpson

def resultant(w, a, b, n=None):
    """Συνισταμένη και θέση κατανεμημένου φορτίου w(x) στο [a, b].
    Με n: κανόνας Simpson σε n διαστήματα (π.χ. για μετρήσεις)."""
    if n is None:
        R = quad(w, a, b)[0]; M = quad(lambda x: x * w(x), a, b)[0]
    else:
        x = np.linspace(a, b, n + 1); R = simpson(w(x), x=x); M = simpson(x * w(x), x=x)
    return R, M / R

print("5.9   R = %.2f kN, x = %.2f m" % resultant(lambda x: 9 * (x / 4) ** 2, 0, 4))
print("5.9   Simpson 8:  R = %.2f, x = %.2f" % resultant(lambda x: 9 * (x / 4) ** 2, 0, 4, 8))
w = lambda x: 6 * np.exp(-x / 3)            # Άσκηση 5-73
for n in (2, 6, 20):
    print("5-73  Simpson %2d: R = %.4f kN" % ((n,) + resultant(w, 0, 6, n)[:1]))
print("5-73  ακριβές:   R = %.4f kN, x = %.4f m" % resultant(w, 0, 6))
