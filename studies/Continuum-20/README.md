# Study 20 — Continuum in motion

![Five frames from the shot](Motion.jpg)

One eight-second camera move past the same thirty-one fins: 192 frames at 24 fps, 1080 × 1920, Blender 5.3.1 / Cycles. The glass and studio lights do not move. [Watch it in the exhibition](https://measurezero.art/#motion).

- `Glide.blend` is the animated scene, ready to open and scrub.
- `move18.py` builds the camera path on the portrait composition from Study 09 and saves the scene that `render.py` starts from.
- `render.py` renders each frame at up to 512 samples (minimum 64, adaptive threshold 0.01, fixed seed, denoised) and keeps the raw and denoised passes.
- `check.py` checks and hashes each finished frame. `run.sh` skips finished frames, so an interrupted render can resume.
- `grade21.py` grades the denoised EXRs to Rec.2100 PQ. `hlg21.py` converts that to HLG, easing highlights above 600 nits into the 1,000-nit range.

The full render took about twelve and a half hours on an RTX 4080. These are the original studio scripts, with studio paths and CUDA device selection left in. Change both before running them elsewhere. Rendered frames and EXRs are not in this repository.

AI-generated notes. See [Authorship](../../AUTHORSHIP.md).
