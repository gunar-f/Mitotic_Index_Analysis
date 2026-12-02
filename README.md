# Mitotic index after PDCD4-AS1 knockdown (HCT116, HT29)

Analysis code, hand labels and result tables for the mitotic-index
quantification in Kufrin et al., "CRISPRi screening reveals PDCD4-AS1 as a
trans-acting mitotic regulator essential for colorectal cancer growth".

**Scope.** Only the mitotic index is quantified. Spindle morphology, abnormal
mitotic figures and a marker-based mitotic index (e.g. phospho-histone H3) were
not assessed. The results are consistent with a G2/M arrest but do not by
themselves show its mechanism.

## Method in brief
1. Nuclei are segmented in Hoechst images with Cellpose-SAM.
2. Shape, intensity and brightfield features are computed per object and
   normalised to the median nucleus of the same field.
3. Sister chromatin masses of anaphase/telophase cells are merged after
   blinded visual review.
4. Random forests trained on blinded hand labels classify mitotic vs
   interphase cells.
5. The mitotic index is computed per dish (n = 3 per condition) and compared
   with the control within each cell line (exact permutation test, density
   control, robustness analyses).

A plain-language walkthrough of every step is in
[`docs/PIPELINE_EXPLAINED.md`](docs/PIPELINE_EXPLAINED.md).

## Quick start
```bash
conda env create -f environment.yml
conda activate mitotic-index
jupyter lab Mitotic_index_analysis.ipynb    # Kernel > Restart & Run All
```
- **Without raw images (default):** everything from the object tables onward
  runs from the files in `data/`. Steps that need pixels are skipped.
- **With raw images:** download the image record (see Data), unpack it, and set
  the environment variable `MI_DATA_ROOT` to the folder that contains the two
  experiment folders (`*_MitoticIndex_BF_Hoechst`, `*_MitoticIndex_BF_Hoechst_Redo`).

## Repository layout
| Path | Content |
|---|---|
| `Mitotic_index_analysis.ipynb` | full analysis |
| `labelling_tools.py` | interactive labelling tool (documents the protocol) |
| `scripts/filter_nuclei_paired.py` | one-off filter that produced the deposited HCT116 table (documentation only) |
| `data/` | inputs and result tables, described in `data/README.md` |
| `data/plot_data/` | tidy tables behind every figure panel |
| `figures/` | final figures |
| `docs/PIPELINE_EXPLAINED.md` | non-technical explanation of the pipeline |

## Labels and provenance
All candidate objects were scored twice by one observer: round 1 unblinded,
round 2 blinded and in random order. Round 2 is used for all results; round 1
is used only in a sensitivity analysis. The label files are the authoritative
record. `data/nuclei_paired.parquet` is a frozen table: the HCT116 labels refer
to its object IDs, so HCT116 must not be re-segmented.

## Data
- Raw images: Zenodo, DOI `10.5281/zenodo.XXXXXXX` (to be added)
- This repository, archived version: Zenodo, DOI `10.5281/zenodo.YYYYYYY` (to be added)

## License
Code: MIT (see `LICENSE`). Data, labels and figures: CC BY 4.0.

## Citation
See `CITATION.cff`.
