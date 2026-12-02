# data/

## Inputs (required to rerun without processed images (EDF projections))
| File | Content |
|---|---|
| `labels_HCT116.csv`, `labels_HT29.csv` | blinded (round-2) hand labels, one row per candidate object |
| `labels_round1/` | unblinded round-1 labels (sensitivity analysis only) |
| `relabel_blind.csv` | both rounds per object, in blinded scoring order |
| `nuclei_paired.parquet` | frozen HCT116 object table (features, mscore, pair assignments) |
| `nuclei_redo.parquet` | HT29 object table (separate experiment) |
| `mscore_reference.json` | median/SD constants of the mitotic score |
| `hct116_verified_pairs.json`, `ht29_verified_pairs.json` | blinded sister-pair verdicts |
| `fig1_picks.json` | example cells for Fig 1: {line: {phase: [[source_line, obj_uid], ...]}} |
| `fields_index.csv` | field list; paths relative to each experiment folder (no local paths) |
| `qc_image_stats.csv` | image QC statistics (used when processed images (EDF projections) are absent) |

Label codes: 0 interphase, 1 prophase, 2 metaphase, 3 anaphase, 4 telophase,
8 debris, 9 unscorable. `obj_uid` is unique only within one cell line.

**Provenance.** `nuclei_paired.parquet` is the HCT116 subset of the original
object table. Rows were filtered, not re-segmented, because the hand labels
refer to its object IDs and `mscore` values. For the same reason
`mscore_reference.json` must be kept: the HCT116 constants cannot be rebuilt
from the filtered table.

## Results (written by the notebook)
`summary_mitotic_index.csv`, `manuscript_numbers.csv`, `dish_level_statistics.csv`,
`mi_dish_<line>.csv`, `mi_field_<line>.csv`, `robustness_*.csv`,
`sensitivity_label_rounds.csv`, `ht29_sensitivity_models.csv`,
`classifier_performance.csv`, `label_summary.csv`, `relabel_agreement.csv`,
`relabel_shift_by_condition.csv`, `pair_review_summary.csv`, `phase_*.csv`,
`density_correlations.csv`.

## plot_data/
Tidy tables behind every figure panel, for redrawing in other tools.
See `plot_data/README.txt` for column descriptions and colours.

## Run information
`run_info.json` records software versions, pixel size (0.32 µm), thresholds and
label provenance. `file_manifest.csv` lists size, SHA-256 and deposit category
of every output file.
