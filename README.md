# statiki-ar

Μοντέλα 3Δ του βιβλίου Στατικής για προβολή σε AR από τα QR των σελίδων.

- `ar.html?m=<όνομα>`: ανοίγει ένα μοντέλο (π.χ. `ar.html?m=ex73_model`, `ar.html?m=ex73_fbd`).
- `models/`: αρχεία .glb (φορέας και διάγραμμα ελευθέρου σώματος ανά παράδειγμα).
- Android: AR μέσω Google Scene Viewer. iPhone: AR Quick Look (το USDZ φτιάχνεται αυτόματα από το model-viewer).

Δημοσίευση: Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)`.

## Συμφωνία με το βιβλίο

Οι αριθμοί παραδειγμάτων, θεμάτων και ασκήσεων ακολουθούν την έκδοση v15 του βιβλίου (Δεκέμβριος 2026).

- `code/`: όλα τα αρχεία Python του Παραρτήματος Γ.5 (και ο κώδικας των εμβαθύνσεων 10.9, 10.10 και 15.9: `ch10_rank.py`, `ch10_opt.py`, `ch15_plastic.py`), μαζί με τους επιλυτές `statiki.py`, `statiki3d.py` και τους ελέγχους `paradeigmata.py`.
- `kef17.html`: ολοκληρωμένα προβλήματα του Κεφ. 17 (17.2, 17.3, 17.15) με ζωντανούς υπολογιστές.
- `statiki.py`, `statiki3d.py` στη ρίζα: φορτώνονται από τις σελίδες των Κεφ. 12 και 7 ώστε το `from statiki import Beam` και το `from statiki3d import Body3D` να τρέχουν στον browser.
