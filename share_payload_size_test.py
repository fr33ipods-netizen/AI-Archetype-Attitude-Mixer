"""Estimate the QR payload size for a full-state snapshot.

We can't run lz-string in pure Python without porting it, but we can:
  1. Build a representative worst-case snapshot (every field populated).
  2. JSON-stringify it (raw, uncompressed) and report size.
  3. Apply zlib (a reasonable proxy for lz-string compression efficiency) and report compressed size.
  4. Compare against QR Code binary-mode capacity at error-correction L:
       - Version 25 (117x117 modules): ~2,303 bytes
       - Version 20 (97x97 modules):   ~1,317 bytes
       - Version 15 (77x77 modules):   ~  742 bytes
       - Version 10 (57x57 modules):   ~  321 bytes
"""

import base64
import json
import zlib

# Worst-case-ish snapshot mirroring captureFullSnapshot() in the HTML.
snapshot = {
    "v": 1,
    "savedAt": "2026-05-23T14:32:11.123Z",
    "matrix": {"x": 10, "y": 10},
    "channels": {
        cid: {"gain": 10, "active": True, "shape": -10, "harmony": -10, "mode": "harmony"}
        for cid in ["happiness", "empathy", "pride", "apathy", "sadness",
                    "ego", "angst", "deceit", "fear", "anger"]
    },
    "calibration": {
        cid: {"gain": 10, "active": True, "shape": 10, "harmony": 10, "mode": "harmony"}
        for cid in ["breath", "vision", "balance", "covenant"]
    },
    "situational": {"threat": 100, "actionMod": -60, "isTrespassing": True, "isEquilibriumActive": True},
    "fx": {"vol": 10, "drive": 10, "filter": -10, "delay": 10, "clip": -10, "autoFx": True},
}

raw = json.dumps(snapshot, separators=(",", ":"))
print(f"Raw JSON               : {len(raw):5d} chars")

# zlib is a reasonable proxy for LZString compression ratio.
compressed_zlib = zlib.compress(raw.encode("utf-8"), level=9)
b64 = base64.urlsafe_b64encode(compressed_zlib).decode("ascii").rstrip("=")
print(f"zlib + URL-safe base64 : {len(b64):5d} chars  (proxy for LZString.compressToEncodedURIComponent)")

# Add a typical URL prefix (file://, https://, etc.)
for prefix in [
    "file:///C:/.../unified_robotic_decision_harmonic_network%20Branch%202%20Rev00.html",
    "https://example.com/app.html",
]:
    full_url = f"{prefix}#p={b64}"
    print(f"  As URL ({len(prefix)}-char prefix): {len(full_url)} chars")

print()
print("QR binary-mode capacity at error-correction L:")
caps = [(10, 321), (15, 742), (20, 1317), (25, 2303), (40, 7089)]
for v, cap in caps:
    fits_raw  = "yes" if len(raw) <= cap else "no "
    fits_comp = "yes" if len(b64) <= cap else "no "
    print(f"  v{v:2d} ({cap:5d} bytes) -> fits raw? {fits_raw}  fits compressed? {fits_comp}")
