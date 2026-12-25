import bpy, numpy as np, struct

exr = "/home/builder/opt/continuum/master07/Continuum-East-12800x3600-Denoised.exr"
s = bpy.context.scene
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"
s.render.image_settings.compression = 15

def pq_to_nits(v):
    m1, m2 = 2610.0 / 16384.0, 2523.0 / 32.0
    c1, c2, c3 = 3424.0 / 4096.0, 2413.0 / 128.0, 2392.0 / 128.0
    vp = np.power(np.clip(v, 0, 1), 1.0 / m2)
    num = np.maximum(vp - c1, 0.0)
    den = np.maximum(c2 - c3 * vp, 1e-10)
    return 10000.0 * np.power(num / den, 1.0 / m1)

# 1. Native 12800x3600 Rec.2100-PQ (AgX - HDR 1000 nits, AgX - Medium High Contrast, 0 EV)
img = bpy.data.images.load(exr)
img.colorspace_settings.name = "Linear Rec.709"

s.display_settings.display_device = "Rec.2100-PQ"
s.view_settings.view_transform = "AgX - HDR 1000 nits"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.0
full_pq = "/home/builder/opt/continuum/hdr08/Continuum-East-12800x3600-PQ.png"
img.save_render(full_pq, scene=s)
print("Saved full PQ PNG")

# Measure exact full-res CLLI
r = bpy.data.images.load(full_pq)
r.colorspace_settings.name = "Non-Color"
w, h = r.size
px = np.empty(w * h * 4, dtype=np.float32)
r.pixels.foreach_get(px)
rgb = px.reshape(h, w, 4)[..., :3]
nits = pq_to_nits(rgb)
lum = 0.2627*nits[...,0] + 0.6780*nits[...,1] + 0.0593*nits[...,2]
max_cll = float(nits.max())
max_fall = float(lum.mean())
print(f"FULL_STATS {w}x{h} MaxCLL={max_cll:.1f} MaxFALL={max_fall:.1f} p99={np.percentile(lum,99):.1f} p99.9={np.percentile(lum,99.9):.1f}")
bpy.data.images.remove(r)

# 2. 5120x1440 (32:9 DQHD) downscaled in scene-linear before OCIO
img.scale(5120, 1440)
s.display_settings.display_device = "Rec.2100-PQ"
s.view_settings.view_transform = "AgX - HDR 1000 nits"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.0
img.save_render("/home/builder/opt/continuum/hdr08/Continuum-East-5120x1440-PQ.png", scene=s)

s.display_settings.display_device = "sRGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.0
img.save_render("/home/builder/opt/continuum/hdr08/Continuum-East-5120x1440-SDR.png", scene=s)
print("Saved 5120x1440 PQ & SDR PNGs")
