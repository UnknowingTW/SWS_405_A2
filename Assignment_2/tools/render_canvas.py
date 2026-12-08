#!/usr/bin/env python3
"""render_canvas.py <dump> <offset> <width> <height> <out.png>
Interprets raw bytes as a 32-bit BGRA bitmap (like GIMP's 'Raw image data' import).
Windows DIBs are stored bottom-up, so the result is flipped vertically."""
import sys
from PIL import Image, ImageOps
f, off, w, h, out = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
with open(f, 'rb') as fh:
    fh.seek(off); buf = fh.read(w * h * 4)
img = Image.frombytes('RGBA', (w, h), buf).convert('RGB')
img = ImageOps.flip(img).resize((w * 2, h * 2), Image.NEAREST)
img.save(out)
print(f"rendered {w}x{h} px from offset {off:#x} -> {out} (flipped, 2x)")
