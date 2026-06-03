from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline_common import (
    available_pumapy_functions,
    compute_transport,
    current_memory_mb,
    load_config,
    read_volume_as_zyx,
    sample_results_dir,
    save_flux_slice_png,
    save_npz,
    save_scalar_slice_png,
    write_rows_csv,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run PuMA transport calculation for all regular sub-volumes.")
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--sample", choices=["WM", "PFDT"], help="Run only one sample.")
    parser.add_argument("--continue-on-error", action="store_true", default=True)
    return parser.parse_args()


def crop_from_row(label: np.ndarray, row: pd.Series) -> np.ndarray:
    return label[int(row.z0): int(row.z1), int(row.y0): int(row.y1), int(row.x0): int(row.x1)]


def cast_field(field, dtype: str):
    if field is None:
        return None
    if isinstance(field, (list, tuple)):
        return np.asarray(field, dtype=dtype)
    return np.asarray(field, dtype=dtype)


def save_subvolume_fields(cfg: dict, sample_key: str, subvolume_id: str, result: dict) -> None:
    mode = str(cfg.get("field_output", "representative")).lower()
    if mode != "all":
        return
    dtype = str(cfg.get("field_dtype", "float32"))
    direction = cfg["through_plane_axis"]
    out_dir = sample_results_dir(cfg, sample_key) / "fields" / subvolume_id
    potential = cast_field(result.get("potential"), dtype)
    flux = cast_field(result.get("flux"), dtype)
    flux_mag = cast_field(result.get("flux_magnitude"), dtype)
    save_npz(
        out_dir / "transport_fields.npz",
        concentration=potential,
        potential=potential,
        flux=flux,
        flux_magnitude=flux_mag,
    )
    save_scalar_slice_png(potential, out_dir / "concentration_center_slice.png", f"{subvolume_id} concentration", direction)
    save_flux_slice_png(flux_mag, out_dir / "flux_magnitude_center_slice.png", f"{subvolume_id} flux magnitude", direction)


def run_one_sample(cfg: dict, sample_key: str) -> None:
    out_dir = sample_results_dir(cfg, sample_key)
    label_path = out_dir / "label_zyx.tif"
    subvol_path = out_dir / "subvolumes.csv"
    if not label_path.exists():
        raise FileNotFoundError(f"Missing {label_path}; run 01_validate_and_merge_masks.py first.")
    if not subvol_path.exists():
        raise FileNotFoundError(f"Missing {subvol_path}; run 03_generate_subvolumes.py first.")

    label = read_volume_as_zyx(label_path, "z_y_x")
    subvolumes = pd.read_csv(subvol_path)
    rows = []
    print(f"\n[{sample_key}] running {len(subvolumes)} sub-volumes with direction={cfg['through_plane_axis']}")

    for i, row in subvolumes.iterrows():
        block = crop_from_row(label, row)
        start = time.perf_counter()
        mem_before = current_memory_mb()
        result_row = row.to_dict()
        try:
            result = compute_transport(block, cfg, prefer_electrical=True)
            save_subvolume_fields(cfg, sample_key, str(row.subvolume_id), result)
            result_row.update(
                {
                    "keff_norm": result["keff_norm"],
                    "solver_type": result["solver_name"],
                    "direction": cfg["through_plane_axis"],
                    "side_bc": cfg.get("side_bc", "symmetric"),
                    "runtime_s": result.get("runtime_s", time.perf_counter() - start),
                    "memory_mb": current_memory_mb(),
                    "status": "ok",
                    "error": "",
                }
            )
            print(f"  {i + 1:4d}/{len(subvolumes)} {row.subvolume_id}: keff_norm={result['keff_norm']:.8g}")
        except Exception as exc:
            result_row.update(
                {
                    "keff_norm": math.nan,
                    "solver_type": "",
                    "direction": cfg["through_plane_axis"],
                    "side_bc": cfg.get("side_bc", "symmetric"),
                    "runtime_s": time.perf_counter() - start,
                    "memory_mb": mem_before,
                    "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
            print(f"  {i + 1:4d}/{len(subvolumes)} {row.subvolume_id}: ERROR {result_row['error']}")
            print("  PuMA conductivity/workspace functions:", ", ".join(available_pumapy_functions()))
            if not cfg.get("continue_on_error", True):
                raise
        rows.append(result_row)

    results_path = out_dir / "transport_results.csv"
    fieldnames = list(rows[0].keys()) if rows else []
    write_rows_csv(results_path, rows, fieldnames)
    print(f"[{sample_key}] saved {results_path}")

    results_df = pd.DataFrame(rows)
    ok = results_df[np.isfinite(results_df["keff_norm"].astype(float))]
    if ok.empty:
        print(f"[{sample_key}] no successful PuMA results; skipping representative flux map.")
        return

    median = float(ok["keff_norm"].median())
    representative_pos = int(np.argmin(np.abs(ok["keff_norm"].to_numpy(float) - median)))
    representative = ok.iloc[representative_pos]
    block = crop_from_row(label, representative)
    result = compute_transport(block, cfg, prefer_electrical=True)

    rep_dir = out_dir / "representative_flux"
    metadata = {
        "sample": sample_key,
        "subvolume_id": representative["subvolume_id"],
        "keff_norm": float(representative["keff_norm"]),
        "group_median_keff_norm": median,
        "coordinates": {
            "x0": int(representative["x0"]),
            "x1": int(representative["x1"]),
            "y0": int(representative["y0"]),
            "y1": int(representative["y1"]),
            "z0": int(representative["z0"]),
            "z1": int(representative["z1"]),
        },
        "direction": cfg["through_plane_axis"],
        "solver_type": result["solver_name"],
    }
    rep_dir.mkdir(parents=True, exist_ok=True)
    (rep_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    save_npz(
        rep_dir / "median_representative_fields.npz",
        potential=result.get("potential"),
        flux=result.get("flux"),
        flux_magnitude=result.get("flux_magnitude"),
    )
    save_flux_slice_png(
        result.get("flux_magnitude"),
        rep_dir / "flux_magnitude_center_slice.png",
        f"{sample_key} median representative flux magnitude",
        cfg["through_plane_axis"],
    )
    print(f"[{sample_key}] representative sub-volume: {representative['subvolume_id']} (median={median:.8g})")
    print(f"[{sample_key}] saved representative fields in {rep_dir}")


def main() -> int:
    args = parse_args()
    cfg = load_config(args.config)
    cfg["continue_on_error"] = args.continue_on_error
    try:
        import pumapy  # noqa: F401
    except Exception as exc:
        print(f"Could not import pumapy: {exc}")
        return 2

    sample_keys = [args.sample] if args.sample else list(cfg["samples"].keys())
    for sample_key in sample_keys:
        run_one_sample(cfg, sample_key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
