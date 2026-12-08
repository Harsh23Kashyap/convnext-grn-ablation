# Sources

All checked 2026-12-05.

## Paper

- Woo, Debnath, Hu, Chen, Liu, Kweon, Xie. ConvNeXt V2: Co-designing and Scaling ConvNets with Masked Autoencoders. CVPR 2023. arXiv 2301.00808v1, https://arxiv.org/abs/2301.00808v1. PDF sha256 5159ce5ca776a93330cd5184fd2b395b9cf698d4762f8a0311785d6acfd9e3d5; LaTeX source bundle (https://arxiv.org/e-print/2301.00808v1) sha256 83f05c62d4a06d00e672894483cc73dba1f4974cc61c60d3522635a66b080a0b. arXiv non-exclusive license. Used for the method, Figure 4, Tables 2 and 3, the Appendix B and D tables, and the authorship check.
- arXiv export API, http://export.arxiv.org/api/query?id_list=2301.00808,2301.02241. Used for author lists of both shortlisted papers.
- Xu et al. CiT: Curation in Training for Effective Vision-Language Data. arXiv 2301.02241v1, https://arxiv.org/abs/2301.02241. Shortlisted only.

## Code

- facebookresearch/ConvNeXt-V2, https://github.com/facebookresearch/ConvNeXt-V2, commit 2553895753323c6fe0b2bf390683f5ea358a42b9. MIT license for code; README states ImageNet pre-trained and fine-tuned models are CC-BY-NC. Used to check the reference GRN (models/utils.py).
- huggingface/pytorch-image-models (timm), https://github.com/huggingface/pytorch-image-models, commit 1fe0e65de3e52ecf83cd4bcc997d2c3abd9232cc. Apache-2.0. Used for GlobalResponseNorm, GlobalResponseNormMlp and ConvNeXtBlock.

## Model weights (Hugging Face, safetensors)

- timm/convnextv2_atto.fcmae, revision 1a67688b61fa12922bc86dab210c40f33129bd39, cc-by-nc-4.0
- timm/convnextv2_atto.fcmae_ft_in1k, revision 2de59190576d00653aabde4bcd4af7525a93ad1b, cc-by-nc-4.0
- timm/convnext_atto.d2_in1k, revision 435c0a8d02d5b872e90c8cde36887465982cb399, apache-2.0
- timm/vit_base_patch16_224.mae, revision a64dffd137c0cc3b09d9a1f55fa70fbddd3bf53a, cc-by-nc-4.0

Not downloaded yet; revisions recorded for later stages.

## Data

- Imagenette 2 (160 px), https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-160.tgz, 99,003,388 bytes (HTTP Content-Length). Repository https://github.com/fastai/imagenette, Apache-2.0 LICENSE; images are an ImageNet subset under ImageNet terms. Planned substitute for the paper's 1,000 ImageNet validation images. Not downloaded yet.
