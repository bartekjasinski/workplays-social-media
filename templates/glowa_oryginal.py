#!/usr/bin/env python3
"""Podobieństwo 1:1 do postaci (uwaga Bartka 28.12.2026): wkleja ORYGINALNĄ głowę z assets/ na nową pozę.
Poza musi powstać promptem „Edit this image. Keep the head EXACTLY…” (ten sam kąt i mina co w oryginale).
  python3 glowa_oryginal.py <assets/postac.png> <poza.png> <poza_alpha.png> <y_brody> <out_orig.png> <out_alpha.png> [x0,y0,x1,y1 ...]
y_brody = najniższy piksel brody na obrazie pozy; prostokąty = miejsca, gdzie rekwizyt zasłania głowę (zostaje poza).
Wynik ma 2x większą rozdzielczość (out_orig na jasnoszarym tle dla quad_of, out_alpha z przezroczystością).
"""
import os, sys
import cv2, numpy as np
K = 2
TOL = int(os.environ.get("TOL", 13))  # tolerancja koloru tła; mniejsza (np. 5), gdy rekwizyt ma jasnoszare elementy na brzegu


def main(ref, pose, alpha, chin, out_o, out_a, *boxes):
    chin = int(chin)
    R = cv2.imread(ref, cv2.IMREAD_UNCHANGED); P = cv2.imread(pose); A = cv2.imread(alpha, cv2.IMREAD_UNCHANGED)
    a = R[..., 3:4] / 255.0
    Rg = (R[..., :3] * a + 205 * (1 - a)).astype("uint8")
    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(Rg, cv2.COLOR_BGR2GRAY), None)
    m = np.zeros(P.shape[:2], "uint8"); m[:chin] = 255
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(P, cv2.COLOR_BGR2GRAY), m)
    g = [x for x, y in cv2.BFMatcher().knnMatch(d1, d2, k=2) if x.distance < .75 * y.distance]
    src = np.float32([k1[x.queryIdx].pt for x in g]); dst = np.float32([k2[x.trainIdx].pt for x in g])
    M, inl = cv2.estimateAffine2D(src, dst, ransacReprojThreshold=3)
    print("dopasowania", len(g), "zgodne", int(inl.sum()), "macierz", M.round(4).tolist())
    M2 = M * K
    h, w = P.shape[0] * K, P.shape[1] * K
    pm = R.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255
    W = cv2.warpAffine(pm, M2, (w, h), flags=cv2.INTER_AREA if M2[0, 0] < 1 else cv2.INTER_CUBIC)
    P2 = cv2.resize(P, (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    A2 = np.clip(cv2.resize(A[..., 3], (w, h), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.float32)
    # resztki szarego tła po birefnet: piksele w kolorze tła połączone z brzegiem obrazu, potem lekkie zwężenie obrysu
    bg = np.median(np.concatenate([P[:20].reshape(-1, 3), P[:, :20].reshape(-1, 3)]), 0)
    near = (np.abs(P2 - bg).max(2) < TOL).astype("uint8")
    n, lab = cv2.connectedComponents(near, connectivity=4)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    tlo = np.isin(lab, edge[edge > 0]) & (near > 0)
    A2[tlo] = 0
    A2 = cv2.GaussianBlur(cv2.erode(A2, np.ones((3, 3), "uint8"), iterations=2), (0, 0), .9)
    # głowa z oryginału: wszystko powyżej brody, z miękkim przejściem; rekwizyty z pozy
    mask = np.zeros((h, w), np.float32); mask[: chin * K] = 1
    for b in boxes:
        x0, y0, x1, y1 = [int(v) * K for v in b.split(",")]; mask[y0:y1, x0:x1] = 0
    # szyja/kołnierz: na wysokości brody oryginał bierzemy tylko tam, gdzie jest skóra/włosy głowy
    mask = cv2.GaussianBlur(mask, (0, 0), 5)
    wa = np.clip(W[..., 3], 0, 255) / 255
    hd = W[..., :3] / np.maximum(wa[..., None], 1e-3)
    # alfa: nad brodą obrys z oryginału, niżej z pozy
    al = A2 / 255 * (1 - mask) + wa * mask
    prem = P2 * (A2 / 255 * (1 - mask))[..., None] + hd * (wa * mask)[..., None]
    rgb = np.clip(prem / np.maximum(al[..., None], 1e-3), 0, 255)
    cv2.imwrite(out_a, np.dstack([rgb, np.clip(al * 255, 0, 255)]).astype("uint8"))
    cv2.imwrite(out_o, np.clip(rgb * al[..., None] + 205 * (1 - al[..., None]), 0, 255).astype("uint8"))


if __name__ == "__main__":
    main(*sys.argv[1:])
