# Inspecting and rendering Continuum

Open a copy of the Study 07 scene in Blender 5.3.1. The full render is expensive: 12,800 × 3,600 at 8,192 fixed samples. Avoid rendering over the source folder. The production machine used an RTX 4080 via CUDA.

For the small 1,280 × 360 proof, start at the repository root with Blender 5.3.1 on PATH:

```sh
root="$PWD/studies"
mkdir -p output
cd "$(mktemp -d output/proof.XXXXXXXX)"
blender -b "$root/Continuum-06/Fine.blend" --python-exit-code 1 -P "$root/Continuum-07/master07.py" -- proof
python3 "$root/Continuum-07/verify07.py" Proof
```

The proof uses 48 samples. Verification needs NumPy, Pillow and OpenEXR. The scripts are the original studio versions, not a general Blender add-on: adapt the CUDA device selection on other GPUs. Check the geometry guard (31 fins, 1,924 vertices each, 24 bevel segments). Omitting `-- proof` requests the entire panorama.

Grade the denoised scene-linear EXR, not the SDR PNG. Resize before the display transform. The reference uses Rec.2100-PQ, AgX HDR 1000 nits, Medium High Contrast at 0 EV. The HDR script writes intermediates, not final AVIF or JXR files. Review local paths in `export_hdr.py` and `check10.py` before use; the latter includes a studio-specific delivery step. This archive is not yet a portable end-to-end build.
