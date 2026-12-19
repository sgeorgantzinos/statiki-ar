"""
statiki.py - Μικρός επιλυτής Στατικής για το βιβλίο «Στατική».

Λύνει, με τις ίδιες εξισώσεις που διδάσκει το βιβλίο:
  1. Ισοστατικές δοκούς: αντιδράσεις (ΣFx = 0, ΣFy = 0, ΣM = 0) και
     διαγράμματα εντατικών μεγεθών N, Q, M με τη μέθοδο των τομών.
  2. Επίπεδα δικτυώματα: μέθοδος των κόμβων (ΣFx = 0, ΣFy = 0 σε κάθε
     κόμβο), γραμμένη ως ένα γραμμικό σύστημα.

Συμβάσεις (όπως στο βιβλίο):
  - Άξονας x προς τα δεξιά, y προς τα πάνω. Δυνάμεις με πρόσημο ως προς
    τους άξονες: φορτίο προς τα κάτω έχει Fy < 0.
  - Ροπές: αριστερόστροφες θετικές (+ ↺).
  - Κατανεμημένο φορτίο: ένταση w > 0 προς τα κάτω (kN/m).
  - Εντατικά μεγέθη: N > 0 εφελκυσμός, Q > 0 όταν στο δεξί άκρο του
    αριστερού τμήματος δρα προς τα κάτω, M > 0 όταν εφελκύεται η κάτω ίνα.
  - Δικτυώματα: δύναμη ράβδου > 0 εφελκυσμός (Ε), < 0 θλίψη (Θ).

Απαιτεί numpy (και matplotlib μόνο για τα διαγράμματα).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# Τριών σημείων Gauss-Legendre: ακριβές για τα πολυώνυμα έως 5ου βαθμού,
# άρα ακριβές για γραμμικό (τραπεζοειδές) φορτίο και τη ροπή του.
_GL_X = np.array([-math.sqrt(3 / 5), 0.0, math.sqrt(3 / 5)])
_GL_W = np.array([5 / 9, 8 / 9, 5 / 9])


def _integrate(f, a, b):
    if b <= a:
        return 0.0
    mid, half = (a + b) / 2, (b - a) / 2
    return float(sum(w * f(mid + half * t) for t, w in zip(_GL_X, _GL_W)) * half)


def force(magnitude, angle_deg):
    """Συνιστώσες (Fx, Fy) δύναμης μέτρου P με γωνία θ από τον άξονα +x (↺)."""
    th = math.radians(angle_deg)
    return magnitude * math.cos(th), magnitude * math.sin(th)


# --------------------------------------------------------------------------
# 1. Δοκοί
# --------------------------------------------------------------------------
@dataclass
class _Point:
    x: float
    Fx: float
    Fy: float
    y: float = 0.0          # απόσταση του σημείου εφαρμογής πάνω από τον άξονα
    name: str = ""


@dataclass
class _Couple:
    x: float
    M: float                # ↺ θετική
    name: str = ""


@dataclass
class _Dist:
    x1: float
    x2: float
    w1: float               # ένταση στο x1, > 0 προς τα κάτω
    w2: float
    name: str = ""

    def w(self, s):
        return self.w1 + (self.w2 - self.w1) * (s - self.x1) / (self.x2 - self.x1)


@dataclass
class Beam:
    """Ευθύγραμμη οριζόντια δοκός μήκους L."""
    L: float
    supports: list = field(default_factory=list)   # (όνομα, x, τύπος)
    points: list = field(default_factory=list)
    couples: list = field(default_factory=list)
    dists: list = field(default_factory=list)
    reactions: dict = field(default_factory=dict)

    # ---- δεδομένα ----
    def support(self, name, x, kind):
        """kind: 'pin' (άρθρωση), 'roller' (κύλιση), 'fixed' (πάκτωση)."""
        if kind not in ("pin", "roller", "fixed"):
            raise ValueError("Τύπος στήριξης: pin, roller ή fixed")
        self.supports.append((name, x, kind))
        return self

    def point_load(self, x, Fx=0.0, Fy=0.0, y=0.0, name=""):
        self.points.append(_Point(x, Fx, Fy, y, name))
        return self

    def couple(self, x, M, name=""):
        self.couples.append(_Couple(x, M, name))
        return self

    def distributed(self, x1, x2, w1, w2=None, name=""):
        self.dists.append(_Dist(x1, x2, w1, w1 if w2 is None else w2, name))
        return self

    # ---- αντιδράσεις ----
    def _unknowns(self):
        u = []
        for name, x, kind in self.supports:
            if kind in ("pin", "fixed"):
                u.append((f"{name}x", x, "x"))
            u.append((f"{name}y", x, "y"))
            if kind == "fixed":
                u.append((f"M{name}", x, "m"))
        return u

    def solve(self, verbose=True):
        unk = self._unknowns()
        if len(unk) != 3:
            kind = "υπερστατική" if len(unk) > 3 else "κινηματικά ασταθής"
            raise ValueError(f"Η δοκός έχει {len(unk)} άγνωστες αντιδράσεις: "
                             f"είναι {kind}. Ο επιλυτής λύνει μόνο ισοστατικές.")
        xo = self.supports[0][1]   # σημείο ροπών: η πρώτη στήριξη
        A = np.zeros((3, 3))
        b = np.zeros(3)
        for j, (_, x, d) in enumerate(unk):
            if d == "x":
                A[0, j] = 1
            elif d == "y":
                A[1, j] = 1
                A[2, j] = x - xo
            else:
                A[2, j] = 1
        # γνωστά φορτία -> δεξί μέλος
        for p in self.points:
            b[0] -= p.Fx
            b[1] -= p.Fy
            b[2] -= (p.x - xo) * p.Fy - p.y * p.Fx
        for c in self.couples:
            b[2] -= c.M
        for d in self.dists:
            W = _integrate(d.w, d.x1, d.x2)
            Mw = _integrate(lambda s: d.w(s) * (s - xo), d.x1, d.x2)
            b[1] += W
            b[2] += Mw
        if abs(np.linalg.det(A)) < 1e-12:
            raise ValueError("Οι στηρίξεις είναι ακατάλληλα διατεταγμένες "
                             "(κινηματικά ασταθής δοκός).")
        r = np.linalg.solve(A, b)
        self.reactions = {n: float(v) for (n, _, _), v in zip(unk, r)}
        if verbose:
            self._report(xo)
        return self.reactions

    def _report(self, xo):
        s0 = self.supports[0][0]
        print("Εξισώσεις ισορροπίας (μονάδες kN, m):")
        print("  ΣFx = 0,  ΣFy = 0,  ΣM_" + s0 + " = 0 (↺ +)")
        print("Αντιδράσεις:")
        for n, v in self.reactions.items():
            unit = "kNm" if n.startswith("M") else "kN"
            print(f"  {n:>4} = {v:9.3f} {unit}")
        # έλεγχος με ΣM ως προς το δεξί άκρο, όπως στο «Έλεγχος» του βιβλίου
        err = self.moment_about(self.L)
        print(f"Έλεγχος ΣM ως προς x = {self.L:g}: {err:.2e} (πρέπει ≈ 0)")

    def _all_forces(self):
        """Όλες οι σημειακές δυνάμεις μαζί με τις αντιδράσεις."""
        F = [(p.x, p.Fx, p.Fy, p.y) for p in self.points]
        C = [(c.x, c.M) for c in self.couples]
        for name, x, kind in self.supports:
            F.append((x, self.reactions.get(f"{name}x", 0.0),
                      self.reactions[f"{name}y"], 0.0))
            if kind == "fixed":
                C.append((x, self.reactions[f"M{name}"]))
        return F, C

    def moment_about(self, xo):
        F, C = self._all_forces()
        m = sum((x - xo) * Fy - y * Fx for x, Fx, Fy, y in F)
        m += sum(M for _, M in C)
        m -= sum(_integrate(lambda s, d=d: d.w(s) * (s - xo), d.x1, d.x2)
                 for d in self.dists)
        return m

    # ---- εντατικά μεγέθη (μέθοδος τομών, αριστερό τμήμα) ----
    def internal(self, x):
        """N, Q, M στη διατομή x (ακριβώς δεξιά του x)."""
        F, C = self._all_forces()
        eps = 1e-12
        N = Q = M = 0.0
        for xi, Fx, Fy, y in F:
            if xi <= x + eps:
                N -= Fx
                Q += Fy
                M += Fy * (x - xi) + y * Fx
        for xi, Mi in C:
            if xi <= x + eps:
                M -= Mi
        for d in self.dists:
            b = min(x, d.x2)
            Q -= _integrate(d.w, d.x1, b)
            M -= _integrate(lambda s, d=d: d.w(s) * (x - s), d.x1, b)
        return N, Q, M

    def diagrams(self, n=801):
        """Πίνακες x, N, Q, M με διπλά σημεία στις ασυνέχειες."""
        keys = {0.0, self.L}
        keys |= {p.x for p in self.points} | {c.x for c in self.couples}
        keys |= {s[1] for s in self.supports}
        keys |= {d.x1 for d in self.dists} | {d.x2 for d in self.dists}
        xs = sorted(set(np.linspace(0, self.L, n)) | keys)
        X, NN, QQ, MM = [], [], [], []
        for x in xs:
            if x in keys and x > 0:          # τιμή ακριβώς αριστερά
                Nl, Ql, Ml = self.internal(x - 1e-9)
                X.append(x); NN.append(Nl); QQ.append(Ql); MM.append(Ml)
            if x < self.L:
                Nr, Qr, Mr = self.internal(x)
                X.append(x); NN.append(Nr); QQ.append(Qr); MM.append(Mr)
        return map(np.array, (X, NN, QQ, MM))

    def plot(self, filename, title=""):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        X, N, Q, M = self.diagrams()
        fig, ax = plt.subplots(3, 1, figsize=(7, 6.5), sharex=True)
        for a, v, lab, col in zip(ax, (N, Q, M), ("N [kN]", "Q [kN]", "M [kNm]"),
                                  ("#2e7d32", "#1565c0", "#c62828")):
            a.fill_between(X, v, color=col, alpha=0.25)
            a.plot(X, v, color=col, lw=1.6)
            a.axhline(0, color="k", lw=0.8)
            a.set_ylabel(lab)
            a.grid(alpha=0.3)
            i = int(np.argmax(np.abs(v)))
            if abs(v[i]) > 1e-9:
                a.annotate(f"{v[i]:.2f}", (X[i], v[i]), textcoords="offset points",
                           xytext=(4, 4), fontsize=8)
        ax[2].invert_yaxis()   # θετικές ροπές προς τα κάτω (πλευρά εφελκυσμού)
        ax[2].set_xlabel("x [m]")
        if title:
            ax[0].set_title(title)
        fig.tight_layout()
        fig.savefig(filename, dpi=150)
        plt.close(fig)


# --------------------------------------------------------------------------
# 2. Δικτυώματα
# --------------------------------------------------------------------------
@dataclass
class Truss:
    nodes: dict = field(default_factory=dict)       # όνομα -> (x, y)
    members: list = field(default_factory=list)     # (i, j)
    supports: dict = field(default_factory=dict)    # όνομα -> 'pin'|'roller_x'|'roller_y'
    loads: dict = field(default_factory=dict)       # όνομα -> (Fx, Fy)

    def node(self, name, x, y):
        self.nodes[name] = (x, y)
        return self

    def member(self, i, j):
        self.members.append((i, j))
        return self

    def support(self, name, kind):
        """'pin' (άρθρωση), 'roller_y' (κύλιση με κατακόρυφη αντίδραση),
        'roller_x' (κύλιση με οριζόντια αντίδραση)."""
        self.supports[name] = kind
        return self

    def load(self, name, Fx=0.0, Fy=0.0):
        fx, fy = self.loads.get(name, (0.0, 0.0))
        self.loads[name] = (fx + Fx, fy + Fy)
        return self

    def solve(self, verbose=True):
        names = list(self.nodes)
        idx = {n: k for k, n in enumerate(names)}
        cols = [f"{i}{j}" for i, j in self.members]
        for n, kind in self.supports.items():
            if kind in ("pin", "roller_x"):
                cols.append(f"R{n}x")
            if kind in ("pin", "roller_y"):
                cols.append(f"R{n}y")
        nj, nu = len(names), len(cols)
        m, r = len(self.members), nu - len(self.members)
        if verbose:
            kind = ("ισοστατικό" if m + r == 2 * nj else
                    "υπερστατικό" if m + r > 2 * nj else "κινηματικά ασταθές")
            print(f"Κόμβοι j = {nj}, ράβδοι m = {m}, αντιδράσεις r = {r}: "
                  f"m + r = {m + r}, 2j = {2 * nj} -> {kind}")
        if m + r != 2 * nj:
            raise ValueError("Ο επιλυτής λύνει μόνο ισοστατικά δικτυώματα.")
        A = np.zeros((2 * nj, nu))
        b = np.zeros(2 * nj)
        for c, (i, j) in enumerate(self.members):
            (xi, yi), (xj, yj) = self.nodes[i], self.nodes[j]
            Lm = math.hypot(xj - xi, yj - yi)
            ex, ey = (xj - xi) / Lm, (yj - yi) / Lm
            # εφελκυσμός: η ράβδος «τραβά» κάθε κόμβο προς τον άλλο
            A[2 * idx[i], c] += ex
            A[2 * idx[i] + 1, c] += ey
            A[2 * idx[j], c] -= ex
            A[2 * idx[j] + 1, c] -= ey
        for c, name in enumerate(cols[m:], start=m):
            n, d = name[1:-1], name[-1]
            A[2 * idx[n] + (0 if d == "x" else 1), c] = 1
        for n, (fx, fy) in self.loads.items():
            b[2 * idx[n]] -= fx
            b[2 * idx[n] + 1] -= fy
        if np.linalg.matrix_rank(A) < nu:
            raise ValueError("Ο φορέας είναι κινηματικά ασταθής (ιδιόμορφο σύστημα).")
        sol = np.linalg.solve(A, b)
        res = {c: float(v) for c, v in zip(cols, sol)}
        if verbose:
            print("Αντιδράσεις:")
            for c in cols[m:]:
                print(f"  {c:>5} = {res[c]:9.3f} kN")
            print("Δυνάμεις ράβδων (Ε = εφελκυσμός, Θ = θλίψη):")
            for c in cols[:m]:
                v = res[c]
                tag = "0 (μηδενική)" if abs(v) < 1e-9 else ("Ε" if v > 0 else "Θ")
                print(f"  {c:>5} = {abs(v):9.3f} kN  {tag}")
        return res
