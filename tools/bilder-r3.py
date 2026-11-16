# Runde 3 (16.11.2026): Story-Fotos aus Marios Drive-Rohmaterial -> WebP fuer die Akte der Startseite.
# Aufruf: python3 tools/bilder-r3.py <ordner>   (Dateinamen wie unten; Quelle siehe Kommentar je Bild)
import sys, os
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "r3")
os.makedirs(OUT, exist_ok=True)

def load(n): return ImageOps.exif_transpose(Image.open(os.path.join(SRC, n))).convert("RGB")
def grade(im, c=1.05, s=0.95, b=0.98):
    im = ImageEnhance.Contrast(im).enhance(c); im = ImageEnhance.Color(im).enhance(s); return ImageEnhance.Brightness(im).enhance(b)
def save(im, name, widths, q=66):
    for w in widths:
        x = im.copy(); x.thumbnail((w, 10_000), Image.LANCZOS)
        p = os.path.join(OUT, f"{name}-{w}.webp"); x.save(p, "WEBP", quality=q, method=6)
        print(p, x.size, os.path.getsize(p) // 1024, "KB")

# Damals: Selfie im Kinderzimmer (Story-Ordner, Social Media Files/IMG_7575.PNG). Handy-Screenshot -> schwarze Balken weg.
im = load("kinderzimmer.png").crop((0, 251, 1290, 2548))
save(grade(im, 1.08, 0.55, 0.92), "kinderzimmer", [540, 900], 62)

# Damals: eigenes Format „Business Talk, Episode 01" (Story-Ordner, Personal Files/IMG_7528.jpg, 07/2024). Bild ohne Textleiste unten.
im = load("businesstalk.jpg").crop((0, 0, 1165, 1832))
save(grade(im, 1.04, 0.7, 1.0), "episode01", [540], 64)

# Aufstieg: im Anzug vor einer Lagerhalle (Story-Ordner, Personal Files/51492.JPG). Firmenschild oben rechts weggeschnitten.
im = load("anzug.jpg").crop((0, 300, 1200, 1600))
save(grade(im, 1.05, 0.9, 0.98), "anzug", [640, 960], 64)

# Heute: Laptop auf dem Balkon, Dubai (Runde-2-Auswahl Nr. 249)
save(grade(load("balkon.jpg"), 1.05, 0.95, 0.98), "balkon", [640, 960], 64)

# Heute: Portraet am Fenster (Runde-2-Auswahl Nr. 357)
save(grade(load("portrait.jpg"), 1.06, 0.9, 0.96), "portrait", [640, 960], 64)
