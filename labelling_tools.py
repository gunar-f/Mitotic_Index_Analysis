"""Interactive tools used to create the hand labels.

Not needed to reproduce the results: the notebook reads the finished label
files and verdict JSONs. Provided so the labelling protocol can be inspected.
The label files in data/ are the authoritative record.

Protocol
  Round 1: run_labeller(..., blind=False) on a label table with the dish name
           and rule-based pre-score visible. The result is archived in
           data/labels_round1/ (sensitivity analysis only).
  Round 2: build_blind_set(...) then run_labeller(..., blind=True)
           (only images and a counter visible, random order). The result is
           data/labels_<line>.csv and is used for all reported results.

Status: reconstructed from the interactive cells of the original analysis
notebook; it is not executed by the analysis notebook.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PHASE_NAME = {0: "interphase", 1: "prophase", 2: "metaphase", 3: "anaphase",
              4: "telophase", 8: "debris", 9: "unscorable"}


def build_blind_set(label_files, out_csv, seed=0):
    """Combine round-1 label files of all lines into one shuffled table.
    label_files: {line: path}. Writes out_csv with empty phase_round2."""
    keep_cols = ["cell_line", "condition", "replicate", "dish", "field_id",
                 "obj_uid", "centroid-0", "centroid-1", "pair_id", "pair_role",
                 "phase"]
    parts = []
    for path in label_files.values():
        lab = pd.read_csv(path, keep_default_na=False, na_values=[""])
        parts.append(lab[keep_cols].rename(columns={"phase": "phase_round1"}))
    blind = (pd.concat(parts, ignore_index=True)
               .sample(frac=1, random_state=seed).reset_index(drop=True))
    blind["blind_id"] = range(len(blind))
    blind["phase_round2"], blind["reviewed"] = np.nan, False
    blind.to_csv(out_csv, index=False)
    return blind


def run_labeller(csv_path, phase_col, get_field_images, rgb_overlay, keep,
                 crop_hw=45, blind=True, max_cache=12, image_cache=None):
    """Widget: one object per screen, buttons 0-4, 8 debris, 9 unscorable.

    csv_path   label table (resumes at the first unreviewed row)
    phase_col  column that receives the call ('phase' or 'phase_round2')
    blind      True: show only images and a counter (round 2)
               False: also show dish and the rule-based pre-score (round 1)
    keep       object table, used to centre crops on both masses of a pair
    """
    import ipywidgets as W
    from IPython.display import display, clear_output

    lab = pd.read_csv(csv_path, keep_default_na=False, na_values=[""])
    lab["reviewed"] = lab["reviewed"].astype(str).str.lower().eq("true")
    n = len(lab)
    todo = lab.index[~lab.reviewed]
    state = {"i": int(todo[0]) if len(todo) else 0}
    out_img, out_info = W.Output(), W.HTML()
    bar = W.IntProgress(min=0, max=n, layout=W.Layout(width="320px"))

    def save():
        lab.to_csv(csv_path, index=False)

    def render():
        if image_cache is not None and len(image_cache) > max_cache:
            image_cache.clear()                      # random access: cap memory
        r = lab.iloc[state["i"]]
        dna, bf = get_field_images(r.cell_line, r.condition, r.replicate, r.field_id)
        cy, cx, hw = int(r["centroid-0"]), int(r["centroid-1"]), crop_hw
        if r.pair_id >= 0:
            sis = keep[keep.pair_id == r.pair_id]
            cy, cx = int(sis["centroid-0"].mean()), int(sis["centroid-1"].mean())
            sep = np.hypot(np.ptp(sis["centroid-0"]), np.ptp(sis["centroid-1"]))
            hw = max(crop_hw, int(0.8 * sep) + 25)
        y0, y1 = max(0, cy - hw), min(dna.shape[0], cy + hw)
        x0, x1 = max(0, cx - hw), min(dna.shape[1], cx + hw)
        dc, bc = dna[y0:y1, x0:x1], bf[y0:y1, x0:x1]
        with out_img:
            clear_output(wait=True)
            fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.1))
            ax[0].imshow(dc, cmap="gray", vmin=np.percentile(dc, 2),
                         vmax=np.percentile(dc, 99.5)); ax[0].set_title("Hoechst")
            ax[1].imshow(rgb_overlay(bc, dc)); ax[1].set_title("BF + DNA (magenta)")
            ax[2].imshow(bc, cmap="gray", vmin=np.percentile(bc, 2),
                         vmax=np.percentile(bc, 98)); ax[2].set_title("brightfield")
            for a in ax:
                a.axis("off")
            plt.tight_layout(); plt.show()
        done = int(lab.reviewed.sum())
        txt = f"<b>{state['i'] + 1} / {n}</b> | done {done}"
        if not blind:
            txt += (f"<br>{r.dish} {r.field_id} | pre-scored "
                    f"{PHASE_NAME.get(int(r.get('pred', 0)), '?')}")
        out_info.value = txt
        bar.value = done

    def set_phase(p):
        def h(_):
            lab.at[state["i"], phase_col] = p
            lab.at[state["i"], "reviewed"] = True
            if int(lab.reviewed.sum()) % 10 == 0:
                save()
            state["i"] = min(state["i"] + 1, n - 1)
            render()
        return h

    btns = []
    for p, nm in PHASE_NAME.items():
        b = W.Button(description=f"{p} {nm}", layout=W.Layout(width="118px"))
        b.on_click(set_phase(p)); btns.append(b)
    b_prev = W.Button(description="back", layout=W.Layout(width="85px"))
    b_save = W.Button(description="save", button_style="success",
                      layout=W.Layout(width="85px"))
    b_prev.on_click(lambda _: (state.update(i=max(0, state["i"] - 1)), render()))
    b_save.on_click(lambda _: (save(), print("saved")))
    display(W.VBox([out_info, out_img, W.HBox(btns[:5]),
                    W.HBox(btns[5:] + [b_prev, b_save]), bar]))
    render()
