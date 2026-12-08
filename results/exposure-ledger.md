# Exposure ledger

Every look at data before the seal.

| Date | Slice | Images | What was seen | Effect on design |
|---|---|---|---|---|
| 2026-12-05 | Development: Imagenette 320 val, images 0 to 4 of each class by sorted file name | 50 | Post-GELU curves for V2 FCMAE Atto, supervised V1 Atto, MAE ViT-B; GRN on versus off in V2 fine-tuned Atto at the fc2 input: per-image mean cosine distance 0.347 on, 0.087 off (paired difference mean 0.2595, sd 0.0276); top-1 39 of 50 on, 0 of 50 off | Cross-model ordering dropped as a premise; cohort sized from the sd 0.0276; mechanism check at the GRN input and output added |
| 2026-12-05 | Development: first image of the first class | 1 | Smoke test of the mechanism-check hooks: 12 blocks recorded, GRN output minus input 0.200, 0.150, 0.198, 0.085 in blocks 1 to 4 | None; confirms the hooks run |

The evaluation cohort (images 5 to 9 of each class) was not opened before the seal. The development result already points to H1; the sealed run tests whether it holds on unseen images and adds the within-block mechanism check, which was computed on one development image only, as a smoke test.
