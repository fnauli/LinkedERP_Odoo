"""Hide the shipper's name on the crates in pre2/E2: text boxes marked on two keyframes are carried to every
frame by the camera motion (frame-to-frame similarity transform from background features, people excluded),
then pixelated; the person in front stays sharp."""
import os, sys, numpy as np, cv2
from labels import person_mask
src, dst = "../pre2/E2", "../pre2/E2b"
os.makedirs(dst, exist_ok=True)
fs = sorted(os.listdir(src))
ims = [cv2.imread(os.path.join(src, f)) for f in fs]
n = len(ims)
pms = [person_mask(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)) for im in ims]
# step[i]: 3x3 transform mapping points in frame i to frame i+1
step = []
for i in range(n - 1):
    a = cv2.cvtColor(ims[i], cv2.COLOR_BGR2GRAY); b = cv2.cvtColor(ims[i + 1], cv2.COLOR_BGR2GRAY)
    m = (1 - cv2.dilate(pms[i], np.ones((25, 25), np.uint8))).astype(np.uint8)
    p0 = cv2.goodFeaturesToTrack(a, 400, 0.01, 12, mask=m)
    M = np.eye(3)
    if p0 is not None:
        p1, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None)
        g = ok.ravel() == 1
        if g.sum() > 8:
            A, _ = cv2.estimateAffinePartial2D(p0[g], p1[g], method=cv2.RANSAC, ransacReprojThreshold=3)
            if A is not None:
                M = np.vstack([A, [0, 0, 1]])
    step.append(M)


def to_frame(k, i):
    T = np.eye(3)
    if i > k:
        for j in range(k, i):
            T = step[j] @ T
    else:
        for j in range(i, k):
            T = T @ np.linalg.inv(step[j])
    return T


KEYS = {19: [(600, 370, 1000, 650), (690, 760, 1080, 1180)],
        59: [(420, 400, 1000, 660), (440, 760, 960, 1220)],
        99: [(250, 380, 600, 560), (180, 730, 420, 1100)],
        139: [(290, 300, 600, 690), (900, 690, 1080, 990)]}
NEAR = 30   # a keyframe's boxes are used only within this many frames of it (tracking drifts past that)
for i in range(n):
    im = ims[i].astype(np.float32)
    h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8)
    for k, boxes in KEYS.items():
        if abs(k - i) > NEAR and not (k == 139 and i > 139) and not (k == 19 and i < 19):
            continue
        T = to_frame(k, i)
        for x0, y0, x1, y1 in boxes:
            pts = np.float32([[x0, y0, 1], [x1, y0, 1], [x1, y1, 1], [x0, y1, 1]]) @ T.T
            cv2.fillConvexPoly(m, np.int32(pts[:, :2]), 1)
    m[pms[i] > 0] = 0
    if m.any():
        bl = cv2.GaussianBlur(cv2.resize(cv2.resize(im, (w // 28, h // 28), interpolation=cv2.INTER_AREA), (w, h)), (0, 0), 8)
        mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 7)[..., None]
        im = im * (1 - mf) + bl * mf
    cv2.imwrite(os.path.join(dst, fs[i]), im.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print(n)
