## Interpretability and error analysis

We evaluated 20 checkpoints trained on the `all-castpairs` configuration using the 2,943-image GRAZ test split. A detection requires a score of at least 0.90. A localization hit also requires the first predicted box to overlap an annotated fracture at IoU ≥ 0.50. The difference between detection recall and localization hit rate therefore measures the share of fracture images with an above-cutoff detection and a misplaced box.

**High-confidence misses on X-rays with casts.** Table 1 summarizes the GRAZ test results. For the small CNN, 96.6–98.6% of fractured cast images cleared the detection cutoff across three seeds, while only 73.6–76.8% met the localization criterion. About 21–23% of fractured cast images received an above-cutoff box with IoU below 0.50 against every annotated fracture box. The corresponding range on no-cast images was about 10–11%. The small CNN’s localization hit rate was 8.5–8.9 percentage points lower on cast images, and the patient-bootstrap 95% confidence interval excluded zero for each seed. Regularized VGG16 had a smaller observed gap in its seed-42 run, with hit rates of 92.6% without casts and 90.1% with casts.

**False alarms on images labeled fracture-negative.** At the same cutoff, the small CNN flagged 83.9% of the 31 cast images labeled fracture-negative at each seed, compared with 30.5–48.6% of the 1,013 fracture-negative images without casts. Regularized VGG16 at seed 42 also showed this pattern, with false-alarm rates of 80.6% with casts and 17.1% without casts.

| GRAZ test result | Without casts | With casts |
| --- | ---: | ---: |
| Small CNN detection recall on fractured images | 93.4–95.9% | 96.6–98.6% |
| Small CNN localization hit rate on fractured images | 82.1–85.7% | 73.6–76.8% |
| Small CNN false-alarm rate on fracture-negative images | 30.5–48.6% | 83.9% |
| Regularized VGG16 localization hit rate on fractured images | 92.6% | 90.1% |
| Regularized VGG16 false-alarm rate on fracture-negative images | 17.1% | 80.6% |

*Table 1. GRAZ test results by cast status at the 0.90 cutoff. Small CNN ranges span three seeds. Regularized VGG16 uses seed 42. The fracture-negative groups included 1,013 images without casts and 31 with casts.*

**What the models respond to.** Table 2 summarizes the attribution and masking results. Linear probes recovered cast status from the learned features. Across the small CNN’s three seeds, the share of Grad-CAM activation within the fracture boxes was 9.0–10.2 percentage points lower on cast images in the 80-image analysis sample. For regularized VGG16 at seed 42, median-fill masking of the fracture region with 32 pixels of padding lowered the fracture score by an additional 0.825 on no-cast images and 0.646 on cast images compared with an equal-area control mask. The paired patient-bootstrap 95% confidence intervals were [0.680, 0.922] and [0.497, 0.796], respectively. The small fracture-negative cast subgroup, possible differences in follow-up status and fracture visibility, and the lack of usable spatial cast annotations limit conclusions about what caused the errors. Several ViT runs also produced too few usable Grad-CAM maps for a reliable comparison of activation inside the fracture boxes.

| Interpretability check | Result |
| --- | --- |
| Small CNN Grad-CAM activation inside fracture boxes | 9.0–10.2 percentage points lower with casts across three seeds |
| Regularized VGG16 fracture masking on images without casts | Additional score decrease of 0.825 versus the equal-area control (95% CI [0.680, 0.922]) |
| Regularized VGG16 fracture masking on images with casts | Additional score decrease of 0.646 versus the equal-area control (95% CI [0.497, 0.796]) |

*Table 2. Grad-CAM overlap uses an 80-image sample. Masking results use VGG16 seed 42 with median fill and 32 pixels of padding. Confidence intervals use a paired patient bootstrap.*

**Errors under distribution shift.** The processed evaluation included 1,281 FracAtlas hand images and 9,340 PediURF wrist crops from 5,120 cases. These counts describe the processed evaluation subsets. FracAtlas hand image-level AUROC ranged from 0.452 to 0.539 across runs. Localization hit rates ranged from 0% to 4.7%. As shown in Table 3, regularized VGG16 at seed 42 missed 315 of 381 positive images below the cutoff and placed the box incorrectly on another 48. PediURF uses wrist crops from forearm-fracture cases. Its negative label identifies a crop from a midshaft or proximal fracture case. The case-level score takes the maximum across the available views. ViT-S/16 at seed 42 reached 0.819 case-level AUROC, with 64.5% recall and an 8.4% false-alarm rate at the fixed cutoff. PediURF supports detection-error analysis under this crop-label definition. Fresh gradient-boosting predictions for seeds 42 and 1337 are provisional because of a scikit-learn checkpoint version mismatch.

| Dataset and run | Result |
| --- | --- |
| FracAtlas hand, all runs | Image-level AUROC 0.452–0.539. Localization hit rate 0–4.7%. |
| FracAtlas hand, regularized VGG16, seed 42 | 315 missed detections and 48 misplaced boxes among 381 positives. 120 false alarms among 900 negatives. |
| PediURF, plain ViT-S/16, seed 42 | AUROC 0.819. At the 0.90 cutoff, 35.5% of positive cases missed and 8.4% of negative cases flagged. |

*Table 3. External performance and selected errors from notebook 2.2. FracAtlas counts are image-level. PediURF rates are case-level.*

## Responsible AI

**Distribution-shift risk.** The external tests showed that strong performance on GRAZ did not carry over consistently. On FracAtlas hand, the continuous scores ranked fracture-positive and fracture-negative images near chance, and localization hit rates were low at the 0.90 cutoff. On PediURF, even the ViT run with 0.819 case-level AUROC missed more than a third of positive cases at that cutoff. Before considering use at a new site, the team would define the intended population and image views, then measure missed fractures, false alarms, localization, and score calibration on representative data from that site, with cast and no-cast results reported separately. Threshold selection would use separate validation data. The held-out evaluation would remain independent.

**Foreseeable misuse.** The proposal identifies the risk of using a low score to send a child home without a clinician reading the X-ray, or treating a convincing box as the location of the fracture. The confident localization misses and false alarms on cast images illustrate both risks. The current evidence supports retrospective research and error review. A future workflow could show a suggested region for a clinician to inspect after prospective validation. Every image would still receive a clinician's reading, and model output alone would never determine discharge, triage priority, or whether a fracture is ruled out. Use on adults, other body parts, or image types outside the validated scope would require separate evaluation.
