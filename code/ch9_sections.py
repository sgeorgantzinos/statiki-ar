# Κεφ. 9: ροπές αδράνειας σύνθετων διατομών με τον υπολογιστή
import math

def section(rects):
    """rects: λίστα (x, y, b, h, s) με (x, y) την κάτω αριστερή γωνία, s=+1 ή -1 για οπή."""
    A = sum(s * b * h for x, y, b, h, s in rects)
    xc = sum(s * b * h * (x + b / 2) for x, y, b, h, s in rects) / A
    yc = sum(s * b * h * (y + h / 2) for x, y, b, h, s in rects) / A
    Ix = Iy = Ixy = 0
    for x, y, b, h, s in rects:
        dx, dy = x + b / 2 - xc, y + h / 2 - yc          # Steiner
        Ix += s * (b * h**3 / 12 + b * h * dy**2)
        Iy += s * (h * b**3 / 12 + b * h * dx**2)
        Ixy += s * (b * h * dx * dy)                     # ορθογώνιο: Ixy' = 0
    return A, xc, yc, Ix, Iy, Ixy

def principal(Ix, Iy, Ixy):
    Iav, R = (Ix + Iy) / 2, math.hypot((Ix - Iy) / 2, Ixy)
    th = 0.5 * math.degrees(math.atan2(-2 * Ixy, Ix - Iy))  # γωνία του Imax
    return Iav + R, Iav - R, th

# 1. Ταυ του Παραδείγματος 9.4
A, xc, yc, Ix, Iy, Ixy = section([(0, 180, 200, 20, 1), (90, 0, 20, 180, 1)])
print(f"Ταυ: y = {yc:.2f} mm, Ix = {Ix/1e6:.2f}e6, Iy = {Iy/1e6:.2f}e6 mm4")

# 2. Γωνιακό των Παραδειγμάτων 9.7 και 9.8
L = [(0, 0, 80, 20, 1), (0, 20, 20, 100, 1)]
A, xc, yc, Ix, Iy, Ixy = section(L)
Imax, Imin, th = principal(Ix, Iy, Ixy)
print(f"Γωνιακό: C = ({xc:.2f}, {yc:.2f}), Ixy = {Ixy/1e6:.2f}e6")
print(f"  Imax = {Imax/1e6:.3f}e6, Imin = {Imin/1e6:.3f}e6 mm4, θp = {th:.2f}°")

# 3. Σάρωση γωνίας: ο μέγιστος Iu πρέπει να βγει στη θp
def Iu(t):
    t = math.radians(2 * t)
    return (Ix + Iy) / 2 + (Ix - Iy) / 2 * math.cos(t) - Ixy * math.sin(t)
best = max(range(0, 180), key=Iu)
print(f"  σάρωση ανά 1°: max Iu = {Iu(best)/1e6:.3f}e6 στις {best}°")

# 4. IPE 300 ως τρία ορθογώνια, σε σύγκριση με τον κατάλογο
h, b, tw, tf = 300, 150, 7.1, 10.7
ipe = [(-b / 2, 0, b, tf, 1), (-tw / 2, tf, tw, h - 2 * tf, 1), (-b / 2, h - tf, b, tf, 1)]
A, xc, yc, Ix, Iy, Ixy = section(ipe)
print(f"IPE 300 χωρίς καμπύλες: A = {A/100:.1f} cm2, Ix = {Ix/1e4:.0f} cm4"
      f"; κατάλογος 53,8 και 8356: {100*(1-Ix/8356e4):.1f} % λιγότερο")
