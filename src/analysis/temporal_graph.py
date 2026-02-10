"""
Temporal Time-Expanded Graph Builder and Accessibility Computation
=================================================================

This module constructs a time-expanded graph from railway schedules and
computes schedule-dependent accessibility A(i, j, t) for all origins i,
destinations j and departure time slots t.

Design goals:
- Explicit station–time nodes and three edge types: wait, train, (optional) road
- Circular time handling (overnight wrap-around)
- Configurable temporal resolution and auxiliary connections
- Numpy-friendly output: 3D accessibility matrix in minutes

Note: This implementation prioritizes clarity and reproducibility. For
large networks, consider chunking origins and parallelizing by origin/time.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple, Optional, List

import numpy as np
import pandas as pd
import networkx as nx


@dataclass
class TemporalGraphConfig:
    slot_duration_minutes: int = 5
    slots_per_day: int = 288  # 24h * 60 / slot_duration
    # Auxiliary road connections (optional)
    enable_road_edges: bool = False
    road_threshold_km: float = 50.0
    road_speed_kmh: float = 40.0
    intermodal_penalty_minutes: float = 10.0  # Cost of switching train<->road
    # Computation
    max_travel_minutes: int = 24 * 60  # cap to avoid pathological cycles


class TemporalGraph:
    def __init__(
        self,
        stations: pd.DataFrame,
        schedule: pd.DataFrame,
        station_id_col: str = "Leo",
        station_name_col: str = "Estacion",
        config: Optional[TemporalGraphConfig] = None,
        distances_km: Optional[np.ndarray] = None,
    ):
        self.stations = stations.reset_index(drop=True)
        self.schedule = schedule.copy()
        self.station_id_col = station_id_col
        self.station_name_col = station_name_col
        self.config = config or TemporalGraphConfig()
        self.distances_km = distances_km

        # Build station index mapping
        self.station_to_idx: Dict[int, int] = {}
        self.idx_to_station: List[int] = []
        if self.station_id_col in self.stations.columns:
            ids = self.stations[self.station_id_col].astype(int).tolist()
        else:
            ids = list(range(len(self.stations)))
        self.idx_to_station = ids
        self.station_to_idx = {sid: i for i, sid in enumerate(ids)}

        # Map schedule station identifiers to indices
        self._normalize_schedule_station_ids()

        # Graph
        self.G = nx.DiGraph()

    def _normalize_schedule_station_ids(self):
        # Accept either numeric IDs consistent with stations or names;
        # build DepIdx / ArrIdx columns referencing station indices
        if "DepIdx" in self.schedule.columns and "ArrIdx" in self.schedule.columns:
            return

        if "DepStat" in self.schedule.columns and np.issubdtype(
            self.schedule["DepStat"].dtype, np.number
        ):
            # numeric IDs
            self.schedule["DepIdx"] = self.schedule["DepStat"].astype(int).map(
                self.station_to_idx
            )
            self.schedule["ArrIdx"] = self.schedule["ArrStat"].astype(int).map(
                self.station_to_idx
            )
        elif "DepStat" in self.schedule.columns and self.station_name_col in self.stations.columns:
            # names: match by name (case-insensitive)
            name_to_idx = {
                str(n).strip().lower(): i
                for i, n in enumerate(self.stations[self.station_name_col].astype(str))
            }
            self.schedule["DepIdx"] = (
                self.schedule["DepStat"].astype(str).str.lower().map(name_to_idx)
            )
            self.schedule["ArrIdx"] = (
                self.schedule["ArrStat"].astype(str).str.lower().map(name_to_idx)
            )

        # Drop rows we cannot map
        self.schedule = self.schedule.dropna(subset=["DepIdx", "ArrIdx"]).copy()
        self.schedule["DepIdx"] = self.schedule["DepIdx"].astype(int)
        self.schedule["ArrIdx"] = self.schedule["ArrIdx"].astype(int)

    def _to_slot(self, hour: int, minute: int) -> int:
        return (hour * 60 + minute) // self.config.slot_duration_minutes

    def build(self):
        n_stations = len(self.stations)
        S = self.config.slots_per_day
        dt = self.config.slot_duration_minutes

        # Add nodes for all station-time pairs
        for s in range(n_stations):
            for t in range(S):
                self.G.add_node((s, t))

        # Wait edges: (s, t) -> (s, t+1)
        for s in range(n_stations):
            for t in range(S):
                t_next = (t + 1) % S
                self.G.add_edge((s, t), (s, t_next), weight=dt, etype="wait")

        # Train edges
        for _, row in self.schedule.iterrows():
            dep_s = int(row["DepIdx"])
            arr_s = int(row["ArrIdx"])
            dep_slot = self._to_slot(int(row["DepHour"]), int(row["DepMin"]))
            arr_slot = self._to_slot(int(row["ArrHour"]), int(row["ArrMin"]))

            # Duration in minutes accounting for wrap-around across midnight
            slot_diff = (arr_slot - dep_slot) % S
            duration_min = max(slot_diff, 1) * dt
            self.G.add_edge((dep_s, dep_slot), (arr_s, arr_slot), weight=duration_min, etype="train")

        # Optional road edges with intermodal penalty
        # Road edges connect stations at all times, but incur penalty for mode switch
        if self.config.enable_road_edges and self.distances_km is not None:
            threshold = self.config.road_threshold_km
            speed_kmh = self.config.road_speed_kmh
            penalty = self.config.intermodal_penalty_minutes
            
            # Sample time slots for road edges to reduce graph size
            # Adaptive sampling: aim for ~30-60 min intervals regardless of slot duration
            # Full mode (5 min): sample every 30 min
            # Test mode (60 min): sample every 60 min
            target_sample_minutes = 30
            sample_interval = max(1, target_sample_minutes // dt)
            actual_sample_minutes = sample_interval * dt
            
            print(f"  Adding road edges: threshold={threshold}km, speed={speed_kmh}km/h, penalty={penalty}min")
            print(f"  Temporal sampling: every {actual_sample_minutes} minutes (every {sample_interval} slot{'s' if sample_interval > 1 else ''})")
            
            n_road_edges = 0
            for i in range(n_stations):
                for j in range(n_stations):
                    if i == j:
                        continue
                    d_km = float(self.distances_km[i, j])
                    if d_km <= 0 or d_km > threshold:
                        continue
                    # Total time = travel time + intermodal penalty
                    travel_min = (d_km / speed_kmh) * 60.0 + penalty
                    slots_needed = max(int(np.ceil(travel_min / dt)), 1)
                    # Sample time slots instead of connecting all slots
                    for t in range(0, S, sample_interval):
                        t_arr = (t + slots_needed) % S
                        self.G.add_edge((i, t), (j, t_arr), weight=travel_min, etype="road")
                        n_road_edges += 1
            
            print(f"  Created {n_road_edges:,} road edges (sampled temporal resolution)")

        return self

    def compute_wait_and_total_from_source(self, origin_idx: int, t0: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        From source (origin_idx, t0), compute for each destination j the minimal
        total travel time and corresponding waiting time along the minimal path.

        Returns
        -------
        wait_minutes : ndarray (n_stations,)
        total_minutes : ndarray (n_stations,)
        """
        n_stations = len(self.stations)
        S = self.config.slots_per_day

        source = (origin_idx, t0)
        # Distances and paths to all reachable nodes
        lengths, paths = nx.single_source_dijkstra(
            self.G, source=source, weight="weight"
        )

        wait_per_dest = np.full(n_stations, np.inf, dtype=float)
        total_per_dest = np.full(n_stations, np.inf, dtype=float)

        # For each reachable node (j, tau), evaluate candidate
        for (j, tau), dist_min in lengths.items():
            # Skip nodes that are not station-time tuples
            if not isinstance(j, int):
                continue
            # Sum waiting along the path
            path_nodes = paths[(j, tau)]
            wait_sum = 0.0
            for u, v in zip(path_nodes[:-1], path_nodes[1:]):
                et = self.G.edges[u, v].get("etype", None)
                if et == "wait":
                    wait_sum += float(self.G.edges[u, v]["weight"])

            # Keep best by total time
            if dist_min < total_per_dest[j]:
                total_per_dest[j] = float(dist_min)
                wait_per_dest[j] = float(wait_sum)

        # Zero self
        wait_per_dest[origin_idx] = 0.0
        total_per_dest[origin_idx] = 0.0

        return wait_per_dest, total_per_dest

    def compute_accessibility_matrix(
        self,
        origins: Optional[List[int]] = None,
        time_slots: Optional[List[int]] = None,
        n_jobs: int = -1,
        batch_size: int = 10,
    ) -> np.ndarray:
        """
        Compute A(i, j, t): minimal travel time in minutes from origin i at
        departure slot t to any temporal instance of destination j (earliest arrival).

        Parameters
        ----------
        origins : list[int], optional
            Subset of origin station indices to compute; default: all
        time_slots : list[int], optional
            Subset of departure slots; default: all
        n_jobs : int, optional
            Number of parallel jobs (-1 = all cores, 1 = sequential)
        batch_size : int, optional
            Number of origins to process per batch (for memory efficiency)
        """
        n_stations = len(self.stations)
        S = self.config.slots_per_day
        dt = self.config.slot_duration_minutes

        origins = list(range(n_stations)) if origins is None else origins
        time_slots = list(range(S)) if time_slots is None else time_slots

        A = np.full((n_stations, n_stations, S), np.inf, dtype=float)

        print(f"  Computing {len(origins)} origins × {len(time_slots)} time slots = {len(origins) * len(time_slots)} shortest path problems")
        print(f"  Graph size: {self.G.number_of_nodes():,} nodes, {self.G.number_of_edges():,} edges")
        
        if n_jobs == 1:
            # Sequential computation
            for idx, i in enumerate(origins):
                if (idx + 1) % 50 == 0:
                    print(f"    Processed {idx + 1}/{len(origins)} origins")
                for t0 in time_slots:
                    A[i, :, t0] = self._compute_single_origin_time(i, t0)
        else:
            # Parallel computation
            from joblib import Parallel, delayed
            
            # Create batches of origins for memory efficiency
            origin_batches = [origins[i:i + batch_size] for i in range(0, len(origins), batch_size)]
            
            print(f"  Using {n_jobs if n_jobs > 0 else 'all'} cores, {len(origin_batches)} batches of ~{batch_size} origins")
            
            def compute_origin_batch(origin_batch):
                """Compute accessibility for a batch of origins"""
                batch_results = {}
                for i in origin_batch:
                    batch_results[i] = {}
                    for t0 in time_slots:
                        batch_results[i][t0] = self._compute_single_origin_time(i, t0)
                return batch_results
            
            # Execute in parallel with threading backend (shares memory, no pickling)
            # Use threading instead of loky to avoid MemoryError when serializing large graphs
            batch_results = Parallel(n_jobs=n_jobs, verbose=1, backend='threading')(
                delayed(compute_origin_batch)(batch) for batch in origin_batches
            )
            
            # Collect results
            for batch_result in batch_results:
                for i, time_results in batch_result.items():
                    for t0, accessibility_row in time_results.items():
                        A[i, :, t0] = accessibility_row

        # Zero self-access at any time by convention
        for t in range(S):
            for i in range(n_stations):
                A[i, i, t] = 0.0

        return A
    
    def _compute_single_origin_time(self, origin: int, t0: int) -> np.ndarray:
        """
        Compute accessibility from single origin at single departure time.
        
        Returns
        -------
        ndarray
            Accessibility to all destinations (shape: n_stations)
        """
        n_stations = len(self.stations)
        source = (origin, t0)
        
        # Dijkstra single-source
        lengths: Dict[Tuple[int, int], float] = nx.single_source_dijkstra_path_length(
            self.G, source=source, cutoff=self.config.max_travel_minutes, weight="weight"
        )

        # For each destination, take min over all its time nodes
        arrival_best = np.full(n_stations, np.inf, dtype=float)
        for (j, tau), dist_min in lengths.items():
            if dist_min < arrival_best[j]:
                arrival_best[j] = dist_min

        return arrival_best


