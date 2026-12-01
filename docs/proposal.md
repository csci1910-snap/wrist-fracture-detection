# Proposal

## Title

Finding the fracture or the cast? Grid fracture detectors on pediatric wrist X-rays (GRAZPEDWRI-DX): small CNN vs VGG vs ViT

**Team:** Team Snap (GitHub organization `csci1910-snap`)  
**Repository:** https://github.com/csci1910-snap/wrist-fracture-detection  
**Date:** December 1, 2026

| Member | GitHub handle | Primary role | Work streams owned |
|---|---|---|---|
| Fahim Ahamed | @f-a-tonmoy | data engineering | data pipeline; model training: simple neural baseline, deep model 2 (VGG), deep model 3 (ViT); uncertainty (seeds, model comparison) |
| Zahra Khan | @ZahraKhan1812 | analysis | interpretability and error analysis; experiments: non-deep baseline |
| Lloyd Empedrado | @lempedrado | documentation and repository management | documentation; repository; experiments: deep model 1 (small CNN), ablation, distribution-shift evaluation |

---

## 1. Question and stakeholder

- **Task:** the input is one wrist X-ray of a child, resized to 512x256. The output is a fracture score for each 16x16 px cell of a 32x16 grid, plus a box around each predicted fracture. An image counts as fractured when a cell score is above a cut-off chosen on val. A correct prediction marks a fractured image as fractured and puts the box on the fracture, for example a box over a buckle of the distal radius on a 9-year-old's front view.
- **Stakeholder:** an emergency doctor reading a child's wrist X-ray at the first visit, often before a radiologist does. In low-resource areas there is often no radiologist, so the doctor's reading is the only one. The doctor decides whether to treat the wrist as fractured (splint, follow-up) or send the child home.
- **Why deep learning:** a fracture is a small, local change in the bone edge whose look depends on age, growth plates and view. Hand-made features per cell (HOG, SIFT) with logistic regression or gradient boosting cannot learn these shapes well; convolutional and transformer models learn them from the pixels.

## 2. Prior work

| Source (with link) | Data | Method | Reported result |
|---|---|---|---|
| **Fracture detection** | | | |
| [Nagy et al. 2022](https://doi.org/10.1038/s41597-022-01328-z) | GRAZPEDWRI-DX (the dataset paper); images split at random, so one child can be in both train and test | YOLOv5m box detector, COCO pretrained | finds fractures with mAP@0.5 of 0.933 on 1,000 test images |
| [Ju and Cai 2023](https://doi.org/10.1038/s41598-023-47460-7) | GRAZPEDWRI-DX | YOLOv8 box detector with data augmentation | mAP@0.5 of 0.638, averaged over all labeled object types, not only fractures |
| [Patwary and Toma 2026](https://doi.org/10.3390/app16146853) | GRAZPEDWRI-DX (children) and FracAtlas (all ages); a model trained on one is tested on the other | ResNet-50 fracture classifiers | 82.2% accuracy on its own test set, but on the other dataset it called every image a fracture (specificity 0%) |
| **Shortcut learning** | | | |
| [Geirhos et al. 2020](https://doi.org/10.1038/s42256-020-00257-z) | many image tasks | review | defines shortcuts: rules that score well on the usual test data but fail when conditions change |
| [Zech et al. 2018](https://doi.org/10.1371/journal.pmed.1002683) | chest X-rays from 3 hospitals | CNN for pneumonia | the CNN picked up which hospital an image came from; sorting by hospital alone gave AUC 0.861, and the model did worse at new hospitals |
| [DeGrave et al. 2021](https://doi.org/10.1038/s42256-021-00338-7) | COVID-19 chest X-rays | CNNs, checked with explainable AI | the models relied on text markers and other cues outside the lungs, not on the disease |

What this means for us:
- **Fracture detection:** box detectors score high on GRAZPEDWRI-DX, and models trained on it fail on other datasets. None of these works checks whether the model looks at the fracture or at the cast.
- **Shortcut learning:** the chest X-ray studies are not about fractures. We cite them because they show X-ray models scoring well by using a cue that comes with the label (the hospital, a text marker) instead of the disease. In our data the cast is such a cue: almost every image with a cast is fractured.
- **What we add:** we split by child, score first visits (no cast) separately, test directly whether the models use the cast, and test on two external datasets from other hospitals (FracAtlas and PediURF).

## 3. Data

- **Source and license:** GRAZPEDWRI-DX, [doi:10.6084/m9.figshare.14825193](https://doi.org/10.6084/m9.figshare.14825193), v2, downloaded 2026-10-13, CC BY 4.0.
- **Downloaded:** yes, 16.3 GB zip. Fahim has it; every member can download it with the steps in `data/README.md`.
- **Size and format:** 20,327 16-bit grayscale PNGs of 6,091 children, about 560x1,030 px, front and side views, ages 0-19. Fracture boxes drawn by pediatric radiologists.
- **Labels:** 13,550 fractured and 6,777 normal images (2:1). An image is fractured if it has a fracture box.
- **Known problems:**
  - The same child appears in up to 30 images: we split by `patient_id`.
  - 28% of images show a cast, and almost every cast image is fractured: we score first visits separately and add cast crops with the fracture cut out to the train set (`all-castpairs`).
  - An L/R text marker is on almost every image: removed in the 0.1 data pipeline notebook.

## 4. Evaluation plan

- **Splits:** 70/15/15 by `patient_id` with seed 42 (train 14,182 / val 3,202 / test 2,943 images), written as the `split` column of `data/processed/graz.csv` by the 0.1 data pipeline notebook. Model choice uses val only; test is scored once at the end.
- **Held-out distribution-shift setting:** FracAtlas hand images (1,281 images, 381 fractured; Bangladesh, adults and children, hands) and PediURF (9,340 images, 6,093 fractured; China, children, forearm cut to the wrist end; a distal fracture counts as fractured, a midshaft or proximal one as normal). Different hospitals, machines, ages and body parts. Used for no training or model choice.
- **Primary metric:** image-level ROC AUC on first-visit images. The doctor decides at the first visit, before any cast.
- **Secondary metrics:** ROC AUC on all images, sensitivity and specificity at the cut-off chosen on val, share of fractured images whose first box has IoU >= 0.5 with a true box. PediURF has no boxes, so no box hit rate there.
- **Uncertainty:** 3 seeds (42, 1337, 3407) per main number, reported as mean ± std.

## 5. Baselines

| Baseline | Model | Input features or representation | Owner |
|---|---|---|---|
| Non-deep | logistic regression and gradient boosting per grid cell | HOG and SIFT features per cell | Zahra |
| Simple neural | frozen VGG16 with a linear (1x1 conv) head per cell | VGG16 ImageNet features after pool4 | Fahim |

A trivial predictor that gives every image the same score has ROC AUC 0.5.

## 6. Planned deep models and ablation

All three use the same 32x16 grid head, loss and training loop, so only the backbone differs.

| Model | Architecture and input | Pretrained? (which checkpoint) | Why it suits this data | Owner |
|---|---|---|---|---|
| Deep model 1 | small CNN, 5 conv blocks, 512x256 gray input | no, trained from scratch | shows what the data alone can teach | Lloyd |
| Deep model 2 | VGG16 and VGG19 cut after pool4, 512x256 input | ImageNet (torchvision `IMAGENET1K_V1`) | pretrained edge and shape filters; pool4 gives the 16 px grid | Fahim |
| Deep model 3 | ViT-S/16, 512x256 input gives 32x16 patch tokens | ImageNet-21k, fine-tuned on ImageNet-1k (timm `vit_small_patch16_224.augreg_in21k_ft_in1k`) | a different kind of model: attention over the whole image; one token per grid cell | Fahim |

**Ablation:** on the small CNN, one factor at a time. The small CNN is the cheapest model to retrain.

| Factor | Settings compared | Expected effect | Owner |
|---|---|---|---|
| Cast crops in training | `all-castpairs` vs `all` | without the crops, more reliance on the cast: a larger gap between all-image and first-visit AUC | Lloyd |
| Weight on fracture cells (`POS_WEIGHT`) | 10 vs 1 | with 1, fewer fracture cells found: lower recall and box hit rate | Lloyd |

## 7. Interpretability plan

The full plan is in `docs/interpretability_plan.md`.

- **Expectation:** the models should rely on the fracture itself. Shortcuts would be the cast, or the usual fracture spot scored high on every image.
- **Input-level method:** Grad-CAM and occlusion on 50 val images per model.
- **Representation-level method:** a linear probe for cast vs no cast on the feature map the grid heads read.
- **Sanity checks:** weight randomization (the maps must change) and deletion (graying out the true fracture box must lower the score more than a random box).
- **Link to errors:** look at the maps on missed fractures and false alarms, and on the shift sets, and check whether they point at the cast or the usual spot.
- **Owner:** Zahra.

## 8. Responsible use

- **Distribution-shift risk:** other hospitals and X-ray machines, adults, other body parts, and children with growth plates that look like cracks. The FracAtlas and PediURF tests measure part of this.
- **Foreseeable misuse:** using the score to send a child home without a doctor's reading, or on adults and other body parts it was not trained on. A box can look convincing even when it is wrong.
- **Data terms and privacy:** all three datasets are CC BY 4.0 and de-identified. We share code, not images.

## 9. Compute, risks and fallback

- **Compute:** Fahim's laptop (RTX 4060, 8 GB). The largest model, VGG19, takes about 2-2.5 hours per run.
- **Biggest risk:** one GPU for the whole team, so runs queue up. We will know by December 8 whether all seeds are done. Fallback: fewer seeds for the transformer, and the ablation on seed 42 only.

## 10. Timeline

| Date | Milestone | Owner |
|---|---|---|
| Thu Nov 12 | Data pipeline (0.1): split by child, markers removed | Fahim |
| Tue Nov 17 | First baseline: frozen ResNet-50 features + LR / GB, fracture or not (before the switch to boxes) | Zahra, Lloyd, Fahim |
| Sat Nov 21 | Localization data (0.2): grid targets and cast crops | Fahim |
| Sun Nov 22 | Non-deep baseline: HOG + SIFT grid baseline | Zahra |
| Mon Nov 23 | First deep model: small CNN from scratch | Lloyd |
| Tue Nov 24 | Checkpoint: pipeline runs end to end; baseline numbers on validation | all |
| Sun Nov 29 | Deep model 2: VGG16, VGG19 | Fahim |
| Tue Dec 1 | First deep model trained (done); responsible-AI post | all |
| Tue Dec 8 | All models and ablations run; full draft deck for rehearsal | all |
| Tue Dec 15 | Report, repository and presentation | all |

Dates up to now (Nov 30) are the days the pull requests were merged into `main`; later dates are planned.

## 11. AI use and references

- **Planned AI use:** the team uses Claude, ChatGPT and Cursor for coding, debugging, making slides and editing text. Each use is recorded in `docs/ai-usage.md`: the tool, what it was used for and what we checked by hand.
- **References:** full citations with links are in `references/README.md`.
