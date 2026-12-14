# Shortcut Learning in Pediatric Wrist Fracture Detection

<a target="_blank" href="https://cookiecutter-data-science.drivendata.org/">
    <img src="https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter" />
</a>

Detecting fractures in pediatric wrist X-rays, and checking whether models rely on shortcuts like casts instead of the fracture.

**Research question:** How accurately can a model locate a fracture on a child’s
first wrist X-ray, and how does localization differ between images with and without casts?

## Team

**Call sign:** Snap

**Members:**

- Fahim Ahamed
- Zahra Khan
- Lloyd Empedrado

### Work streams

| Member | Work |
|---|---|
| Fahim Ahamed | Data preparation, VGG and Vision Transformer training, model comparison, external evaluation and the pipeline script |
| Zahra Khan | ResNet-50 and HOG + SIFT baselines, interpretability, error analysis and checkpoint replication |
| Lloyd Empedrado | ResNet-50 feature baseline, small CNN and repository documentation |

## Meeting notes

Weekly meeting notes live in the
[project wiki](https://github.com/csci1910-snap/wrist-fracture-detection/wiki),
one page per week.

## Setup

Run the commands in Bash or zsh. Start in a new directory for a clean replication.

```bash
git clone https://github.com/csci1910-snap/wrist-fracture-detection.git
cd wrist-fracture-detection
git rev-parse HEAD
```

With conda (installs `requirements.txt` and this package in editable mode):

```bash
conda env create -f environment.yml
conda activate wrist-fracture-detection
```

Or with pip, in any Python 3.12 environment:

```bash
pip install -r requirements.txt
pip install -e .
```

A GPU is optional. Everything runs on CPU, just slower. If you have an NVIDIA GPU
and want to use it, install `torch` and `torchvision` first with the CUDA command from
[pytorch.org](https://pytorch.org/get-started/locally/), then run the steps above.

### Check the environment

Use the activated environment for all commands below. Notebook 2.2 installs
scikit-learn 1.8.0. Use that version from the start so the baseline models
are trained and loaded with the same version.

```bash
python -m pip install "scikit-learn==1.8.0"
python -m pip check
python -c 'import snap, torch; print(torch.__version__)'
python -m jupyter nbconvert --version
```

The current [requirements](requirements.txt) specify minimum versions for most
packages. To record exact versions, run this in the environment used for training
and keep the output with the run record.

```bash
python --version
python -m pip freeze --exclude-editable
```

## Data

Download the data separately. See [data/README.md](data/README.md) for download
links, expected counts and the folder layout.

## Final results

Regularized VGG19 had the highest validation box hit rate (92.3%). On first-visit
X-rays in the GRAZ test set, its sensitivity was 0.940 ± 0.007 at a score cutoff
of 0.90. Among detected fractures, the first box hit rate was 0.967 ± 0.002.
Both test results are means ± standard deviations across the same three seeds
used for validation.

### Validation

The [model comparison](notebooks/2.1_model-comparison_fahim.ipynb) reports the
mean ± standard deviation across seeds 42, 1337 and 3407 for `all-castpairs`.
The first-visit ROC AUC measures how well the model separates fractured and
normal X-rays at the first visit. The box hit rate uses all fractured validation
X-rays and counts a hit when the first box has IoU ≥ 0.50 with an annotated fracture.

| Model | Image ROC AUC | First-visit ROC AUC | Box hit rate |
|---|---:|---:|---:|
| HOG + SIFT with gradient boosting | 0.749 ± 0.018 | 0.703 ± 0.012 | 0.529 ± 0.013 |
| Small CNN | 0.947 ± 0.005 | 0.922 ± 0.006 | 0.817 ± 0.005 |
| Frozen VGG16 | 0.649 ± 0.002 | 0.713 ± 0.003 | 0.334 ± 0.015 |
| Regularized VGG16 with dropout | 0.975 ± 0.001 | 0.964 ± 0.002 | 0.902 ± 0.008 |
| Regularized VGG19 | 0.977 ± 0.002 | 0.964 ± 0.002 | 0.923 ± 0.003 |
| Regularized ViT-S/16 | 0.972 ± 0.002 | 0.953 ± 0.004 | 0.882 ± 0.011 |
| Tuned regularized ViT-S/16 | 0.971 ± 0.002 | 0.950 ± 0.004 | 0.899 ± 0.005 |

### Test and external datasets

In the [held-out evaluation](notebooks/2.3_shift-eval_fahim.ipynb), regularized
VGG19 reached a ROC AUC of 0.981 ± 0.002 on GRAZ first visits. Across the same
three seeds, ROC AUC fell to 0.502 ± 0.015 on FracAtlas hand X-rays and
0.812 ± 0.009 on PediURF cases. The PediURF score combines two views per case.

### Casts and localization

The [error analysis](reports/error_analysis_and_responsible_use%20.md) found
that the small CNN’s test localization hit rate was 8.5–8.9 percentage points
lower on fractured X-rays with casts across the three seeds. Here, a hit
requires both a score of at least 0.90 and a first-box IoU of at least 0.50.
Missed detections count as failures. The first-visit VGG19 box rate above
only includes detected fractures. Casts are more common at follow-up visits,
so this comparison alone cannot establish that casts caused the difference.

## Reproduce the results

One command runs the pipeline from the raw data to the validation, test and
external dataset results.

1. Do the [Setup](#setup) steps and activate the environment.
2. Download `14825193.zip` into `data/external/` (step 1 in
   [data/README.md](data/README.md)). Follow steps 2 and 3 for FracAtlas and PediURF.
   Keep the GRAZ zip in place. The script checks for it on every run.
3. From the repo root, run:

   ```bash
   python src/scripts/run_pipeline.py
   ```

The script runs these notebooks in order and stops at the first one that fails:

| Step | Notebook | Writes |
|---|---|---|
| 1 | `0.1_data-pipeline_fahim` | `data/processed/graz.csv` (split 70/15/15 by `patient_id`, seed 42), cleaned 256x512 images |
| 2 | `0.2_data-pipeline-localization_fahim` | grid cell targets, cast pairs, location prior |
| 3 | `0.3_shift-set_fahim` | FracAtlas and PediURF images and labels |
| 4 | `1.4_grid-baseline_zahra` | HOG + SIFT features, LR and GB runs in `models/1.4_grid-baseline_zahra/<run>/` |
| 5 | `1.5_small-cnn-grid_lloyd` | small CNN runs in `models/1.5_small-cnn-grid_lloyd/<run>/` |
| 6 | `1.6_vgg-grid_fahim` | VGG16 and VGG19 runs |
| 7 | `1.7_vit-grid_fahim` | ViT-S/16 runs, including the tuned model |
| 8 | `2.1_model-comparison_fahim` | `models/2.1_model-comparison_fahim/val_metrics.csv`, one row per run |
| 9 | `2.2_explainability_zahra` | Cast comparisons, masking results and heatmaps |
| 10 | `2.3_shift-eval_fahim` | `models/2.3_shift-eval_fahim/metrics.csv`, one row per run and dataset |

- Executed copies of the notebooks go to `reports/pipeline_run/`, so `notebooks/` is not changed.
- `1.1_resnet50_features_baseline_zahra`, `1.2_resnet50-features_baseline_lloyd` and
  `1.3_resnet50-features-clean_fahim` are old baselines, so they are not included.
- Expected time: about 52 GPU hours across training runs in the [experiment log](experiments/README.md), plus data preparation and evaluation. If a notebook fails, fix the error and rerun the command. Training notebooks skip completed runs.
- Disk: about 41 GB for GRAZ (see [data/README.md](data/README.md)), plus space for FracAtlas, PediURF and the model outputs.
- The notebooks use the `python3` kernel, which starts the first `python` on your `PATH`.
  Run the command inside the activated environment.

### Check the outputs

The patient split uses seed 42. Check that `data/processed/graz.csv` contains
14,182 training images, 3,202 validation images and 2,943 test images.

The executed 2.1 and 2.3 notebooks show the mean and sample standard deviation
for each model. For the first-visit test results above, select `vgg19-reg` and
`test_first_visit` in 2.3 and read `sensitivity` and `first_box_hit_rate`.

The regularized VGG16 with dropout row uses `vgg16-reg-drop`. The separate
`vgg16-reg` run has only one seed. For the cast comparison, use the small CNN
results in 2.2 and subtract the cast hit rate from the no-cast hit rate for
each seed.

Run the following from the repository root after the full pipeline to print
the means and sample standard deviations from the saved metrics. The seed check excludes incomplete groups.

```bash
python - <<'PYTHON'
import pandas as pd

def summarize(path, keys, metrics):
    df = pd.read_csv(path)
    parts = df["run"].str.extract(r"([^/]+)_all-castpairs_seed([0-9]+)$")
    df["model"], df["seed"] = parts[0], parts[1]
    for name, group in df.groupby(keys):
        if sorted(group["seed"].astype(int)) == [42, 1337, 3407]:
            print(name)
            print(group[metrics].agg(["mean", "std"]).round(3).to_string())

summarize("models/2.1_model-comparison_fahim/val_metrics.csv",
          ["model"], ["image_roc_auc", "first_visit_roc_auc", "first_box_hit_rate"])
summarize("models/2.3_shift-eval_fahim/metrics.csv",
          ["model", "set"], ["roc_auc", "sensitivity", "first_box_hit_rate"])
PYTHON
```

### Shorter run for one validation row

To reproduce the gradient boosting row without training the neural networks, start with a fresh clone, complete setup and download only GRAZ as described in [step 1](data/README.md#1-grazpedwri-dx). Run the block below from the repository root. Notebook 2.1 discovers available prediction files, so this route compares the outputs from 1.4. It still trains the baseline configurations for all three seeds.

```bash
(
  set -e
  test -f data/external/14825193.zip
  mkdir -p reports/pipeline_run
  for name in 0.1_data-pipeline_fahim 0.2_data-pipeline-localization_fahim 1.4_grid-baseline_zahra 2.1_model-comparison_fahim
  do
    python -m jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=-1 --output-dir "$PWD/reports/pipeline_run" "notebooks/$name.ipynb"
  done
  python - <<'PYTHON'
import pandas as pd
df = pd.read_csv("models/2.1_model-comparison_fahim/val_metrics.csv")
gb = df[df.run.str.contains("hog-sift-gb_all-castpairs_seed", regex=False)]
assert sorted(gb.run.str.split("_seed").str[-1].astype(int)) == [42, 1337, 3407]
cols = ["image_roc_auc", "first_visit_roc_auc", "first_box_hit_rate"]
print(gb[cols].agg(["mean", "std"]).round(3).to_string())
PYTHON
)
```

Compare both lines with the HOG+SIFT GB validation row. Keep the three individual results and the environment versions with the run record.

### Reproducibility run

For the checkpoint, a teammate who did not write the script ran it from a fresh clone.

| Who | Date | Machine | Run time | Differences from the committed numbers |
|---|---|---|---|---|
| Zahra Khan |Nov 24, 2026 |Mac(macOS) (M4 chip) | 9+ hours (12 PM–9 PM+)| The dataset split counts were the same. There were small differences in 0.2, with the mean number of positive cells changing from 12.4991 to 12.5005 and the fraction of ignored cells changing from 0.0488 to 0.0487. All six baseline runs in 1.4 produced the same results to four decimal places. The 2.1 notebook worked as well. The results show a CNN validation AUC of 0.951 and a first-box hit rate of 82.2%.|

**Final reproducibility run**

The training runs alone took about 52 hours on an NVIDIA GeForce RTX 4060.
Data preparation, scoring and explainability took a few more hours, bringing
the total to roughly 55 hours. Given the computational time required, rerunning the entire pipeline was impractical.

## AI usage

We used ChatGPT and Claude to understand parts of the code and the models, draft and debug selected code, and revise our writing. For presentations, we used AI mainly to turn our notebook findings into slides and polish the wording and layout.

See [docs/ai-usage.md](docs/ai-usage.md) for the tools used, suggestions
kept and changes made for each notebook and document.

## Project Organization

We use the Cookiecutter Data Science layout with an additional `experiments/`
folder for the [run log](experiments/README.md). The pipeline saves executed
copies in `reports/pipeline_run/` so the source notebooks stay unchanged.

```
├── Makefile           <- Makefile with convenience commands like `make lint`
├── README.md          <- The top-level README for developers using this project.
├── environment.yml    <- Conda environment; installs requirements.txt and this package
├── requirements.txt   <- Python dependencies
├── data               <- Not tracked except data/README.md (how to download)
│   ├── external       <- Data from third party sources.
│   ├── interim        <- Intermediate data that has been transformed.
│   ├── processed      <- The final, canonical data sets for modeling.
│   └── raw            <- The original, immutable data dump.
│
├── docs               <- Proposal, checkpoint, interpretability plan and AI usage
├── experiments        <- Experiment log in experiments/README.md
│
├── models             <- Trained and serialized models, model predictions, or model summaries
│
├── notebooks          <- Jupyter notebooks, named `<stage>.<n>_<topic>_<author>.ipynb`
│                         (stage 0 data prep and analysis, 1 modeling, 2 evaluation),
│                         e.g. `0.1_data-pipeline_fahim.ipynb`.
│
├── pyproject.toml     <- Package metadata for snap and configuration for ruff
│
├── references         <- Project references.
│
├── reports            <- Slides and error analysis
│   ├── pipeline_run   <- Executed copies of the notebooks
│   └── figures        <- Generated graphics and figures to be used in reporting
│
└── src                <- Source code for use in this project.
    │
    ├── scripts        <- run_pipeline.py runs the notebooks in order
    │
    └── snap           <- The project's Python package (`import snap`)
        │
        ├── __init__.py             <- Makes snap a Python module
        │
        ├── config.py               <- Store useful variables and configuration
        │
        └── grid.py                 <- Grid calculations for localization
```
