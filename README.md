<a href="https://shauryaattreya.com">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Shaurya Attreya. I teach neural networks some physics, then try to catch them being wrong. Panels show fracture, fluids, air quality, imaging, physics labs and neural nets." src="assets/banner-light.svg" width="100%">
</picture>
</a>

<p align="center">
  <a href="https://shauryaattreya.com"><img alt="Website" src="https://img.shields.io/badge/shauryaattreya.com-0b0f17?style=flat-square&labelColor=0b0f17&color=39c5cf"></a>
  <a href="https://doi.org/10.5281/zenodo.24737971"><img alt="DOI" src="https://zenodo.org/badge/DOI/10.5281/zenodo.24737971.svg"></a>
  <a href="https://linkedin.com/in/shaurya-attreya"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-shaurya--attreya-0a66c2?style=flat-square"></a>
</p>

I'm in my last year of school (CBSE Class XII). Most of what I build is machine learning that has to agree with physics: finding crack tips in strain fields, forecasting air pollution in Delhi, running fluid simulations on a GPU and reading knee MRIs. I write the evaluation rules down before I train anything, and I report what came out, bad numbers included.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/metrics-dark.svg">
  <img alt="333/334 crack tips within 2 mm; 2.1 billion lattice cell updates per second; median K_I error 0.5–0.6 %; knee MRI imaging AUC 0.8125" src="assets/metrics-light.svg" width="100%">
</picture>

### Lab notebook

| Project | Question | Result | What went wrong |
|---|---|---|---|
| [WilliamsVarPro](https://github.com/ShauryaAttreya37/WilliamsVarPro) | Can you find a crack tip without labelled training data? | Refining the network's estimate with the Williams series cut median K<sub>I</sub> error from 1.3–6.5 % to 0.5–0.6 % | The public CrackMNIST v2.0.0 dataset had two errors in it. I reported both to its authors. |
| [CrackTwin-Trust](https://github.com/ShauryaAttreya37/CrackTwin-Trust) | When should you trust a crack-tip prediction? | 333 of 334 tips landed within 2 mm on a DLR experiment the model never trained on (median error 0.801 mm) | My first try, a PINN, couldn't find the tip from sparse data. When parts of the image were hidden, the model's confidence scores were close to chance. |
| [Aether Smart Badge](https://github.com/ShauryaAttreya37/aether-smart-badge) | How much PM2.5 will you breathe tomorrow in Delhi? | On a winter it never saw, the model in the app beat a "same as today" forecast at +24 h (RMSE 84.62 vs 99.46) | The Fourier Neural Operator beat that baseline at +6, +48 and +72 h but not at +24 h, so it didn't go in. |
| [LBM on GPU](https://github.com/ShauryaAttreya37/High-Performance-LBM-On-GPU-) | How fast can I make a lattice Boltzmann solver? | 2.1 billion cell updates per second on GPU | — |
| [RSNA Knee MRI](https://github.com/ShauryaAttreya37/rsna-knee-mri) | Can radiology reports label the scans nobody annotated? | Combining three label sources raised imaging AUC from 0.7239 to 0.8125 | It's a research prototype, not a clinical tool. |
| [Physiverse](https://github.com/ShauryaAttreya37/physiverse) | What if physics class had simulations you could poke at? | Labs with live plots, theory and quizzes, from Class 9 to university | — |

### Papers

- *Williams-series refinement and label-free crack-tip localisation in digital image correlation fields.* Under review at Theoretical and Applied Fracture Mechanics.
- The code, protocol, results and weights behind it: [doi.org/10.5281/zenodo.24737971](https://doi.org/10.5281/zenodo.24737971)
- *When sensor consistency helps and harms transferred crack-tip localization.* Preprint: [doi.org/10.5281/zenodo.23830827](https://doi.org/10.5281/zenodo.23830827)

### Open source

I send fixes to the Julia packages I use. Merged so far: [StaticArrays.jl](https://github.com/JuliaArrays/StaticArrays.jl/pull/1371), [Meshes.jl](https://github.com/JuliaGeometry/Meshes.jl/pull/1488), [CoordRefSystems.jl](https://github.com/JuliaEarth/CoordRefSystems.jl/pull/380), [oneAPI.jl](https://github.com/JuliaGPU/oneAPI.jl/pull/765), [BenchmarkProfiles.jl](https://github.com/JuliaSmoothOptimizers/BenchmarkProfiles.jl/pull/127) and [KaimonSlate.jl](https://github.com/kahliburke/KaimonSlate.jl/pull/95), plus [opengraph-ai](https://github.com/OpenGraphAI/opengraph-ai/pull/127) from my internship at OpenGraph AI. Still waiting on review: Flux.jl, LinearAlgebra.jl, Symbolics.jl, KernelAbstractions.jl and a few others.

### Tools

<a href="https://skillicons.dev"><img alt="Python, PyTorch, Julia, TypeScript, React, FastAPI, Linux" src="https://skillicons.dev/icons?i=py,pytorch,julia,ts,react,fastapi,linux&perline=7"></a>

Mostly Python, PyTorch, JAX and Julia. TypeScript and React when something needs a web page. Aether also needed ESP32 firmware and a PCB.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
  <img alt="Streamlines of flow past a cylinder" src="assets/flow-light.svg" width="100%">
</picture>

<p align="center"><sub><a href="assets/gen.py">assets/gen.py</a> draws the banner and the flow line above. The crack fringes come from the Williams series and the streamlines from potential flow around a cylinder. The air-quality and imaging panels are illustrations, not real data. I typeset the equation in LaTeX.</sub></p>
