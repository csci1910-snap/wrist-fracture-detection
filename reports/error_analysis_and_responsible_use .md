## Interpretability and error analysis

We evaluated 23 checkpoints across 11 model configurations trained on the `all-castpairs` configuration using the 2,943-image GRAZ test split. A detection requires a score of at least 0.90. A localization hit also requires the first predicted box to overlap an annotated fracture at IoU ≥ 0.50. The difference between detection recall and localization hit rate therefore measures the share of fracture images with an above-cutoff detection and a misplaced box.

**High-confidence misses on X-rays with casts.** Table 1 summarizes the GRAZ test results. For the small CNN, 96.6–98.6% of fractured cast images cleared the detection cutoff across three seeds, while only 73.6–76.8% met the localization criterion. About 21–23% of fractured cast images received an above-cutoff box with IoU below 0.50 against every annotated fracture box. The corresponding range on no-cast images was about 10–11%. The small CNN’s localization hit rate was 8.5–8.9 percentage points lower on cast images, and the original patient-bootstrap analysis found that the 95% confidence interval excluded zero for each seed. Regularized VGG16 had a smaller observed gap in its seed-42 run, with hit rates of 92.6% without casts and 90.1% with casts. Across three seeds, the tuned ViT’s mean localization hit rate was 88.7% without casts and 84.8% with casts, even though detection recall was higher with casts (98.5% versus 94.5%).

**False alarms on images labeled fracture-negative.** At the same cutoff, the small CNN flagged 83.9% of the 31 cast images labeled fracture-negative at each seed, compared with 30.5–48.6% of the 1,013 fracture-negative images without casts. The seed-42 ViT runs showed the same pattern. The plain model flagged 58.1% of fracture-negative X-rays with casts, compared with 6.0% without casts. The regularized model flagged 83.9% with casts and 7.3% without casts. The tuned model flagged 83.9% with casts and 11.6% without casts at seed 42.

Unless a specific seed is identified, the model comparison tables report the mean ± standard deviation across seeds 42, 1337, and 3407. Rows marked ¹ show individual seed-42 runs for reference. We calculated subgroup and external averages from the per-run results rounded to three decimal places in the explainability notebook.

| Model | Recall, no cast (%) | Recall, cast (%) | Hit rate, no cast (%) | Hit rate, cast (%) | False alarms, no cast (%) | False alarms, cast (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gradient boosting | 86.6 ± 0.5 | 89.7 ± 0.5 | 59.4 ± 1.6 | 36.6 ± 1.1 | 51.9 ± 1.2 | 76.3 ± 1.8 |
| Small CNN | 95.0 ± 1.4 | 97.8 ± 1.1 | 84.2 ± 1.9 | 75.4 ± 1.6 | 39.5 ± 9.1 | 83.9 ± 0.0 |
| VGG19 | 96.9 ± 1.6 | 97.8 ± 1.9 | 91.6 ± 1.7 | 89.0 ± 1.7 | 19.8 ± 12.7 | 77.4 ± 20.2 |
| Plain ViT-S/16 | 91.3 ± 1.5 | 94.9 ± 0.2 | 85.9 ± 2.3 | 82.7 ± 1.0 | 6.6 ± 3.1 | 59.1 ± 4.9 |
| Regularized ViT-S/16 | 92.8 ± 0.9 | 97.6 ± 0.6 | 86.8 ± 1.6 | 84.0 ± 0.6 | 8.4 ± 3.6 | 81.7 ± 6.7 |
| Tuned ViT-S/16 | 94.5 ± 0.6 | 98.5 ± 0.7 | 88.7 ± 0.3 | 84.8 ± 0.6 | 8.7 ± 2.8 | 80.6 ± 3.3 |
| VGG16¹ | 98.6 | 98.6 | 91.6 | 86.9 | 36.6 | 93.5 |
| Frozen VGG16¹ | 99.7 | 97.2 | 36.9 | 26.1 | 96.4 | 100.0 |
| Regularized VGG16¹ | 97.7 | 97.6 | 92.6 | 90.1 | 17.1 | 80.6 |
| Regularized VGG16 + dropout¹ | 97.8 | 98.0 | 91.3 | 87.9 | 19.8 | 74.2 |
| Regularized VGG19¹ | 95.8 | 96.4 | 91.4 | 89.5 | 10.2 | 74.2 |

*Table 1. GRAZ test results by cast status at the 0.90 cutoff. The fracture-positive groups included 1,111 images without casts and 788 with casts. The fracture-negative groups included 1,013 images without casts and 31 with casts.*

**What the models respond to.** Table 2 summarizes the attribution and masking results. Linear probes recovered cast status from the learned features. Across the small CNN’s three seeds, the percentage of total Grad-CAM activation that fell inside the annotated fracture boxes was 9.0–10.2 percentage points lower on cast images in the 80-image analysis sample. For regularized VGG16 at seed 42, median-fill masking of the fracture region with 32 pixels of padding lowered the fracture score by an additional 0.825 on no-cast images and 0.646 on cast images compared with an equal-area control mask. The paired patient-bootstrap 95% confidence intervals were [0.680, 0.922] and [0.497, 0.796], respectively. The small fracture-negative cast subgroup, possible differences in follow-up status and fracture visibility, and the lack of usable spatial cast annotations limit conclusions about what caused the errors. Several ViT runs also produced too few usable Grad-CAM maps for a reliable comparison of activation inside the fracture boxes.

| Interpretability check | Result |
| --- | --- |
| Small CNN share of total Grad-CAM activation inside annotated fracture boxes | 9.0–10.2 percentage points lower with casts across three seeds. At seed 1337, 54.0% without casts versus 45.0% with casts. |
| Regularized VGG16 fracture masking on images without casts | Additional score decrease of 0.825 versus the equal-area control (95% CI [0.680, 0.922]) |
| Regularized VGG16 fracture masking on images with casts | Additional score decrease of 0.646 versus the equal-area control (95% CI [0.497, 0.796]) |
| Small CNN Grad-CAM sanity checks on fracture-positive images without casts (seed 1337) | The mean correlation between trained and randomized maps was −0.043. Masking the 20% of pixels with the highest activation lowered the selected cell’s score by 0.947 on average, compared with 0.000 for the lowest 20%. |

*Table 2. Grad-CAM overlap uses an 80-image sample. Masking results use VGG16 seed 42 with median fill and 32 pixels of padding. Confidence intervals use a paired patient bootstrap.*

**Errors under distribution shift.** The processed evaluation included 1,281 FracAtlas hand images and 9,340 PediURF wrist crops from 5,120 cases. Tables 3 and 4 compare the same checkpoints on GRAZ and FracAtlas hand. FracAtlas hand image-level AUROC ranged from 0.452 to 0.638 across runs. Localization hit rates ranged from 0% to 16.5%. The plain and regularized ViT variants averaged above 84% localization on GRAZ and below 3% on FracAtlas. The tuned ViT averaged 87.1% on GRAZ and 15.8% on FracAtlas, a drop of 71.3 percentage points. On FracAtlas, regularized VGG16 missed 315 of 381 positive images below the detection cutoff and misplaced the box on another 48. It also flagged 120 of 900 negative images.

Fresh gradient-boosting predictions for seeds 42 and 1337 are provisional because of a scikit-learn checkpoint version mismatch.

| Model | AUROC | Recall (%) | Localization hit rate (%) | False alarms (%) |
| --- | ---: | ---: | ---: | ---: |
| Gradient boosting | 0.777 ± 0.014 | 87.9 ± 0.5 | 49.9 ± 1.2 | 52.7 ± 1.2 |
| Small CNN | 0.949 ± 0.006 | 96.2 ± 1.3 | 80.5 ± 1.8 | 40.8 ± 8.8 |
| VGG19 | 0.981 ± 0.001 | 97.3 ± 1.7 | 90.5 ± 1.4 | 21.6 ± 12.9 |
| Plain ViT-S/16 | 0.975 ± 0.003 | 92.8 ± 0.9 | 84.6 ± 1.7 | 8.1 ± 3.2 |
| Regularized ViT-S/16 | 0.978 ± 0.003 | 94.8 ± 0.8 | 85.7 ± 1.2 | 10.6 ± 3.7 |
| Tuned ViT-S/16 | 0.980 ± 0.001 | 96.2 ± 0.5 | 87.1 ± 0.3 | 10.9 ± 2.8 |
| VGG16¹ | 0.978 | 98.6 | 89.7 | 38.3 |
| Frozen VGG16¹ | 0.666 | 98.7 | 32.4 | 96.6 |
| Regularized VGG16¹ | 0.984 | 97.6 | 91.6 | 19.0 |
| Regularized VGG16 + dropout¹ | 0.983 | 97.9 | 89.9 | 21.5 |
| Regularized VGG19¹ | 0.983 | 96.1 | 90.6 | 12.1 |

*Table 3. Image-level results on the 2,943 GRAZ test X-rays. AUROC uses continuous scores. Recall, localization and false-alarm rates use the 0.90 cutoff.*

| Model | AUROC | Recall (%) | Localization hit rate (%) | False alarms (%) |
| --- | ---: | ---: | ---: | ---: |
| Gradient boosting | 0.477 ± 0.035 | 43.8 ± 7.5 | 0.1 ± 0.2 | 50.6 ± 9.7 |
| Small CNN | 0.502 ± 0.008 | 14.5 ± 4.2 | 1.0 ± 0.6 | 14.9 ± 4.1 |
| VGG19 | 0.522 ± 0.015 | 14.1 ± 4.4 | 1.8 ± 0.9 | 11.9 ± 6.9 |
| Plain ViT-S/16 | 0.463 ± 0.009 | 23.0 ± 5.9 | 2.5 ± 0.1 | 25.3 ± 6.1 |
| Regularized ViT-S/16 | 0.502 ± 0.045 | 32.4 ± 12.4 | 2.1 ± 0.5 | 32.3 ± 5.3 |
| Tuned ViT-S/16 | 0.628 ± 0.011 | 58.8 ± 1.6 | 15.8 ± 1.0 | 40.0 ± 2.1 |
| VGG16¹ | 0.523 | 18.4 | 3.1 | 16.2 |
| Frozen VGG16¹ | 0.503 | 71.7 | 0.0 | 72.8 |
| Regularized VGG16¹ | 0.523 | 17.3 | 4.7 | 13.3 |
| Regularized VGG16 + dropout¹ | 0.495 | 22.3 | 3.7 | 19.9 |
| Regularized VGG19¹ | 0.518 | 5.5 | 0.5 | 7.8 |

*Table 4. Image-level results on the original FracAtlas hand images at the same cutoff and first-box IoU criterion as GRAZ. The set included 381 positive and 900 negative images.*

**FracAtlas orientation.** In a separate experiment, we flipped the same FracAtlas images and their annotation boxes vertically. Table 5 shows that the localization hit rate increased by 15.5 percentage points for the regularized ViT and 2.2 percentage points for the tuned ViT.

| Model | Original | Vertically flipped |
| --- | ---: | ---: |
| Regularized ViT-S/16 | 2.1% ± 0.5% | 17.6% ± 0.5% |
| Tuned ViT-S/16 | 15.8% ± 1.0% | 18.0% ± 0.6% |

*Table 5. FracAtlas localization hit rates before and after a vertical flip, averaged across three seeds. Only the regularized and tuned ViT were evaluated in this experiment.*

The models generally localized fractures more accurately on images without casts. The FracAtlas orientation experiment also showed that image orientation influenced localization, particularly for the regularized ViT. Although flipping the images improved localization, performance remained below that of the GRAZ test set. These findings highlight the challenges of generalizing to X-rays with different imaging characteristics. The external evaluation did not isolate the effect of casts, so we cannot attribute the drop on FracAtlas to cast use.

**PediURF.** The evaluation uses wrist crops from forearm-fracture cases. Its negative label identifies a crop from a midshaft or proximal fracture case. The case-level score takes the maximum across the available views. ViT-S/16 at seed 42 reached 0.819 case-level AUROC, with 64.5% recall and an 8.4% false-alarm rate at the fixed cutoff. The regularized ViT run at the same seed reached 0.769 case-level AUROC, with 68.5% recall and a 25.7% false-alarm rate. These case-level results use the PediURF crop labels. Table 6 reports both image-level and case-level results. PediURF does not provide fracture boxes for these crops, so we could not evaluate localization.

| Model | Image AUROC | Image recall (%) | Image false alarms (%) | Case AUROC | Case recall (%) | Case false alarms (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gradient boosting | 0.556 ± 0.017 | 51.8 ± 4.3 | 42.6 ± 5.4 | 0.554 ± 0.021 | 70.5 ± 4.9 | 61.3 ± 5.9 |
| Small CNN | 0.744 ± 0.011 | 74.0 ± 5.9 | 46.4 ± 10.4 | 0.785 ± 0.009 | 84.4 ± 4.8 | 64.4 ± 11.8 |
| VGG19 | 0.772 ± 0.003 | 68.5 ± 6.8 | 26.7 ± 15.3 | 0.801 ± 0.004 | 77.2 ± 6.6 | 39.8 ± 21.0 |
| Plain ViT-S/16 | 0.775 ± 0.011 | 57.5 ± 3.9 | 8.3 ± 3.9 | 0.811 ± 0.007 | 67.0 ± 3.7 | 13.2 ± 5.8 |
| Regularized ViT-S/16 | 0.763 ± 0.025 | 61.9 ± 4.3 | 14.2 ± 6.8 | 0.799 ± 0.026 | 71.0 ± 4.7 | 22.2 ± 10.2 |
| Tuned ViT-S/16 | 0.753 ± 0.003 | 63.5 ± 0.9 | 17.3 ± 2.1 | 0.794 ± 0.003 | 73.4 ± 0.6 | 26.8 ± 3.1 |
| VGG16¹ | 0.769 | 75.5 | 43.7 | 0.802 | 84.3 | 60.7 |
| Frozen VGG16¹ | 0.667 | 85.9 | 73.9 | 0.699 | 93.6 | 86.3 |
| Regularized VGG16¹ | 0.778 | 70.6 | 27.8 | 0.807 | 78.5 | 41.7 |
| Regularized VGG16 + dropout¹ | 0.782 | 72.8 | 33.4 | 0.810 | 81.0 | 49.2 |
| Regularized VGG19¹ | 0.771 | 63.7 | 14.8 | 0.803 | 72.5 | 23.7 |

*Table 6. PediURF results at the 0.90 cutoff. The evaluation included 6,093 positive crops out of 9,340 and 3,296 positive cases out of 5,120.*

## Responsible AI

**Distribution-shift risk.** The models performed worse on the external datasets than on GRAZ. On FracAtlas hand, the tuned ViT correctly localized 15.8% of fractures and flagged 40.0% of negative images at the 0.90 cutoff. On PediURF, the plain ViT run with a case-level AUROC of 0.819 still missed more than a third of positive cases at that cutoff.

Before using the model at another hospital, we would test it on images that reflect the patients and X-ray views it would encounter there. We would check how often it misses fractures, flags images without fractures, or places boxes in the wrong spot. We would also check how well its confidence scores reflect actual performance and report results separately for images with and without casts. We would choose the cutoff on validation data and assess it on a separate test set.

**Foreseeable misuse.** The results show two ways the model can be misleading on X-rays with casts. In a high-confidence localization miss, the model gives a score of at least 0.90 but puts the box in the wrong place. In a false alarm, the model flags an X-ray that was labeled fracture-negative. A low score also cannot rule out a fracture, since the model sometimes misses fractures altogether.

For now, the model can be used to study these errors. If further testing on new patients supports clinical use, it could highlight an area for a clinician to check. The clinician would still read the entire X-ray. The model’s output alone should never determine whether a fracture is ruled out, how urgently a child is seen, or whether the child can go home. Using the model on adults, other body parts, or different types of images would require separate testing.
