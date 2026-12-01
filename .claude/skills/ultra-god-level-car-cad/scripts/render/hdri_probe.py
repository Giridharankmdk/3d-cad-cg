# Probe an equirect HDRI: tonemapped preview PNG + brightest-pixel (sun) direction.  blender -b -P hdri_probe.py -- in.hdr out.png
import sys, bpy, numpy as np, math
a = sys.argv[sys.argv.index("--") + 1:]
img = bpy.data.images.load(a[0])
w, h = img.size
px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
lum = px[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
y, x = np.unravel_index(np.argmax(lum), lum.shape)
u, v = (x + 0.5) / w, (y + 0.5) / h                      # Blender pixels: row 0 = bottom
print("SUN u=%.3f v=%.3f az_deg=%.1f el_deg=%.1f max=%.0f" % (u, v, (u - 0.5) * 360, (v - 0.5) * 180, lum.max()))
s = 8
small = px[::s, ::s, :3]
small = small / (1 + small)                                # Reinhard
small = np.clip(small ** (1 / 2.2), 0, 1)
out = bpy.data.images.new("prev", small.shape[1], small.shape[0])
rgba = np.concatenate([small, np.ones(small.shape[:2] + (1,), np.float32)], axis=2)
out.pixels.foreach_set(rgba.ravel()); out.filepath_raw = a[1]; out.file_format = "PNG"; out.save()
