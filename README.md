<a href="https://shauryaattreya.com">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Shaurya Attreya: I teach neural networks some physics, then try to catch them being wrong." src="assets/header-light.svg" width="100%">
</picture>
</a>

<p align="center">
  <a href="https://shauryaattreya.com"><img alt="Website" src="https://img.shields.io/badge/shauryaattreya.com-0b0f17?style=flat-square&labelColor=0b0f17&color=39c5cf"></a>
  <a href="https://doi.org/10.5281/zenodo.24737971"><img alt="DOI" src="https://zenodo.org/badge/DOI/10.5281/zenodo.24737971.svg"></a>
  <a href="https://linkedin.com/in/shaurya-attreya"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-shaurya--attreya-0a66c2?style=flat-square"></a>
</p>

Most of my work sits where machine learning meets mechanics: cracks in metal, dirty air, fluids on a GPU. Every project runs against an evaluation protocol I freeze before training, and the results are reported as measured, including the parts that didn't work.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/metrics-dark.svg">
  <img alt="333/334 crack tips within 2 mm; 2.1 billion lattice cell updates per second; median K_I error 0.5–0.6 %; knee MRI imaging AUC 0.8125" src="assets/metrics-light.svg" width="100%">
</picture>

### Lab notebook

| Project | Question | What I measured | What went wrong |
|---|---|---|---|
| [WilliamsVarPro](https://github.com/ShauryaAttreya37/WilliamsVarPro) | Where exactly is the crack tip, without labels? | Physics refinement cut median K<sub>I</sub> error from 1.3–6.5 % to 0.5–0.6 % | Found two inconsistencies in the public CrackMNIST v2.0.0 dataset and reported them to its authors |
| [CrackTwin-Trust](https://github.com/ShauryaAttreya37/CrackTwin-Trust) | When should you trust a crack-tip prediction? | 333/334 tips within 2 mm on an external DLR benchmark (median 0.801 mm) | My first PINN couldn't find the tip from sparse data; under occlusion the model's confidence was near chance |
| [Aether Smart Badge](https://github.com/ShauryaAttreya37/aether-smart-badge) | How much PM2.5 will you breathe tomorrow in Delhi? | Deployed model beat persistence at +24 h (RMSE 84.62 vs 99.46) | The Fourier Neural Operator lost to persistence at +24 h, so it didn't ship |
| [LBM on GPU](https://github.com/ShauryaAttreya37/High-Performance-LBM-On-GPU-) | How fast can a lattice Boltzmann fluid solver run? | 2.1 billion cell updates per second | |
| [RSNA Knee MRI](https://github.com/ShauryaAttreya37/rsna-knee-mri) | Can radiology reports label scans nobody annotated? | Imaging AUC rose from 0.7239 to 0.8125 | A research prototype, not a clinical tool |
| [Physiverse](https://github.com/ShauryaAttreya37/physiverse) | Can a simulation teach better than a textbook diagram? | Interactive labs from Class 9 to university | |

### Papers and releases

- *Williams-series refinement and label-free crack-tip localisation in digital image correlation fields.* Submitted to Theoretical and Applied Fracture Mechanics (under review).
- WilliamsVarPro code, protocol and weights: [doi.org/10.5281/zenodo.24737971](https://doi.org/10.5281/zenodo.24737971)
- *When sensor consistency helps and harms transferred crack-tip localization.* Preprint: [doi.org/10.5281/zenodo.23830827](https://doi.org/10.5281/zenodo.23830827)

### Upstream

Merged fixes in [StaticArrays.jl](https://github.com/JuliaArrays/StaticArrays.jl/pull/1371), [Meshes.jl](https://github.com/JuliaGeometry/Meshes.jl/pull/1488), [CoordRefSystems.jl](https://github.com/JuliaEarth/CoordRefSystems.jl/pull/380), [oneAPI.jl](https://github.com/JuliaGPU/oneAPI.jl/pull/765), [BenchmarkProfiles.jl](https://github.com/JuliaSmoothOptimizers/BenchmarkProfiles.jl/pull/127), [KaimonSlate.jl](https://github.com/kahliburke/KaimonSlate.jl/pull/95) and [opengraph-ai](https://github.com/OpenGraphAI/opengraph-ai/pull/127). More open in Flux.jl, LinearAlgebra.jl, Symbolics.jl and KernelAbstractions.jl.

### Tools

<a href="https://skillicons.dev"><img alt="Python, PyTorch, Julia, TypeScript, React, FastAPI, Linux" src="https://skillicons.dev/icons?i=py,pytorch,julia,ts,react,fastapi,linux&perline=7"></a>

Plus JAX, and some ESP32 firmware and PCB work when a project needs hardware. Finishing Class XII (CBSE).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
  <img alt="Streamlines of flow past a cylinder" src="assets/flow-light.svg" width="100%">
</picture>

<p align="center"><sub>The fringes above are the Williams crack-tip stress field and the streamlines are potential flow past a cylinder, both drawn by <a href="assets/gen.py">assets/gen.py</a>.</sub></p>
