#!/usr/bin/env python3
"""Find bright quadrilateral patches (candidate label plates) in a region."""
import sys

import cv2
import numpy as np

IMG = sys.argv[1]
x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6])
MIN_AREA = int(sys.argv[6]) if len(sys.argv) > 6 else 150

im = cv2.imread(IMG)
sub = im[y0:y1, x0:x1]
gray = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY)
_, th = cv2.threshold(gray, 195, 255, cv2.THRESH_BINARY)
th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))

n, labels, stats, cent = cv2.connectedComponentsWithStats(th, 8)
rows = []
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if area < MIN_AREA:
        continue
    ar = w / max(h, 1)
    if not (1.0 <= ar <= 5.0):      # plates are wide rectangles
        continue
    if h > 90 or w > 320:          # skip big walls
        continue
    rows.append((area, x + x0, y + y0, w, h, round(ar, 2)))

rows.sort(reverse=True)
print(f'{len(rows)} candidate plates in ({x0},{y0})-({x1},{y1})  [area,x0,y0,w,h,aspect]')
for r in rows[:15]:
    print('  ', r)
