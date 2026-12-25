#!/usr/bin/env python3
"""assets/img/ecb.png: a drawing, encrypted with AES in ECB mode and with AES-GCM."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
W, H = 384, 400; im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
d.arc((112, 40, 272, 260), 180, 360, fill=40, width=34); d.rounded_rectangle((72, 160, 312, 350), 22, fill=40); d.ellipse((168, 210, 216, 258), fill=255); d.polygon([(182, 246), (202, 246), (212, 308), (172, 308)], fill=255)
a = np.array(im); a = (a // 128 * 200 + 30).astype("uint8"); key = bytes(range(32)); raw = a.tobytes()
ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor().update(raw); gcm = AESGCM(key).encrypt(b"\0" * 12, raw, None)[: len(raw)]
f = lambda b: np.frombuffer(b, "uint8").reshape(H, W); gap = np.full((H, 24), 255, "uint8")
out = Image.fromarray(np.hstack([a, gap, f(ecb), gap, f(gcm)])); root = pathlib.Path(__file__).resolve().parent.parent
out.resize((out.width, out.height), 0).save(root / "assets/img/ecb.png", optimize=True); print(out.size)
