"""
Full Reproducible Runner for Temporal Accessibility Analysis
============================================================

This script executes the complete pipeline:
1) Load data (stations, schedules) and distances
2) Build time-expanded temporal graph
3) Compute A(i, j, t) accessibility matrix
4) Aggregate with temporal weighting schemes (uniform, stylized, business)
5) Compute indices, inequality, spatial metrics, and latency effects
6) Save metrics, tables, and figures under Output/

Usage (activated environment):
    python run_full_analysis.py --mode full
"""

import argparse
import os
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.data_loader import RailwayDataLoader
from src.utils.geospatial import haversine_matrix
from src.analysis.temporal_graph import TemporalGraph, TemporalGraphConfig
from src.metrics.temporal_accessibility import (
    TemporalAccessibilityCalculator,
)
from src.metrics.accessibility_index import AccessibilityIndexCalculator
from src.utils.statistics import gini_coefficient, coefficient_of_variation
from src.analysis.latency_analyzer import LatencyAnalyzer
from src.validation.claims_verification import PaperClaimsVerifier


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["test", "full"], default="full")
    args = parser.parse_args()

    # Config
    if args.mode == "test":
        slot_minutes = 60  # coarse for speed
    else:
        slot_minutes = 5

    slots_per_day = (24 * 60) // slot_minutes

    class AnalysisConfig:
        def __init__(self):
            self.data_dir = Path("Data")
            self.year_baseline = 1990
            self.year_comparison = 2017
            self.slots_per_day = slots_per_day
            self.slot_duration_minutes = slot_minutes
            self.road_threshold_km = 50.0
            self.road_speed_kmh = 40.0
            self.enable_road_edges = False

    CONFIG = AnalysisConfig()

    # 1) Load data
    loader = RailwayDataLoader(CONFIG)
    ok = loader.load_all_data()
    if not ok:
        raise SystemExit(1)

    stations = loader.stations
    schedule_1990 = loader.schedules[CONFIG.year_baseline]
    schedule_2017 = loader.schedules[CONFIG.year_comparison]

    # Ensure distances
    if loader.distance_matrix is None:
        coords = np.column_stack([stations["Longitude"].values, stations["Latitude"].values])
        distances_km = haversine_matrix(coords)
    else:
        distances_km = loader.distance_matrix

    # 2) Build graphs
    tg_conf = TemporalGraphConfig(
        slot_duration_minutes=slot_minutes,
        slots_per_day=slots_per_day,
        enable_road_edges=CONFIG.enable_road_edges,
        road_threshold_km=CONFIG.road_threshold_km,
        road_speed_kmh=CONFIG.road_speed_kmh,
    )

    tg_1990 = TemporalGraph(stations, schedule_1990, config=tg_conf, distances_km=distances_km).build()
    tg_2017 = TemporalGraph(stations, schedule_2017, config=tg_conf, distances_km=distances_km).build()

    # 3) Compute A(i, j, t)
    print("Computing temporal accessibility matrices (this can take time)...")
    A_1990 = tg_1990.compute_accessibility_matrix()
    A_2017 = tg_2017.compute_accessibility_matrix()

    # 4) Temporal aggregation
    calc = TemporalAccessibilityCalculator(n_slots=slots_per_day, slot_duration_min=slot_minutes)
    A1990_by_scheme = calc.calculate_all_schemes(A_1990)
    A2017_by_scheme = calc.calculate_all_schemes(A_2017)

    # 5) Accessibility indices (inverse_time baseline 1990)
    idx_calc = AccessibilityIndexCalculator(stations, normalization_method="inverse_time")
    idx_calc.establish_baseline(A1990_by_scheme["uniform"])  # baseline = 1990 uniform
    idx_1990 = idx_calc.calculate_index(A1990_by_scheme["uniform"], year=1990)
    idx_2017 = idx_calc.calculate_index(A2017_by_scheme["uniform"], year=2017)

    # 6) Summary metrics
    metrics = {}

    # Mean accessibility (minutes) by scheme
    metrics["mean_minutes_1990"] = {k: float(np.nanmean(v)) for k, v in A1990_by_scheme.items()}
    metrics["mean_minutes_2017"] = {k: float(np.nanmean(v)) for k, v in A2017_by_scheme.items()}

    # Percentage change for uniform
    m1990 = metrics["mean_minutes_1990"]["uniform"]
    m2017 = metrics["mean_minutes_2017"]["uniform"]
    metrics["pct_change_uniform"] = float((m1990 - m2017) / m1990 * 100.0)

    # Inequality (example: use row sums as station-level service proxy)
    # Here we approximate using count of finite connections per station in 2017
    finite_counts = np.isfinite(A_2017).sum(axis=(1, 2))
    metrics["gini_service_2017"] = float(gini_coefficient(finite_counts))

    # Temporal variability (CV) of daily mean accessibility (uniform weights)
    # Compute mean over OD for each t
    daily_1990 = np.nanmean(A_1990, axis=(0, 1))
    daily_2017 = np.nanmean(A_2017, axis=(0, 1))
    metrics["cv_1990"] = float(coefficient_of_variation(daily_1990[np.isfinite(daily_1990)]))
    metrics["cv_2017"] = float(coefficient_of_variation(daily_2017[np.isfinite(daily_2017)]))

    # 6b) Latency analysis (normalized latency, without placeholders)
    class _LatConfig:
        def __init__(self):
            self.slots_per_day = slots_per_day
            self.latency_weight_alpha = 0.4

    lat_an = LatencyAnalyzer(tg_1990, tg_2017, stations, _LatConfig())
    lat_results = lat_an.calculate_comprehensive_latency_effects(n_time_samples=24)
    metrics["avg_latency_1990"] = float(lat_results.mean_latency_1990)
    metrics["avg_latency_2017"] = float(lat_results.mean_latency_2017)

    # 6c) Moran's I of station-level change (uniform weighting)
    def station_mean_minutes(A2d: np.ndarray) -> np.ndarray:
        n = A2d.shape[0]
        means = np.zeros(n, dtype=float)
        for i in range(n):
            row = A2d[i, :].copy()
            row[i] = np.nan
            finite = row[np.isfinite(row)]
            means[i] = float(np.nanmean(finite)) if finite.size > 0 else np.nan
        return means

    A1990_uniform = A1990_by_scheme["uniform"]
    A2017_uniform = A2017_by_scheme["uniform"]
    m1990_i = station_mean_minutes(A1990_uniform)
    m2017_i = station_mean_minutes(A2017_uniform)
    # Percent change (positive = improvement because time reduces)
    with np.errstate(divide='ignore', invalid='ignore'):
        y = (m1990_i - m2017_i) / m1990_i * 100.0
    # Build weights w_ij = 1/d if d<100km else 0
    d = distances_km
    W = np.where((d > 0) & (d < 100.0), 1.0 / d, 0.0)
    n = len(y)
    y_bar = np.nanmean(y)
    # Replace NaN with mean for stability
    y_f = np.where(np.isfinite(y), y, y_bar)
    sum_w = np.sum(W)
    num = 0.0
    for i in range(n):
        for j in range(n):
            num += W[i, j] * (y_f[i] - y_bar) * (y_f[j] - y_bar)
    den = np.sum((y_f - y_bar) ** 2)
    moran_I = float((n / sum_w) * (num / den)) if sum_w > 0 and den > 0 else float('nan')
    metrics["moran_I_uniform_change"] = moran_I

    # 7) Save outputs
    out_dir = Path("Output")
    out_dir.mkdir(parents=True, exist_ok=True)

    # Matrices are large; save summary and per-scheme aggregates
    pd.DataFrame.from_dict(metrics, orient="index").to_csv(out_dir / "metrics_summary.csv", header=["value"])
    for name, arr in A1990_by_scheme.items():
        np.save(out_dir / f"A1990_{name}.npy", arr)
    for name, arr in A2017_by_scheme.items():
        np.save(out_dir / f"A2017_{name}.npy", arr)

    idx_1990.to_csv(out_dir / "index_1990.csv", index=False)
    idx_2017.to_csv(out_dir / "index_2017.csv", index=False)

    # 8) Claims verification (limited to available metrics)
    analysis_results = {
        "metrics_comparison": {
            "gini_2017": metrics.get("gini_service_2017"),
        },
        "temporal_metrics": {
            "cv_1990": metrics.get("cv_1990"),
            "cv_2017": metrics.get("cv_2017"),
        },
        "latency_analysis": {
            "mean_latency_1990": metrics.get("avg_latency_1990"),
            "mean_latency_2017": metrics.get("avg_latency_2017"),
            "travel_time_improvement_pct": metrics.get("pct_change_uniform"),
        },
        # Room to extend with by_city_size and others
    }
    with open(out_dir / "analysis_results.json", "w", encoding="utf-8") as f:
        json.dump(analysis_results, f, ensure_ascii=False, indent=2)

    verifier = PaperClaimsVerifier(tolerance_pct=5.0)
    verification_df = verifier.verify_all_claims(analysis_results)
    verifier.save_report(str(out_dir / "claims_verification.csv"))
    verifier.generate_latex_table(str(out_dir / "claims_verification.tex"))

    print("\n✓ Analysis complete. Outputs saved in Output/")


if __name__ == "__main__":
    main()


