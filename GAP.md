# Gap: ConvNeXt V2 GRN and feature collapse

## Demonstrated

- Section 4 and Figure 4 of arXiv 2301.00808v1: per-layer channel cosine distance (mean over all C^2 channel pairs of (1 - cos) / 2, after GELU in the MLP) averaged over 1,000 ImageNet-1K validation images. ConvNeXt V1 FCMAE (Base) falls from about 0.48 to about 0.18 to 0.25 in the deepest layers; ConvNeXt V2 FCMAE (Base) stays at about 0.41 to 0.49; supervised V1 stays at about 0.38 to 0.48 and drops to about 0.26 at the last layer; MAE ViT sits at about 0.35 to 0.40. Values are read off the plot; the paper gives no table and no error bars.
- Table 2: GRN removed at fine-tuning gives 78.8 top-1 (Base) against 84.6 with GRN in both stages. That ablation fine-tunes a model without GRN; it does not switch GRN off inside a trained model.
- Assumptions: one model size (Base), ImageNet-1K, one pre-training run per variant.

## Reproducible here

- The metric is inference only, so it can be measured on released timm Atto checkpoints (3.7M parameters): V2 FCMAE, V2 FCMAE fine-tuned, supervised V1, and MAE ViT-B. Data: Imagenette 320 px validation (3,925 images, 10 ImageNet classes) from the shared cache instead of ImageNet validation.
- Not reproducible: the V1 FCMAE curve, because no FCMAE pre-trained V1 checkpoint is released. Base-size curves are not measured; Atto is 24 times smaller.

## Weakness

- The collapse claim rests on one plot for one model size, without error bars.
- The paper argues GRN works by raising feature diversity, but it never measures diversity with GRN switched off in a trained V2 model. A trained V2 model could keep diverse features in its weights, with GRN acting as a scale correction; the paper's data cannot tell these apart.

## Prior work

- Not searched (quick depth). The paper's own Table 2 and Appendix D component table are the closest evidence; both retrain or fine-tune rather than ablate at inference. Later work that may cover an inference-time GRN ablation was not checked.

## Outcomes

- Useful: switching GRN off at inference in the fine-tuned V2 Atto lowers channel cosine distance at the GRN position by at least 0.02 (paired, per image) and lowers top-1 on the Imagenette classes; that ties the accuracy role of GRN to diversity.
- Tie: the cosine distance change falls within plus or minus 0.01 of zero while accuracy drops; GRN matters for accuracy but not through measured diversity.
- Failure: the baseline cannot show V2 FCMAE above supervised V1 at the last block on the development slice, so the Atto setting does not carry the paper's ordering and the extension is not interpretable.
