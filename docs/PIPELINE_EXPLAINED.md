# Mitotic index after PDCD4-AS1 knockdown: the pipeline explained

This document explains, in plain language, every step of the image analysis in
this repository and why it was done. The code is in
`Mitotic_index_analysis.ipynb`.

## Overview

The images show every nucleus, but the cells that are dividing must be
identified and counted. In this pipeline, each nucleus is located and measured
by software, a classifier is trained on examples that were labelled by hand,
and dividing cells are then counted in every dish. The result is the
**mitotic index**, the percentage of cells in mitosis:

> mitotic index (%) = 100 × dividing cells ÷ all counted cells

**Scope.** Only the mitotic index is quantified. Spindle morphology, abnormal
mitotic figures and a marker-based mitotic index (for example phospho-histone
H3) were not assessed.

**Design.** Two cell lines (HCT116, HT29) × three conditions (EV = control,
AS2, AS3 = PDCD4-AS1 knockdown) × three dishes (A, B, C) = 18 dishes, with 12
fields per dish. HCT116 and HT29 were stained and imaged in separate
experiments and are analysed separately.

## Where to find each step

| Step | Notebook section |
|---|---|
| 0-1 Image acquisition, file organisation | 1, 2 |
| 2 Quality control | 3 |
| 3 Segmentation | 4, 7 |
| 4-5 Features, normalisation | 5 |
| 6 Removal of unusable objects | 6 |
| 7 Merging sister masses | 8 |
| 8 Hand labelling | 9 |
| 9 Classification | 10 |
| 10 Counting, mitotic index | 11 |
| 11 Checks and statistics | 12, 13 |
| Figures and exports | 14, 15 |

---

## Step 0. Image acquisition

- Each field was imaged in two channels: **brightfield** (cell outlines) and
  **Hoechst** (a blue DNA dye that makes nuclei glow).
- At each position, a stack of images at different focal depths was recorded.
  The stack was fused into one sharp 2D image (**extended depth of field,
  EDF**).
- In total, 12 fields per dish and 18 dishes were imaged, giving 216 field
  pairs and 432 image files.

**Why two channels?** Dividing cells show two features at once: condensed,
bright DNA (Hoechst) and a rounded cell with a dark rim (brightfield). Using
both makes the classification more reliable.

## Step 1. File organisation

File names were inconsistent (different spellings, prefixes and
capitalisation). For this reason, cell line, condition and replicate are read
from the **folder name** only. Afterwards, it is verified that no file was
lost, for example that every dish contains exactly 12 fields.

**Why:** a mislabelled or silently dropped file would corrupt the results
without any visible error. These checks make such errors visible.

## Step 2. Quality control

Three checks are performed on 54 fields (3 per dish):

1. **Channel identity.** A fluorescence image is mostly dark with a few bright
   spots, whereas a brightfield image is uniformly grey. A simple intensity
   ratio distinguishes the two. All dishes passed.
2. **Saturation.** If the brightest pixels are clipped, condensed mitotic
   chromatin cannot be distinguished from other bright nuclei. At most
   0.0014 % of Hoechst pixels were clipped in any dish, which is negligible.
3. **Background.** Brightfield levels differed between the two imaging
   sessions. Brightfield intensity is therefore never compared in absolute
   terms, only within each image.

**Why:** these checks rule out technical differences between dishes being
mistaken for biology.

## Step 3. Nuclear segmentation

A pretrained model (**Cellpose-SAM**, Cellpose 4.2.1.1) outlines every nucleus
in the Hoechst image. Default parameters are used. In preliminary tests, small
changes to these parameters altered object counts by less than 3 %.

**Limitation:** the model outlines DNA masses, not cells. A cell in anaphase or
telophase contains two DNA masses and would be counted twice if no correction
were applied (see Step 7).

## Step 4. Feature extraction

For every outlined nucleus, a set of numbers is calculated:

- **Shape:** size, roundness and smoothness of the outline. Dividing cells are
  small and compact, whereas resting nuclei are larger and flatter.
- **DNA brightness:** condensed chromosomes are brighter.
- **Brightfield:** a dividing cell is round and refractile, so it contrasts
  more strongly with its surroundings.

## Step 5. Normalisation

Size and brightness are divided by the values of the **typical nucleus in the
same field**. A value of "twice as bright" therefore means twice as bright as
the neighbouring nuclei.

**Why:** scaling each image to its own brightness range depends on how crowded
the field is (r = −0.74 with cell density in a preliminary analysis) and
creates an apparent difference between conditions that is not biological. The
field-relative version removes this artefact.

A combined **mitotic score** (bright, small and round give a high score) is
also calculated. It serves only as a ranking tool: it is used to select cells
for labelling, to pre-filter sister-mass pairing, and as one of 12 classifier
inputs.

## Step 6. Removal of unusable objects

The following objects are excluded:

- nuclei touching the image border, because they are cut off;
- very small fragments, which are debris;
- very large objects, which are clumps of merged nuclei.

Small objects are removed only if they are also irregular or dim. A simple
size cut-off was found to remove genuine metaphase plates, which are small but
compact and bright.

After filtering, 38,724 HCT116 objects and 27,142 of 27,807 segmented HT29
objects remained.

## Step 7. Merging the two halves of late-dividing cells

Where two small, bright and similar masses lie close together, they may be the
two halves of one dividing cell. All such **candidate pairs** (74 in HCT116,
24 in HT29) were reviewed visually on brightfield overlays, blinded to dish
and condition and in shuffled order.

- Confirmed pairs are counted as **one** cell: 56 of 74 (75.7 %) in HCT116 and
  8 of 24 (33.3 %) in HT29.
- Rejected pairs are counted as separate objects.
- This gives 38,668 (HCT116) and 27,134 (HT29) counting units.

**Why:** without merging, late-dividing cells would be counted twice, and this
over-count could differ between conditions.

## Step 8. Hand labelling

Candidate cells were selected from the highest-scoring objects (top 3 % in
HCT116, top 2 % in HT29) plus random lower-scoring objects. In total, 1,310
HCT116 and 643 HT29 objects were labelled as interphase, prophase, metaphase,
anaphase, telophase, debris or unscorable.

- Every object was scored **twice** by the same observer: first unblinded,
  then blinded to cell line, dish, condition and pre-score, in random order.
  Only the blinded round is used for training and analysis. The unblinded
  round is used only in a sensitivity analysis.
- Agreement between the rounds was very high for the main question, dividing
  versus not dividing (Cohen's κ = 0.98, among cells scorable in both rounds).
  Agreement was lower for three groups (κ = 0.65) and for seven classes
  (κ = 0.59), because the unscorable and prophase classes were less
  reproducible. Phase-level results are therefore exploratory.
- Unscorable objects (39 % in HCT116, 58 % in HT29) are not used for training
  but remain in the denominator of the mitotic index.

**Why blinding:** it prevents expectations about the knockdown from
influencing the labels.

## Step 9. Classification

A **random forest** (800 decision trees that vote) learns from the labelled
cells which combination of measurements indicates a dividing cell. The
training sets contained 765 cells (346 mitotic) for HCT116 and 221 cells
(103 mitotic) for HT29.

- Performance is tested by **cross-validation grouped by dish**, so that the
  model is always tested on dishes it has not seen.
- The HCT116 model reached an average precision of 0.968. For HT29, a model
  trained on pooled HCT116 and HT29 labels was specified as the primary model
  before any HT29 mitotic index was computed (average precision 0.966).
  Alternative HT29 models were run as sensitivity analyses.
- A probability cut-off decides whether a cell is counted as dividing. It acts
  as a ranking threshold and not as a calibrated probability, because about
  half of the labelled sample is dividing cells, whereas the true mitotic
  index is only a few percent.

## Step 10. Counting every cell

The trained model is applied to **every** counting unit in every dish. The
mitotic index is calculated per field and then per **dish**. The dish is the
unit of analysis (n = 3 per condition), because cells within one dish are not
independent replicates. Each cell line is analysed separately, and absolute
values are not compared between cell lines.

## Step 11. Checks of the result

- **Density:** it is tested whether cell crowding explains the difference. In
  HCT116, the density ranges of control and knockdown dishes overlap and no
  meaningful relationship was found (field-level r = 0.01). In HT29, control
  dishes were denser than knockdown dishes and the ranges did not overlap, so
  density cannot formally be excluded as a contributing factor.
- **Threshold:** the classifier cut-off is varied between 0.25 and 0.75.
- **Leave-one-out:** every single field and every single dish is removed in
  turn.
- **Labelling round:** the analysis is repeated with the unblinded labels.
- **Statistics:** with 3 versus 3 dishes, the smallest attainable exact
  two-sided p-value is 0.10.

---

## Summary of results

| Cell line | EV (%) | AS2 (%) | AS3 (%) |
|---|---|---|---|
| HCT116 | 2.67 ± 0.12 | 3.20 ± 0.23 | 3.60 ± 0.78 |
| HT29 | 0.95 ± 0.50 | 2.97 ± 1.58 | 1.26 ± 0.31 |

(mean ± SD of n = 3 dishes)

All four knockdown-minus-control differences are positive. In both cell lines,
all AS2 dishes lie above all EV dishes, whereas AS3 overlaps EV. The effect
sizes are small to moderate, and the exact two-sided permutation p-values are
0.10 (AS2) and 0.20 or 0.40 (AS3).

These results are **consistent with** a G2/M arrest. A higher mitotic index
cannot distinguish cells that stall in mitosis from cells that enter mitosis
more frequently. Spindle morphology and abnormal mitoses were not assessed.