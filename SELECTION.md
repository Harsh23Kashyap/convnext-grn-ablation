# Paper selection: Saining Xie, NYU

Checked 2026-12-05. Speed-first rule: shortlist at most 2 papers and take the first that passes the feasibility gate (pip code, public data, primary experiment under about 15 minutes on a CPU, so under 30 minutes with its clean rerun).

## Shortlist

1. ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders (CVPR 2023). Gated first; passes.
2. CiT: Curation in Training for Effective Vision-Language Data (arXiv 2301.02241, 2023). Not gated, because paper 1 passed.

## Candidate 1: ConvNeXt V2

- Venue and year: CVPR 2023, DOI 10.1109/CVPR52729.2023.01548
- Open access: https://arxiv.org/abs/2301.00808 (v1, 2 Jan 2023)
- Authors: Sanghyun Woo (KAIST), Shoubhik Debnath, Ronghang Hu, Xinlei Chen, Zhuang Liu (Meta AI, FAIR), In So Kweon (KAIST), Saining Xie (New York University). Xie is last author (7 of 7) and the marked corresponding author, with an NYU affiliation in the paper's author block.
- Code: https://github.com/facebookresearch/ConvNeXt-V2, commit 2553895753323c6fe0b2bf390683f5ea358a42b9. LICENSE file: MIT. README: "released under the MIT license except ImageNet pre-trained and fine-tuned models which are licensed under a CC-BY-NC."
- Code used here: timm (https://github.com/huggingface/pytorch-image-models, commit 1fe0e65de3e52ecf83cd4bcc997d2c3abd9232cc), Apache-2.0 LICENSE, installs with pip. Its GlobalResponseNorm matches the upstream GRN (L2 norm over H and W, divided by the channel mean plus 1e-6, then gamma * (X * Nx) + beta + X).
- Checkpoints (Hugging Face, safetensors available):
  - timm/convnextv2_atto.fcmae (FCMAE pre-trained V2, 3.7M parameters), cc-by-nc-4.0
  - timm/convnextv2_atto.fcmae_ft_in1k (fine-tuned), cc-by-nc-4.0
  - timm/convnext_atto.d2_in1k (supervised V1 Atto trained by timm), apache-2.0
  - timm/vit_base_patch16_224.mae (MAE ViT-B), cc-by-nc-4.0
  - No FCMAE pre-trained ConvNeXt V1 checkpoint is released in timm (a Hugging Face search of the timm namespace for "fcmae" returned 26 models, all ConvNeXt V2). The paper's collapsed V1 FCMAE curve cannot be measured from released weights.
- Data: the paper uses 1,000 ImageNet-1K validation images for the cosine distance analysis. ImageNet requires a login. Public substitute: Imagenette 160 px (fast.ai, about 99 MB, repository LICENSE Apache-2.0; images are a 10-class ImageNet subset under ImageNet terms).
- Feasibility gate:
  - Authorship: pass (last and corresponding author, NYU affiliation).
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: pass (timm via pip, safetensors weights).
  - Data: pass with a substitution (Imagenette instead of ImageNet val; 10 classes instead of 1,000).
  - Compute fit: pass. The probe is inference only: forward passes of a 3.7M-parameter model on a few hundred 224 px images and a per-layer channel cosine distance. Conservative estimate under 10 minutes on a CPU laptop including the ViT-B MAE reference; the GRN-off ablation on the fine-tuned Atto is a second pass of the same size. No training, no compiled toolchain, no timing claims.
  - Scale: Figure 4 reports the effect for ConvNeXt-Base. Atto is 24 times smaller (3.7M vs 89M). Whether the V2 FCMAE curve stays high at Atto scale is a question for the probe, not an assumption.
- Substance scores:
  - Scientific value 24 of 30: GRN is a three-line layer, and the paper's evidence that it prevents feature collapse is one plot (Figure 4) for one model size.
  - Centrality 23 of 25: GRN and the collapse analysis are the paper's main architectural claim.
  - Headroom 15 of 20: the paper never measures what happens when GRN is switched off in a trained V2 model at inference, and never reports the analysis below Base size.
  - Scale invariance 11 of 15: the measurement itself is cheap at any size; the paper's V1 FCMAE comparison point is not released.
  - Application and fit 8 of 10: matches the field hint (inference-only probe of a small released ConvNeXt checkpoint).
  - Total 81 of 100.

## Candidate 2: CiT

- arXiv 2301.02241 (v1, 5 Jan 2023), technical report. Authors from the arXiv API: Hu Xu, Saining Xie, Po-Yao Huang, Licheng Yu, Russell Howes, Gargi Ghosh, Luke Zettlemoyer, Christoph Feichtenhofer. Xie is second author.
- Not gated and not scored: candidate 1 passed first. A data-curation method trained with a CLIP-style loss would likely need training, which the CPU-only gate rules out, but this was not checked.

## Chosen paper

Chosen paper: ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders (arXiv 2301.00808v1). It was the first shortlisted paper to pass the gate. The result reproduced is the feature cosine distance analysis (Section 4, Figure 4) on released Atto checkpoints, with a GRN-off inference ablation as the probe.
