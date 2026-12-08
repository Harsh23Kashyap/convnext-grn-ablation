# Ideas

## Candidates

1. Inference-time GRN ablation in the fine-tuned V2 Atto: zero GRN gamma and beta (GRN becomes identity), measure channel cosine distance at the GRN output position and top-1 on the 10 Imagenette classes. Cheap, inference only.
2. Scale check of Figure 4: measure the per-block curve on V2 FCMAE Atto and supervised V1 Atto and compare with the Base curves read off the plot.
3. Per-block GRN ablation: switch GRN off in one stage at a time to find where diversity and accuracy depend on it most.
4. Replace GRN at inference with a fixed per-channel scale fitted to match GRN output norms on a calibration slice; if accuracy recovers, GRN acts as a scale correction in a trained model.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the ConvNeXt V2 paper itself (arXiv 2301.00808v1): Table 2 removes GRN at fine-tuning (78.8 against 84.6) and Appendix D varies GRN components, but both retrain. No search was made for later work that ablates GRN at inference.

## Chosen hypothesis

Candidate 1, with candidate 2 as the baseline. Mechanism: GRN divides each channel's spatial L2 norm by the mean over channels, so channels with above-average energy are amplified relative to the rest; if this competition is what keeps channels distinct, removing it should make the fc2 inputs more alike across channels.

- H1 (diversity): with GRN off, the per-image mean over 12 blocks of channel cosine distance at the fc2 input drops by at least 0.02, and top-1 drops.
- H0 (scale only): top-1 drops but the cosine distance change stays within plus or minus 0.01.
- H2 (redundant): top-1 changes by less than 2 points and cosine distance by less than 0.01.

These three are told apart by the paired cosine distance change (primary) and the paired top-1 change (secondary).
