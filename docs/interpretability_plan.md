# Interpretability Plan

## Objective

The goal is to understand whether the wrist fracture localization models focus on the actual fracture or use casts as a shortcut. The analysis will focus on the all-castpairs training configuration.

## Hypotheses

- The models are expected to rely on features within the fracture region.
- Masking the fracture should affect predictions more than masking
  an unrelated region.
- Cast-related information may still be present in the learned features.
- Cast-related shortcuts may contribute to localization errors and
  lower performance under distribution shift.

## Methods

### 1. Cast versus no-cast performance

Compare prediction scores and localization performance between
images with and without casts.

### 2. Progressive fracture ablation

Mask the annotated fracture region and expand the mask by 8, 16,
and 32 pixels. Compare the results with a control mask of equal
size outside the fracture region.

### 3. Grad-CAM

Generate heatmaps to identify which regions contribute to the
model's predictions. Include correct localizations, missed
fractures, and normal images with and without casts.

### 4. Occlusion maps

Slide a 32 × 32 gray patch across the image in 16-pixel steps.
Record the drop in the image score at each position to generate
a heatmap. Use the same images selected for Grad-CAM.

### 5. Representation-level analysis

Train logistic regression on frozen CNN features to determine
whether the learned representations contain information about
fracture status and cast presence.

### 6. Sanity checks

- Compare Grad-CAM maps from trained and randomly initialized models.
- Repeat the weight-randomization check for occlusion maps.
- Compare prediction score reductions after masking high-activation
  and low-activation pixels.

## Evaluation Metrics

- Image-level ROC-AUC
- Mean IoU
- Localization hit rate (IoU >= 0.5)
- Prediction score reduction
- Activation within annotated fracture regions
- Pearson correlation between trained and randomized maps
- Linear probe ROC-AUC
- Patient-level bootstrap 95% confidence intervals

## Error Analysis and Distribution Shift

Analyze successful and failed fracture localizations to understand where the models struggle and whether cast presence contributes to these errors. Relate these findings to model performance on the held-out dataset.

## Limitations

Masking parts of an X-ray may hide important features around the fracture or alter the image. Without annotations showing cast locations, directly masking casts may not be possible. Images with and without casts may also differ because of follow-up visits.