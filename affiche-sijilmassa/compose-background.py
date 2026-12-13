import sys
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
S = 3
W, H = 1000 * S, 1414 * S
PW = 1150 * S                     # photo width on the poster (crops a little off each side)
PX, PY = -80 * S, 430 * S         # photo position
BLEND = 36 * S                    # soft seam between extended sky and photo
ZENITH = np.array([24, 58, 102], float)
EARTH = np.array([33, 20, 14], float)

photo = Image.open(src).convert('RGB')
PH = round(photo.height * PW / photo.width)
photo = photo.resize((PW, PH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))
P = np.asarray(photo).astype(float)
vis = P[:, -PX:-PX + W]            # columns that land on the poster
rng = np.random.default_rng(757)

canvas = np.zeros((H, W, 3), float)

# --- sky: continue the photo's own top row upward, deepening toward the zenith
row = vis[2:2 + 5 * S].mean(axis=0)                       # (W,3)
row_img = Image.fromarray(np.clip(np.repeat(row[None], 40, 0), 0, 255).astype('uint8'))
row = np.asarray(row_img.filter(ImageFilter.GaussianBlur(70 * S / 3)))[20].astype(float)
ys = np.arange(PY + BLEND)
t = np.clip((PY - ys) / PY, 0, 1)
e = (t ** 1.15)[:, None, None]
sky = row[None] * (1 - e) + ZENITH[None, None] * e
sky += rng.normal(0, 1.6, sky.shape)                        # match the photo's grain
canvas[:PY + BLEND] = sky

# --- photo with a feathered top edge
a = np.ones((PH, 1, 1))
ramp = np.linspace(0, 1, BLEND)
a[:BLEND, 0, 0] = ramp * ramp * (3 - 2 * ramp)
y1 = min(PY + PH, H)
region = canvas[PY:y1]
canvas[PY:y1] = region * (1 - a[:y1 - PY]) + vis[:y1 - PY] * a[:y1 - PY]

# --- ground fades into dark earth for the text panel
bottom = PY + PH
canvas[bottom:] = EARTH
EXT = 120 * S                                # mirrored ground continues below the photo
canvas[bottom:bottom + EXT] = vis[PH - EXT:PH][::-1]
# progressive blur hides the mirror seam
r0, r1 = 1030 * S, 1290 * S
R = canvas[r0:r1]
B = np.asarray(Image.fromarray(np.clip(R, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(16 * S))).astype(float)
w = np.clip((np.arange(r0, r1) - 1088 * S) / (58 * S), 0, 1)
w = (w * w * (3 - 2 * w))[:, None, None]
canvas[r0:r1] = R * (1 - w) + B * w
yy = np.arange(H)
def ramp(a0, a1):
    k = np.clip((yy - a0) / (a1 - a0), 0, 1)
    return (k * k * (3 - 2 * k))[:, None, None]
k1 = ramp(1030 * S, 1200 * S)                 # ground slides into shadow, texture kept
canvas = canvas * (1 - 0.8 * k1)
k2 = ramp(1085 * S, 1225 * S)         # then settles into flat earth
canvas = canvas * (1 - k2) + EARTH[None, None] * k2
# a slow warm-to-dark gradient inside the panel
panel = np.clip((yy - 1225 * S) / (H - 1225 * S), 0, 1)[:, None, None]
canvas = canvas * (1 - 0.35 * panel) + np.array([14, 8, 6])[None, None] * 0.35 * panel

# --- gentle vignette
yv, xv = np.mgrid[0:H, 0:W]
d = np.sqrt(((xv - W / 2) / (W / 2)) ** 2 + ((yv - H * 0.52) / (H * 0.62)) ** 2)
vig = np.clip(1 - 0.22 * np.clip(d - 0.55, 0, None) ** 1.4, 0.72, 1)[..., None]
canvas *= vig

# --- fine film grain over everything
canvas += rng.normal(0, 2.2, canvas.shape)

Image.fromarray(np.clip(canvas, 0, 255).astype('uint8')).save(out, quality=93, subsampling=0, optimize=True)
print('photo', PW, PH, 'bottom css', bottom / S)
