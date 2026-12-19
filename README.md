# statiki-ar

Μοντέλα 3Δ του βιβλίου Στατικής για προβολή σε AR από τα QR των σελίδων.

- `ar.html?m=<όνομα>`: ανοίγει ένα μοντέλο (π.χ. `ar.html?m=ex73_model`, `ar.html?m=ex73_fbd`).
- `models/`: αρχεία .glb (φορέας και διάγραμμα ελευθέρου σώματος ανά παράδειγμα).
- Android: AR μέσω Google Scene Viewer. iPhone: AR Quick Look (το USDZ φτιάχνεται αυτόματα από το model-viewer).

Δημοσίευση: Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)`.

## Συμφωνία με το βιβλίο

Οι αριθμοί παραδειγμάτων, θεμάτων και ασκήσεων ακολουθούν την έκδοση v9 του βιβλίου (Δεκέμβριος 2026).

- `code/`: όλα τα αρχεία Python του Παραρτήματος Γ.4, μαζί με τους επιλυτές `statiki.py` και `statiki3d.py`.
- `statiki.py`, `statiki3d.py` στη ρίζα: φορτώνονται από τις σελίδες των Κεφ. 12 και 7 ώστε το `from statiki import Beam` και το `from statiki3d import Body3D` να τρέχουν στον browser.
