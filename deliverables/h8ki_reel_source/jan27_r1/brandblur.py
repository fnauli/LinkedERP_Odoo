"""Hide brand signage, notes with account numbers, the courier van livery/plate and parcel labels in the prepped
frames of January Reel 1 (H8KI rule: no Lion Parcel signage, no readable labels, no branch phone numbers).
Faces and hands stay sharp (mediapipe person mask).  python3 brandblur.py SEG"""
import os, sys, numpy as np, cv2
from labels import person_mask

seg = sys.argv[1]
src, dst = f"../pre/{seg}", f"../pre2/{seg}"
os.makedirs(dst, exist_ok=True)
fs = sorted(os.listdir(src))
n = len(fs)
H, W = 1920, 1080

# fixed bands (x0, y0, x1, y1 as fractions)
BANDS = {"C": [(0, 0, 1, 0.31)], "S": [(0, 0, 1, 0.21)], "T": [(0.28, 0.105, 1, 0.345)], "M": [(0, 0.22, 0.12, 0.38)],
         "N": [(0.85, 0.62, 1, 1)]}
# moving boxes: keyframes {frame: (x0,y0,x1,y1)}, linearly interpolated
KEYS = {"K": [{1: (0.56, 0.40, 1.0, 0.58), 42: (0.58, 0.40, 1.0, 0.58), 83: (0.46, 0.40, 1.0, 0.58),
               124: (0.26, 0.39, 0.92, 0.58), 166: (0.26, 0.39, 0.56, 0.57)}],
        "O": [{1: (0.38, 0.48, 0.70, 0.63), 41: (0.34, 0.46, 0.66, 0.60), 81: (0.46, 0.43, 0.80, 0.58),
               122: (0.43, 0.45, 0.77, 0.60), 163: (0.34, 0.46, 0.68, 0.62)},
              {1: (0.0, 0.26, 0.50, 0.56), 81: (0.0, 0.28, 0.50, 0.56), 163: (0.0, 0.26, 0.50, 0.56)},
              {1: (0.76, 0.12, 1.0, 0.34), 163: (0.76, 0.12, 1.0, 0.34)}]}
KEEP = {"C": 9, "S": 9, "T": 5, "K": 0, "O": 0, "M": 9, "N": 0}
LABELS = seg in ("O", "M", "N", "T")


def interp(keys, i):
    ks = sorted(keys)
    if i <= ks[0]:
        return keys[ks[0]]
    if i >= ks[-1]:
        return keys[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= i <= b:
            u = (i - a) / (b - a)
            return tuple(p + (q - p) * u for p, q in zip(keys[a], keys[b]))


def text_labels(rgb, pm):
    """White paper labels with printed text anywhere (on black wrap, green pouches, cardboard)."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    v, s = hsv[..., 2], hsv[..., 1]
    white = ((v > 150) & (s < 45)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(white)
    out = np.zeros_like(white)
    for j in range(1, k):
        x, y, bw, bh, area = st[j]
        if area < 0.0004 * H * W or area > 0.03 * H * W or bw > 0.4 * W or bh > 0.25 * H:
            continue
        if pm[y:y + bh, x:x + bw].mean() > 0.3:
            continue
        box = v[y:y + bh, x:x + bw]
        dark = (box < 120).mean()
        if dark < 0.02 or dark > 0.45 or box.std() < 25:
            continue
        cv2.rectangle(out, (x - 12, y - 12), (x + bw + 12, y + bh + 12), 1, -1)
    return out


masks = []
ims = []
for i, f in enumerate(fs, 1):
    rgb = cv2.cvtColor(cv2.imread(os.path.join(src, f)), cv2.COLOR_BGR2RGB)
    ims.append(rgb)
    m = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in BANDS.get(seg, []):
        m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    for kk in KEYS.get(seg, []):
        x0, y0, x1, y1 = interp(kk, i)
        m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    pm = person_mask(rgb)
    lm = text_labels(rgb, pm) if LABELS else np.zeros_like(m)
    masks.append((m, lm, pm))
R = 4
for i, rgb in enumerate(ims):
    m, _, pm = masks[i]
    lm = np.max(np.stack([masks[j][1] for j in range(max(0, i - R), min(n, i + R + 1))]), 0)
    kd = KEEP.get(seg, 9)
    keep = cv2.dilate(pm, np.ones((kd, kd), np.uint8)) if kd else np.zeros_like(pm)
    if seg == "O":
        keep = np.zeros_like(pm)
    mm = np.maximum(m * (1 - keep), lm * (1 - pm))
    if mm.any():
        small = cv2.resize(rgb, (W // 36, H // 36), interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 14)
        mf = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 9)[..., None]
        rgb = (rgb * (1 - mf) + bl * mf).astype(np.uint8)
    cv2.imwrite(os.path.join(dst, fs[i]), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(seg, n)
