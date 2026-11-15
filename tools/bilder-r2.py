# Runde 2 (15.11.2026): echte Fotos aus Marios Drive-Rohmaterial -> WebP fuer die Startseite.
# Aufruf: python3 tools/bilder-r2.py <ordner-mit-vollbildern>   (Dateinamen = Index aus der Sichtung, siehe unten)
import sys, os
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "r2")
os.makedirs(OUT, exist_ok=True)

def load(n): return ImageOps.exif_transpose(Image.open(os.path.join(SRC, f"{n}.jpg"))).convert("RGB")
def grade(im, c=1.06, s=0.94, b=0.97):
    im = ImageEnhance.Contrast(im).enhance(c); im = ImageEnhance.Color(im).enhance(s); return ImageEnhance.Brightness(im).enhance(b)
def save(im, name, widths, q=68):
    for w in widths:
        x = im.copy(); x.thumbnail((w, 10_000), Image.LANCZOS)
        p = os.path.join(OUT, f"{name}-{w}.webp"); x.save(p, "WEBP", quality=q, method=6)
        print(p, x.size, os.path.getsize(p) // 1024, "KB")

# 1) Hero: Dubai bei Nacht, Burj Khalifa. Kennzeichen unkenntlich machen.
im = load("155")
from PIL import ImageDraw
box = (1560, 4900, 2240, 5420)
weich = im.filter(ImageFilter.GaussianBlur(36))
maske = Image.new("L", im.size, 0); ImageDraw.Draw(maske).rounded_rectangle(box, 60, fill=255)
im = Image.composite(weich, im, maske.filter(ImageFilter.GaussianBlur(40)))
save(grade(im, 1.08, 0.92, 0.95), "dubai-nacht", [720, 1080, 1440], 64)

# 2) Arbeit mit Blick (Dubai, Hochhaus)
save(grade(load("349"), 1.05, 0.95, 0.98), "dubai-laptop", [640, 960])
# 3) Nachtarbeit in der Lounge: Bildschirm (Lead-Liste mit Namen/Nummern) komplett weggeschnitten
im = load("268").crop((1450, 0, 6000, 2830))
save(grade(im, 1.05, 0.95, 1.0), "lounge-nacht", [640, 1080])
# 4) Fahrt bei Nacht, Burj im Hintergrund
save(grade(load("376"), 1.05, 0.95, 0.98), "dubai-fahrt", [640, 960])
# 5) Aufzug, Leinen
save(grade(load("212"), 1.04, 0.9, 0.97), "aufzug", [640, 960])
# 6) Porsche-Store
save(grade(load("251"), 1.05, 0.95, 0.98), "drvn", [640])
# 7) Boot
save(grade(load("114"), 1.03, 0.95, 1.0), "boot", [640])
