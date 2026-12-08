# Substance

## What an expert learns

In the released ConvNeXt V2 Atto fine-tuned checkpoint, GRN itself raises channel cosine distance across its own position (0.155, 95% CI 0.150 to 0.161, 50 images), and making GRN identity at inference drops fc2-input diversity from 0.350 to 0.088 and top-1 from 34 of 50 to 0 of 50.

## Strongest objection

Zeroing GRN at inference without retraining puts every later layer on inputs it never saw, so the top-1 collapse would follow from almost any large perturbation and does not show that diversity is what the network needs; a model fine-tuned without GRN, or a scale-matched identity replacement, would be needed to separate the two. The study is also one small model on 50 images of 10 classes.

## Auditor verdict

Accept. All 8 claims trace to saved results that a separately written validator recomputed (21 of 21 checks, 8 of 8 planted corruptions rejected) and a clean rerun matched (50 of 50 rows). The strongest objection above stands and is stated on the site and in the email: the result shows dependence on GRN in this checkpoint, not that lost diversity causes the accuracy drop.
