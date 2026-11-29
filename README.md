# Image compression and reconstruction using singular value decomposition

DS 5020 · Fall 2026 · Team 6 · Alexander Rees and Jiaxiao Chen

A 512 × 512 grayscale photograph reaches 95.10% of its squared intensity energy with three singular components. At rank 20 the tripod becomes easier to distinguish, but the compressed factors take more space than the original lossless PNG.

## Final project files

| File | Contents |
|---|---|
| [Technical report](docs/final/report.pdf) | Seven-page PDF compiled on Overleaf, including derivations, an exact two-by-two example, validation and contributions |
| [Report source](docs/final/main.tex) | LaTeX source with companion images in the adjacent figures folder |
| [Presentation](docs/final/presentation.pptx) | Course-template PowerPoint with speaker notes and an embedded rank sweep on slide 9 |
| [Demo video](docs/final/demo.mp4) | Standalone 24-second version of the reconstruction demo |
| [Verification outputs](docs/final/verification/) | Console results from the exact example, simulated signal, photograph and regression tests |

## Reproduce the results

Run from the repository root with Python 3. The checked-in [camera image](data/camera.png) is by Lav Varshney (CC0), distributed with scikit-image. Its intensities are divided by 255. The simulated matrix is generated locally from a clean rank-five signal plus Gaussian noise with standard deviation 0.01.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python src/small_example.py
python src/check_simulation.py
python src/run_real.py
python -m unittest discover -s tests -v
```

The first script reproduces the hand calculation. The second compares our solver against the clean simulation and NumPy, sweeps three matrix sizes across ten seeds, and tests the effect of near-equal noise singular values. The third writes the figures under `outputs/` and prints the energy, squared residual, RMSE, factor count, raw factor bytes and measured archive bytes. Its signed byte difference is the compressed NPZ size minus the original image file size. Archive sizes can vary slightly across numerical environments. An optional image path selects another 8-bit grayscale PNG.

[src/methods.py](src/methods.py) implements the core decomposition using projected power iteration on the Gram matrix, deflation and reconstruction from the retained singular triplets. Direct NumPy linear algebra supplies the reference checks. To rebuild the report, compile `docs/final/main.tex` with the adjacent `figures/` directory in Overleaf, or run `tectonic main.tex` from `docs/final/`.

To regenerate the optional 24-second video, install the FFmpeg command-line executable and run `python src/render_demo.py`. It writes `outputs/demo.mp4` using the same solver and fixed display scale as the presentation.

## Image results

| Rank | Retained energy | Pixel RMSE (0–1) | Raw factor bytes | Compressed NPZ bytes |
|---:|---:|---:|---:|---:|
| 3 | 95.0956% | 0.1290 | 24,600 | 23,947 |
| 5 | 97.0411% | 0.1002 | 41,000 | 39,722 |
| 20 | 98.9757% | 0.0590 | 164,000 | 157,586 |
| 50 | 99.5959% | 0.0370 | 410,000 | 393,356 |

The raw pixel array takes 262,144 bytes. The lossless PNG takes 139,512 bytes. Of the tested ranks, five is the highest whose compressed factors fit within that file size. On the simulated matrix, the five leading singular values agree with the NumPy reference within 4.27 × 10⁻¹⁴. Their maximum shift from the clean signal is 0.01862.

## Earlier iterations

- [Iteration 3 report](docs/iteration-3-report.pdf), [LaTeX and build notes](docs/iteration-3/), and [verification record](docs/verification-2026-11-22/)
- [Iteration 2 report](docs/iteration-2-report.pdf), [LaTeX](docs/main.tex), and [project plan](docs/project-plan.xlsx)
