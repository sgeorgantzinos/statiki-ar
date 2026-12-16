"""statiki3d.py - Ισορροπία στερεού στον χώρο (Κεφάλαιο 7, Παράρτημα Γ).

Ίδια λογική με τα έξι βήματα του κεφαλαίου:
  1. ΔΕΣ: κάθε στήριξη δίνει τους αγνώστους του Πίνακα 7.1
  2. συντεταγμένες σημείων
  3. κάθε δύναμη ως καρτεσιανό διάνυσμα (καλώδιο: T * μοναδιαίο)
  4. ΣF = 0 και ΣM_O = Σ r x F + ΣM = 0  (6 εξισώσεις)
  5. επίλυση, με έλεγχο ορισιμότητας (βαθμός του συστήματος)
  6. έλεγχος: ροπές ως προς δεύτερο σημείο

Παράδειγμα:
    b = Body3D()
    b.point("A", 0, 0, 0); b.point("B", 0, 4, 0)
    b.ball("A"); b.cable("B", to=(-3, 0, 4), name="T_C"); ...
    r = b.solve()
"""
from fractions import Fraction
import numpy as np
import sympy as sp

AX = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}


def _vec(v):
    return sp.Matrix([sp.nsimplify(c, rational=True) for c in v])


def unit(v):
    """Μοναδιαίο διάνυσμα (ακριβές, με ρίζες)."""
    v = _vec(v)
    return v / sp.sqrt(v.dot(v))


class Body3D:
    def __init__(self, title=""):
        self.title = title
        self.pts = {}
        self.unknowns = []      # (σύμβολο, είδος 'F' ή 'M', σημείο, διάνυσμα κατεύθυνσης)
        self.forces = []        # (όνομα, σημείο, διάνυσμα)
        self.couples = []       # (όνομα, διάνυσμα)
        self.supports = []      # (είδος, σημείο, επιπλέον)
        self.members = []       # για τα σχήματα: [(σημείο, σημείο), ...]
        self.plates = []        # για τα σχήματα: [[σημεία], ...]

    # ---------- γεωμετρία ----------
    def point(self, name, x, y, z):
        self.pts[name] = _vec((x, y, z))
        return self

    def P(self, p):
        return self.pts[p] if isinstance(p, str) else _vec(p)

    def member(self, *names):
        for a, b in zip(names[:-1], names[1:]):
            self.members.append((a, b))
        return self

    def plate(self, *names):
        self.plates.append(list(names))
        return self

    # ---------- άγνωστοι ----------
    def _unk(self, name, kind, at, d):
        s = sp.Symbol(name, real=True)
        self.unknowns.append((s, kind, at, _vec(d)))
        return s

    def _comps(self, at, axes, kind, prefix):
        for a in axes:
            self._unk(f"{prefix}{at}_{a}" if kind == "M" else f"{at}_{a}", kind, at, AX[a])

    @staticmethod
    def _perp(axis):
        return [a for a in "xyz" if a != axis]

    def ball(self, at):
        """Σφαιρική άρθρωση: τρεις δυνάμεις."""
        self.supports.append(("ball", at, None)); self._comps(at, "xyz", "F", "")
        return self

    def normal(self, at, n=(0, 0, 1), name=None):
        """Λεία επιφάνεια ή κύλιση: μία δύναμη κατά την κάθετο n."""
        self.supports.append(("normal", at, tuple(n)))
        self._unk(name or f"N_{at}", "F", at, unit(n))
        return self

    def cable(self, at, to, name=None):
        """Καλώδιο από το σημείο at προς το σημείο to: εφελκυσμός T >= 0."""
        d = self.P(to) - self.P(at)
        self.supports.append(("cable", at, tuple(self.P(to))))
        self._unk(name or f"T_{at}", "F", at, d / sp.sqrt(d.dot(d)))
        return self

    def link(self, at, d, name=None):
        """Ράβδος δύο δυνάμεων κατά τη διεύθυνση d (θετικό: εφελκυσμός προς d)."""
        self.supports.append(("link", at, tuple(d)))
        self._unk(name or f"F_{at}", "F", at, unit(d))
        return self

    def bearing(self, at, axis="x", moments=False):
        """Απλό έδρανο με άξονα axis: δύο δυνάμεις κάθετες στον άξονα
        (και δύο ροπές, αν moments=True, π.χ. όταν είναι το μόνο έδρανο)."""
        self.supports.append(("bearing", at, axis)); self._comps(at, self._perp(axis), "F", "")
        if moments:
            self._comps(at, self._perp(axis), "M", "M")
        return self

    def thrust(self, at, axis="x", moments=False):
        """Ωστικό έδρανο, πείρος ή μεντεσές: τρεις δυνάμεις (+ δύο ροπές)."""
        self.supports.append(("thrust", at, axis)); self._comps(at, "xyz", "F", "")
        if moments:
            self._comps(at, self._perp(axis), "M", "M")
        return self

    hinge = thrust

    def fixed(self, at):
        """Πάκτωση: τρεις δυνάμεις και τρεις ροπές."""
        self.supports.append(("fixed", at, None))
        self._comps(at, "xyz", "F", ""); self._comps(at, "xyz", "M", "M")
        return self

    # ---------- φορτία ----------
    def force(self, at, F, name=None):
        self.forces.append((name or f"F_{at}", at, _vec(F)))
        return self

    def force_along(self, at, mag, toward, name=None):
        """Δύναμη μέτρου mag με φορά από το at προς το σημείο toward."""
        d = self.P(toward) - self.P(at)
        return self.force(at, sp.nsimplify(mag) * d / sp.sqrt(d.dot(d)), name)

    def couple(self, M, name="M"):
        self.couples.append((name, _vec(M)))
        return self

    # ---------- εξισώσεις ----------
    def resultant(self, O=(0, 0, 0)):
        """ΣF και ΣM_O ως συμβολικά διανύσματα (βήμα 4)."""
        O = self.P(O)
        SF = sp.zeros(3, 1); SM = sp.zeros(3, 1)
        for s, kind, at, d in self.unknowns:
            if kind == "F":
                SF += s * d; SM += (self.P(at) - O).cross(s * d)
            else:
                SM += s * d
        for _, at, F in self.forces:
            SF += F; SM += (self.P(at) - O).cross(F)
        for _, M in self.couples:
            SM += M
        return SF, SM

    def equations(self, O=(0, 0, 0)):
        SF, SM = self.resultant(O)
        return [sp.expand(e) for e in list(SF) + list(SM)]

    def solve(self, O=None, verbose=False):
        """Βήμα 5: λύνει τις 6 εξισώσεις. Επιστρέφει dict με τιμές (float)
        και τα πεδία _status, _rank, _n (πλήθος αγνώστων)."""
        O = O if O is not None else (self.supports[0][1] if self.supports else (0, 0, 0))
        eqs = self.equations(O)
        syms = [u[0] for u in self.unknowns]
        A, b = sp.linear_eq_to_matrix(eqs, syms)
        rank = A.rank(); n = len(syms)
        aug = A.row_join(b).rank()
        if aug > rank:
            status = "improper"          # ακατάλληλες στηρίξεις: δεν ισορροπεί
        elif rank < n:
            status = "indeterminate"     # υπερστατικό ή μηχανισμός
        else:
            status = "determinate" if rank == 6 else "determinate-partial"
        out = {"_status": status, "_rank": rank, "_n": n}
        if status.startswith("determinate"):
            sol = sp.solve(eqs, syms, dict=True)[0]
            for s in syms:
                out[str(s)] = float(sol[s])
            self.exact = sol
        if verbose:
            print(self.title, status, f"βαθμός {rank}, άγνωστοι {n}")
            for k, v in out.items():
                if not k.startswith("_"):
                    print(f"  {k:>8} = {v:9.4f}")
        self.result = out
        return out

    def check(self, O):
        """Βήμα 6: ΣF και ΣM ως προς άλλο σημείο, με τις τιμές της λύσης."""
        subs = {u[0]: self.exact[u[0]] for u in self.unknowns}
        SF, SM = self.resultant(O)
        return [float(sp.N(e.subs(subs))) for e in list(SF) + list(SM)]

    def moment_about_axis(self, P0, u):
        """Ροπή όλων των φορτίων και αγνώστων ως προς άξονα από το P0 με κατεύθυνση u."""
        _, SM = self.resultant(P0)
        return sp.expand(unit(u).dot(SM))

    def reaction_vector(self, at):
        """Συνισταμένη αντίδραση (δύναμη, ροπή) μιας στήριξης μετά τη λύση."""
        F = np.zeros(3); M = np.zeros(3)
        for s, kind, a, d in self.unknowns:
            if a != at:
                continue
            v = self.result[str(s)] * np.array([float(c) for c in d])
            if kind == "F":
                F += v
            else:
                M += v
        return F, M
