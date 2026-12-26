# Wallpaper exports

Work in an empty directory next to `editions10/` containing the two `Continuum-*-Denoised.exr` masters (one per composition). Run `python grade.py` with OpenEXR, NumPy and Pillow. Then run `blender -b --python-exit-code 1 -P grade.py` with Blender 5.3.1. Run `python encode.py` in that same directory with NumPy, imagecodecs, avifenc/avifdec 1.2.1 and FFmpeg on PATH. Use a fresh directory if the grades change; existing AVIFs are reused.

`editions/` contains 16-bit SDR PNG, 10-bit full-range SDR and PQ AVIF, plus half-float scRGB JPEG XR for landscape. HDR is generated from the linear source. JPEG XR retains negative and above-white values, with 1.0 equal to 80 nits. The board is for composition review only.
