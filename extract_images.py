import json, base64, os
from pathlib import Path

OUT = Path(r"E:\26Summer\4080_SHEN\report\figures")
OUT.mkdir(parents=True, exist_ok=True)

def find_cell(nb, cell_id):
    """Find a cell by its 'id' field in the notebook JSON."""
    for cell in nb["cells"]:
        if cell.get("id") == cell_id:
            return cell
    return None

def find_cell_by_index(nb, idx):
    """Find a cell by its position (0-based) in the cell list."""
    if 0 <= idx < len(nb["cells"]):
        return nb["cells"][idx]
    return None

def extract_images_from_cell(cell, name):
    """Extract image/png data from a cell's outputs and save to name.png."""
    saved = []
    outputs = cell.get("outputs", [])
    for oi, out in enumerate(outputs):
        for mime in ["image/png"]:
            data_b64 = out.get("data", {}).get(mime)
            if data_b64 is None:
                continue
            # data_b64 could be a list (joined string) or a single string
            if isinstance(data_b64, list):
                data_b64 = "".join(data_b64)
            try:
                img_bytes = base64.b64decode(data_b64)
            except Exception:
                continue
            fname = name if len(saved) == 0 else f"{name}_{oi}"
            fpath = OUT / f"{fname}.png"
            fpath.write_bytes(img_bytes)
            saved.append(str(fpath.name))
    return saved

def extract_attachments_from_cell(cell, name):
    """Extract image/png attachments from markdown cells."""
    saved = []
    attachments = cell.get("attachments", {})
    for att_name, att_data in attachments.items():
        data_b64 = att_data.get("image/png")
        if data_b64 is None:
            continue
        if isinstance(data_b64, list):
            data_b64 = "".join(data_b64)
        try:
            img_bytes = base64.b64decode(data_b64)
        except Exception:
            continue
        fname = f"{name}.png"
        fpath = OUT / fname
        fpath.write_bytes(img_bytes)
        saved.append(str(fpath.name))
    return saved

report = []

# ──────────────────────────────────────────────
# 1. factor_2.ipynb
# ──────────────────────────────────────────────
with open(r"E:\26Summer\4080_SHEN\code\factor_2.ipynb", encoding="utf-8") as f:
    nb = json.load(f)

# Cell 693e6e3a: Event Dummy IC across horizons
cell = find_cell(nb, "693e6e3a")
if cell:
    saved = extract_images_from_cell(cell, "event_dummy_ic_horizons")
    for s in saved:
        report.append(f"factor_2.ipynb / 693e6e3a -> {s} ({os.path.getsize(OUT/s)} bytes)")

# Cells 9d770e8f, 8a1e8546, f68d3a11: markdown cells with attachment images
for cid, cname in [("9d770e8f", "factor2_img1"), ("8a1e8546", "factor2_img2"), ("f68d3a11", "factor2_img3")]:
    cell = find_cell(nb, cid)
    if cell:
        saved = extract_attachments_from_cell(cell, cname)
        for s in saved:
            report.append(f"factor_2.ipynb / {cid} -> {s} ({os.path.getsize(OUT/s)} bytes)")
        if not saved:
            report.append(f"factor_2.ipynb / {cid} -> no attachments found")

# ──────────────────────────────────────────────
# 2. S1_strategy_backtest.ipynb
# ──────────────────────────────────────────────
with open(r"E:\26Summer\4080_SHEN\event_strategy\S1_strategy_backtest.ipynb", encoding="utf-8") as f:
    nb_s1 = json.load(f)

# S1 cells have no 'id' field, so use index-based lookup.
# Cell idx 32 = hit_nextday equity curves, idx 33 = hit_execution equity curves.
for idx, cname in [(32, "s1_equity_nextday"), (33, "s1_equity_execution")]:
    cell = find_cell_by_index(nb_s1, idx)
    if cell:
        saved = extract_images_from_cell(cell, cname)
        for s in saved:
            report.append(f"S1_backtest.ipynb / idx={idx} -> {s} ({os.path.getsize(OUT/s)} bytes)")
    else:
        report.append(f"S1_backtest.ipynb / idx={idx} -> cell not found")

# ──────────────────────────────────────────────
# 3. S2_factor_analysis.ipynb
# ──────────────────────────────────────────────
with open(r"E:\26Summer\4080_SHEN\event_strategy\S2_factor_analysis.ipynb", encoding="utf-8") as f:
    nb_s2 = json.load(f)

s2_cells = {
    "cell-16": "s2_annual_alpha",
    "cell-19": "s2_gap_analysis",
    "cell-21": "s2_equity_curves",
    "cell-22": "s2_horizon_decay",
    "cell-23": "s2_alpha_stability",
    "cell-24": "s2_corr_heatmap",
}

for cid, cname in s2_cells.items():
    cell = find_cell(nb_s2, cid)
    if cell:
        saved = extract_images_from_cell(cell, cname)
        for s in saved:
            report.append(f"S2_analysis.ipynb / {cid} -> {s} ({os.path.getsize(OUT/s)} bytes)")
    else:
        report.append(f"S2_analysis.ipynb / {cid} -> cell not found")

# ──────────────────────────────────────────────
print("=" * 70)
print("EXTRACTION REPORT")
print("=" * 70)
for r in report:
    print(r)
print("=" * 70)
print(f"\nFiles in {OUT}:")
for f in sorted(OUT.iterdir()):
    if f.is_file():
        print(f"  {f.name:45s} {f.stat().st_size:>8,} bytes")
