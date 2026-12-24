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
BANDS = {"F": [(0.45, 0, 1, 0.17)], "X": [(0.40, 0.085, 1, 0.28)], "Y": [(0, 0, 1, 0.14)]}
KEYS = {}
KEEP = {"F": 9, "G": 9, "P": 9, "X": 9, "Y": 9}
LABELS = True


FACE_ONLY = set()
_FD = None


def face_mask(rgb):
    """Keep only the face sharp (eyebrows to chin): the note sits right above the head."""
    global _FD
    if _FD is None:
        import mediapipe as mp
        _FD = mp.solutions.face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.4)
    m = np.zeros(rgb.shape[:2], np.uint8)
    r = _FD.process(rgb)
    for d in (r.detections or []):
        bb = d.location_data.relative_bounding_box
        x0, y0 = int((bb.xmin - 0.02) * W), int((bb.ymin + 0.12 * bb.height) * H)
        x1, y1 = int((bb.xmin + bb.width + 0.02) * W), int((bb.ymin + bb.height * 1.15) * H)
        cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), (max(1, (x1 - x0) // 2), max(1, (y1 - y0) // 2)), 0, 0, 360, 1, -1)
    return m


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


def white_paper(rgb):
    """Every patch of white paper (waybills on the sacks), whatever its shape; walls excluded by size."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 2] > 105) & (hsv[..., 1] < 62)).astype(np.uint8); m[: int(0.14 * H)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m)
    out = np.zeros_like(m)
    for j in range(1, k):
        if 0.0002 * H * W < st[j][4] < 0.30 * H * W:
            out[lab == j] = 1
    return cv2.dilate(out, np.ones((31, 31), np.uint8))


def text_labels(rgb, pm):
    """White paper labels with printed text anywhere (on black wrap, green pouches, cardboard)."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    v, s = hsv[..., 2], hsv[..., 1]
    loose = seg in ("Y", "G", "P")
    white = ((v > (128 if loose else 150)) & (s < (70 if loose else 45))).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(white)
    out = np.zeros_like(white)
    for j in range(1, k):
        x, y, bw, bh, area = st[j]
        if area < (0.00025 if loose else 0.0004) * H * W or area > 0.03 * H * W or bw > 0.4 * W or bh > 0.25 * H:
            continue
        if pm[y:y + bh, x:x + bw].mean() > 0.3:
            continue
        box = v[y:y + bh, x:x + bw]
        dark = (box < 120).mean()
        if (dark < 0.008 or dark > 0.6 or box.std() < 14) if loose else (dark < 0.02 or dark > 0.45 or box.std() < 25):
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
    if seg == "Y":
        lm = np.maximum(lm, white_paper(rgb) * (1 - pm))
    masks.append((m, lm, pm))
R = 4
for i, rgb in enumerate(ims):
    m, _, pm = masks[i]
    lm = np.max(np.stack([masks[j][1] for j in range(max(0, i - R), min(n, i + R + 1))]), 0)
    kd = KEEP.get(seg, 9)
    keep = cv2.dilate(pm, np.ones((kd, kd), np.uint8)) if kd else np.zeros_like(pm)
    if seg in FACE_ONLY:
        keep = face_mask(rgb)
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
