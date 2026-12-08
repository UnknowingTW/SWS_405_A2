#!/usr/bin/env python3
"""find_canvas.py <process.dmp>
Scans a process memory dump for regions that look like an uncompressed 32-bit
bitmap canvas (mostly white 0xFFFFFF pixels with some dark 'pen stroke' pixels),
then estimates the row width of the strongest region by autocorrelation
(a drawing repeats its vertical structure every <width> pixels)."""
import sys, numpy as np
d = np.fromfile(sys.argv[1], dtype=np.uint8)
B = 1 << 16
cands = []
for off in range(0, len(d) - B, B):
    px = d[off:off + B].reshape(-1, 4)[:, :3]
    white = np.all(px == 255, axis=1).mean()
    dark = np.all(px < 64, axis=1).mean()
    if white > 0.80 and 0.005 < dark < 0.10:
        cands.append((off, white, dark))
print("Candidate canvas blocks (offset, %white, %dark):")
for off, w, k in cands[:12]:
    print(f"  {off:#010x}  {w:.2f}  {k:.3f}")
off = cands[0][0]
n = 400_000
m = (np.all(d[off:off + n * 4].reshape(-1, 4)[:, :3] != 255, axis=1)).astype(np.int32)
scores = [(int((m[:-lag] & m[lag:]).sum()), lag) for lag in range(300, 2500)]
scores.sort(reverse=True)
print(f"\nAutocorrelation of non-white pixels starting at {off:#x} (best lags = likely width):")
for s, lag in scores[:5]:
    print(f"  width={lag:5d} px   score={s}")
