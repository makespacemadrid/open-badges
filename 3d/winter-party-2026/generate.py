#!/usr/bin/env python3
"""Genera los recursos 2D del badge impreso de la Winter Party 2026.

  - front.scad: zonas amarillas del frente como polígonos (mm) para un disco de
                --diameter mm, con los trazos y huecos más finos que
                --min-feature engrosados para que la boquilla los pueda hacer.
  - qr.scad   : módulos oscuros del QR de reclamación.

Uso: python generate.py [--diameter 40] [--min-feature 0.55] [--ecc auto|L|M|Q|H]
Necesita pillow, numpy, opencv-python, scikit-image y qrcode.
"""
import argparse, os
import numpy as np
import cv2
from PIL import Image
from skimage.morphology import skeletonize, disk, remove_small_objects
import qrcode
from qrcode.util import QRData, MODE_ALPHA_NUM

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "badge-evento-winter-party-2026.png")
CLAIM_URL = "HTTPS://MEMBER.MKSMAD.ORG/Q/MXS515E4CB"

ap = argparse.ArgumentParser()
ap.add_argument("--diameter", type=float, default=41.25, help="diámetro del disco, mm")
ap.add_argument("--min-feature", type=float, default=0.65,
                help="ancho mínimo de trazo/hueco en el frente, mm")
ap.add_argument("--ecc", default="auto", choices=["auto", *"LMQH"])
args = ap.parse_args()

# --- Frente -----------------------------------------------------------------
UP = 3  # supermuestreo para contornos suaves
im = Image.open(SRC).convert("RGBA")
im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
a = np.array(im)
opaque = a[..., 3] > 127
yellow = opaque & (a[..., 0] > 128) & (a[..., 2] < 100)
ys, xs = np.nonzero(opaque)
cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
disc_px = max(xs.max() - xs.min(), ys.max() - ys.min()) + 1
px_mm = args.diameter / disc_px  # mm por píxel supermuestreado

yy, xx = np.mgrid[:yellow.shape[0], :yellow.shape[1]]
disc = (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= (disc_px / 2) ** 2


def enforce_min_width(mask, w_px):
    """Engrosa hasta w_px los trazos de mask más finos que eso.

    Sólo usa los puntos del esqueleto cuyo semiancho local está entre
    MIN_STROKE/2 y w_px/2: las ramas del esqueleto que mueren en las esquinas
    tienen semiancho ~0 y, si se dilatasen, dejarían pegotes en cada esquina.
    """
    dist = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    sk = skeletonize(mask) & (dist >= MIN_STROKE_PX / 2) & (dist < w_px / 2)
    grown = cv2.dilate(sk.astype(np.uint8), disk(int(round(w_px / 2))).astype(np.uint8))
    return mask | grown.astype(bool)


w_px = args.min_feature / px_mm
MIN_STROKE_PX = 0.3 / px_mm  # trazos más finos que esto son esquinas, no trazos
min_area = (w_px ** 2) / 2
# primero los huecos negros (contadores de letras, puntos del anillo), luego
# los trazos amarillos, que tienen la última palabra.
black = disc & ~yellow
black = enforce_min_width(black, w_px) & disc
y = disc & ~black
y = enforce_min_width(y, w_px) & disc
y = remove_small_objects(y, max_size=min_area)
y = ~remove_small_objects(~y, max_size=min_area)  # tapa agujeros negros minúsculos
changed = np.count_nonzero(y != yellow) / max(1, np.count_nonzero(yellow))
print(f"frente: {args.diameter} mm, mínimo {args.min_feature} mm "
      f"({w_px:.1f} px), {changed:.1%} de la superficie amarilla retocada")

# suavizado de ~0,04 mm: quita los bultos que deja el engrosado sin adelgazar trazos
mask = cv2.GaussianBlur(y.astype(np.uint8) * 255, (0, 0), max(UP * 0.6, 0.04 / px_mm))
_, mask = cv2.threshold(mask, 127, 255, cv2.THRESH_BINARY)
contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
tol_px = 0.008 / px_mm  # tolerancia de simplificación: 8 µm


def to_mm(c):
    c = cv2.approxPolyDP(c, tol_px, True).reshape(-1, 2)
    return [((x + 0.5 - cx) * px_mm, (cy - y - 0.5) * px_mm) for x, y in c]


polys = []  # (exterior, [huecos])
for i, c in enumerate(contours):
    if hier[0][i][3] != -1 or cv2.contourArea(c) < 4:
        continue
    holes, j = [], hier[0][i][2]
    while j != -1:
        if cv2.contourArea(contours[j]) >= 4:
            holes.append(to_mm(contours[j]))
        j = hier[0][j][0]
    polys.append((to_mm(c), holes))

nv = 0
with open(os.path.join(HERE, "front.scad"), "w") as f:
    f.write("// Generado por generate.py — no editar a mano\n")
    f.write(f"// Zonas amarillas del frente, mm, disco centrado en el origen\n")
    f.write(f"function art_diameter() = {args.diameter};\n")
    f.write(f"function art_min_feature() = {args.min_feature};\n")
    f.write("module front_art() {\n")
    for ext, holes in polys:
        pts, paths, k = [], [], 0
        for ring in [ext] + holes:
            paths.append(list(range(k, k + len(ring))))
            k += len(ring)
            pts += ring
        nv += k
        f.write("  polygon(points=[" + ",".join(f"[{x:.4f},{y:.4f}]" for x, y in pts)
                + "], paths=" + str(paths) + ");\n")
    f.write("}\n")
print(f"front.scad: {len(polys)} islas, {nv} vértices")

# --- QR ---------------------------------------------------------------------
# URL corta toda en mayúsculas: cabe entera en modo alfanumérico (5,5 bits por
# carácter en vez de 8). Se busca la versión más pequeña con ECC L y, dentro de
# esa versión, se sube la corrección de errores todo lo que quepa (gratis: no
# añade módulos).
ALNUM = set("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:")
assert set(CLAIM_URL) <= ALNUM, "La URL tiene caracteres fuera del modo alfanumérico"
LEVELS = "LMQH"


def build(level, version=None):
    q = qrcode.QRCode(version=version, border=0,
                      error_correction=getattr(qrcode.constants, f"ERROR_CORRECT_{level}"))
    q.add_data(QRData(CLAIM_URL, mode=MODE_ALPHA_NUM))
    q.make(fit=version is None)
    return q


if args.ecc == "auto":
    version = build("L").version
    level = "L"
    for lv in LEVELS[1:]:
        try:
            build(lv, version)
            level = lv
        except Exception:  # no cabe en esa versión
            break
else:
    level = args.ecc
qr = build(level, version if args.ecc == "auto" else None)
m = np.array(qr.get_matrix(), dtype=bool)
n = m.shape[0]
print(f"QR versión {qr.version}, ECC {level}, {n}x{n} módulos: {CLAIM_URL}")

rects = []  # módulos oscuros fusionados por filas
for r in range(n):
    c = 0
    while c < n:
        if m[r, c]:
            c0 = c
            while c < n and m[r, c]:
                c += 1
            rects.append((c0, n - 1 - r, c - c0))  # fila contada desde abajo
        else:
            c += 1
with open(os.path.join(HERE, "qr.scad"), "w") as f:
    f.write("// Generado por generate.py — no editar a mano\n")
    f.write(f"// {CLAIM_URL}  (versión {qr.version}, ECC {level})\n")
    f.write(f"qr_modules = {n};\n")
    f.write("// [col, fila (desde abajo), largo] en módulos\n")
    f.write("qr_rects = [\n" + ",\n".join(f"[{c},{r},{l}]" for c, r, l in rects) + "];\n")
