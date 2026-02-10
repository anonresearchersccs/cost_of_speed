"""
Counterfactual Network Builder
================================

Constructs "enhanced conventional rail" counterfactual scenario following
strict methodological principles.

Key principles:
1. Fixed network topology (only routes existing in 1990)
2. Improved travel times (15% faster via modernization)
3. Optimized service allocation (budget-constrained)
4. Uniform temporal distribution (minimize waiting)

Author: Federico Pablo-Martí et al.
Date: October 2025
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from typing import Tuple, Optional, Dict
from dataclasses import dataclass


@dataclass
class CounterfactualConfig:
    """Configuration for counterfactual scenario"""
    # Budget
    hsr_investment_billion_eur: float = 60.0
    annual_amortization_rate: float = 0.05  # 5% over 20 years
    
    # Cost model (euros)
    cost_fixed_per_service_annual: float = 50000
    cost_variable_per_km: float = 0.50
    
    # Infrastructure capacity (services/day)
    capacity_single_track: int = 12
    capacity_double_track: int = 48
    
    # Modernization
    travel_time_improvement_factor: float = 0.85  # 15% faster
    
    # Route selection
    n_priority_routes: int = 100  # Top routes by population product (configurable)
    
    # Accessibility model
    beta: float = 1.0  # Distance decay parameter (temporal penalty)
    
    # Service classification thresholds (km/h)
    speed_express_threshold: float = 75.0  # Rápido/Express
    speed_regional_threshold: float = 55.0  # Regional


class CounterfactualBuilder:
    """
    Builds counterfactual "enhanced conventional rail" scenario.
    
    Methodology:
    1. Identify priority routes (by population × distance)
    2. Optimize service allocation under budget constraint
    3. Add services with improved travel times (+15% speed)
    4. Distribute services uniformly across day
    5. Build temporal network and compute accessibility
    """
    
    def __init__(
        self,
        schedule_1990: pd.DataFrame,
        stations: pd.DataFrame,
        distances_km: np.ndarray,
        config: Optional[CounterfactualConfig] = None,
        track_type: Optional[np.ndarray] = None
    ):
        self.schedule_base = schedule_1990.copy()
        self.stations = stations
        self.distances_km = distances_km
        self.config = config or CounterfactualConfig()
        
        # Track type: 1=single, 2=double (default: assume double for main routes)
        self.track_type = track_type
        
        # Derived
        self.annual_budget = (
            self.config.hsr_investment_billion_eur * 
            self.config.annual_amortization_rate * 
            1e9
        )
    
    def identify_priority_routes(self) -> pd.DataFrame:
        """
        Identify priority routes based on population product.
        
        Returns routes that EXISTED in 1990 (topological constraint).
        Includes service classification (Express/Regional/Slow).
        """
        route_data = []
        
        for _, row in self.schedule_base.iterrows():
            i, j = int(row['DepStat']), int(row['ArrStat'])
            
            # Validate indices
            if i >= len(self.stations) or j >= len(self.stations):
                continue
            
            pop_i = self.stations.iloc[i].get('Population', 10000)
            pop_j = self.stations.iloc[j].get('Population', 10000)
            dist_km = self.distances_km[i, j]
            
            # Calculate travel time of this service
            travel_min = (
                (row['ArrHour'] - row['DepHour']) * 60 +
                (row['ArrMin'] - row['DepMin'])
            )
            
            # Calculate average speed (km/h)
            speed_kmh = (dist_km / travel_min * 60) if travel_min > 0 else 0
            
            # Classify service type
            if speed_kmh >= self.config.speed_express_threshold:
                service_type = 'Express'
            elif speed_kmh >= self.config.speed_regional_threshold:
                service_type = 'Regional'
            else:
                service_type = 'Slow'
            
            route_data.append({
                'origin': i,
                'dest': j,
                'pop_product': pop_i * pop_j,
                'distance_km': dist_km,
                'travel_time_min': travel_min,
                'speed_kmh': speed_kmh,
                'service_type': service_type,
                'current_freq': 1
            })
        
        df_routes = pd.DataFrame(route_data)
        
        # Aggregate by route (count existing services)
        df_routes = df_routes.groupby(['origin', 'dest']).agg({
            'pop_product': 'first',
            'distance_km': 'first',
            'travel_time_min': 'min',  # Fastest service
            'speed_kmh': 'max',  # Fastest speed
            'service_type': lambda x: x.iloc[0],  # Type of fastest
            'current_freq': 'sum'  # Total daily services
        }).reset_index()
        
        # Add track capacity (determine from current frequency or default)
        # Heuristic: if current_freq > 12, likely double track
        df_routes['track_type'] = df_routes['current_freq'].apply(
            lambda f: 2 if f > 12 else 1
        )
        df_routes['max_capacity'] = df_routes['track_type'].apply(
            lambda t: self.config.capacity_double_track if t == 2 
            else self.config.capacity_single_track
        )
        
        # Select top routes by population importance
        df_routes = df_routes.nlargest(
            self.config.n_priority_routes, 
            'pop_product'
        )
        
        return df_routes
    
    def optimize_service_allocation(
        self,
        df_routes: pd.DataFrame
    ) -> np.ndarray:
        """
        Optimize allocation of additional services under budget constraint.
        
        Implements methodology from COUNTERFACTUAL_METHODOLOGY.md (PASO 4):
        - Objective: max Σ_ij p_i × p_j × [τ_ij(f_ij)]^(-β)
        - Constraints: budget + capacity limits
        
        Returns
        -------
        ndarray
            Optimal additional services per route
        """
        n_routes = len(df_routes)
        df_routes_reset = df_routes.reset_index(drop=True)
        
        def objective(additional_freqs):
            """
            Maximize accessibility benefit with temporal penalty.
            
            Uses waiting time as function of frequency:
            τ_ij(f) = travel_time + waiting_time(f)
            waiting_time(f) ~ 1/(2f) for uniform distribution
            """
            total_benefit = 0.0
            
            for idx in range(len(df_routes_reset)):
                row = df_routes_reset.iloc[idx]
                current = row['current_freq']
                additional = max(0, additional_freqs[idx])
                new_freq = current + additional
                
                # Effective travel time (includes waiting)
                travel_time = row['travel_time_min']
                wait_current = 30.0 / max(current, 1)  # Average wait: 30min/freq
                wait_new = 30.0 / max(new_freq, 1)
                
                tau_current = travel_time + wait_current
                tau_new = travel_time + wait_new
                
                # Accessibility benefit: population × [τ^(-β)]
                # Higher β = stronger penalty on travel time
                pop_prod = row['pop_product']
                benefit = pop_prod * (
                    tau_new ** (-self.config.beta) - 
                    tau_current ** (-self.config.beta)
                )
                total_benefit += benefit
            
            return -total_benefit  # Minimize negative = maximize
        
        def cost_constraint(additional_freqs):
            """Budget constraint: total annual cost ≤ budget"""
            total_cost = 0.0
            
            for idx in range(len(df_routes_reset)):
                row = df_routes_reset.iloc[idx]
                additional = max(0, additional_freqs[idx])
                dist_km = row['distance_km']
                
                # Annual cost per service
                cost_per_service = (
                    self.config.cost_fixed_per_service_annual +
                    self.config.cost_variable_per_km * dist_km
                ) * 365  # Days per year
                
                total_cost += additional * cost_per_service
            
            return self.annual_budget - total_cost  # Must be >= 0
        
        # Initial guess
        x0 = np.ones(n_routes) * 5
        
        # Bounds: 0 to capacity limit per route (respects track type)
        bounds = []
        for idx in range(len(df_routes_reset)):
            row = df_routes_reset.iloc[idx]
            current = row['current_freq']
            max_capacity = row['max_capacity']
            
            # Additional services cannot exceed remaining capacity
            max_additional = max(0, max_capacity - current)
            bounds.append((0, max_additional))
        
        # Optimize
        result = minimize(
            objective,
            x0,
            method='SLSQP',
            bounds=bounds,
            constraints=[{'type': 'ineq', 'fun': cost_constraint}],
            options={'maxiter': 300, 'ftol': 1e-6}
        )
        
        if result.success:
            return result.x
        else:
            print(f"Warning: Optimization did not fully converge (status: {result.message})")
            # Return best found solution even if not fully converged
            return result.x
    
    def build_enhanced_schedule(
        self,
        df_routes: pd.DataFrame,
        optimal_additional: np.ndarray
    ) -> pd.DataFrame:
        """
        Build enhanced schedule with optimized additional services.
        
        Each new service:
        1. Uses fastest 1990 service as template (maintains route structure)
        2. Improves travel time by 15% (modernized rolling stock)
        3. Distributes evenly across 24h (minimizes waiting)
        """
        schedule_enhanced = self.schedule_base.copy()
        
        # Reset index to ensure alignment with optimal_additional array
        df_routes_reset = df_routes.reset_index(drop=True)
        
        for idx, row in df_routes_reset.iterrows():
            n_add = int(optimal_additional[idx])
            if n_add == 0:
                continue
            
            origin, dest = int(row['origin']), int(row['dest'])
            
            # Get all services for this route
            route_services = self.schedule_base[
                (self.schedule_base['DepStat'] == origin) &
                (self.schedule_base['ArrStat'] == dest)
            ]
            
            if len(route_services) == 0:
                continue
            
            # Use fastest service as template (represents "Express" service)
            template = route_services.iloc[0]
            
            # Improved travel time (15% faster via modernization)
            original_travel_min = row['travel_time_min']
            improved_travel_min = original_travel_min * self.config.travel_time_improvement_factor
            
            # Add uniformly distributed services
            total_services = row['current_freq'] + n_add
            
            for k in range(n_add):
                new_service = template.copy()
                
                # Even spacing across 24h
                hour_offset = (k + 1) * 24.0 / total_services
                new_dep_hour = int(hour_offset) % 24
                new_dep_min = int((hour_offset % 1) * 60)
                
                # Calculate arrival with improved travel time
                total_min = new_dep_hour * 60 + new_dep_min + improved_travel_min
                new_arr_hour = int(total_min // 60) % 24
                new_arr_min = int(total_min % 60)
                
                # Update service
                new_service['DepHour'] = new_dep_hour
                new_service['DepMin'] = new_dep_min
                new_service['ArrHour'] = new_arr_hour
                new_service['ArrMin'] = new_arr_min
                new_service['Train'] = f"CF_Enhanced_{origin}_{dest}_{k}"
                
                schedule_enhanced = pd.concat(
                    [schedule_enhanced, new_service.to_frame().T],
                    ignore_index=True
                )
        
        return schedule_enhanced
    
    def build_counterfactual(self) -> Tuple[pd.DataFrame, pd.DataFrame, Dict]:
        """
        Complete counterfactual construction pipeline.
        
        Implements full methodology from COUNTERFACTUAL_METHODOLOGY.md.
        
        Returns
        -------
        schedule_cf : DataFrame
            Enhanced schedule
        df_routes : DataFrame
            Route allocation details (includes service classification)
        summary : dict
            Summary statistics
        """
        print("\n" + "=" * 70)
        print("COUNTERFACTUAL: Enhanced Conventional Rail")
        print("=" * 70)
        print(f"\nBudget: €{self.annual_budget/1e9:.2f} billion/year")
        print(f"Travel time improvement: {(1-self.config.travel_time_improvement_factor)*100:.0f}%")
        print(f"Distance decay parameter (β): {self.config.beta}")
        
        # Step 1: Identify routes
        df_routes = self.identify_priority_routes()
        print(f"\nPriority routes identified: {len(df_routes)}")
        
        # Service classification breakdown
        service_counts = df_routes['service_type'].value_counts()
        print("\nService classification (1990 base):")
        for stype, count in service_counts.items():
            print(f"  {stype}: {count} routes")
        
        # Track type breakdown
        track_counts = df_routes['track_type'].value_counts()
        print("\nInfrastructure capacity:")
        print(f"  Single track routes: {track_counts.get(1, 0)} (max {self.config.capacity_single_track} services/day)")
        print(f"  Double track routes: {track_counts.get(2, 0)} (max {self.config.capacity_double_track} services/day)")
        
        # Step 2: Optimize
        print("\nOptimizing service allocation...")
        print("  Constraints: budget + track capacity limits")
        optimal_additional = self.optimize_service_allocation(df_routes)
        
        # Step 3: Build enhanced schedule
        print("\nBuilding enhanced schedule...")
        df_routes['additional_services'] = optimal_additional
        schedule_cf = self.build_enhanced_schedule(df_routes, optimal_additional)
        
        # Summary statistics
        total_added = int(optimal_additional.sum())
        routes_enhanced = (optimal_additional > 0.5).sum()
        
        # Calculate actual budget used
        actual_cost = 0.0
        df_routes_reset = df_routes.reset_index(drop=True)
        for idx, row in df_routes_reset.iterrows():
            additional = optimal_additional[idx]
            if additional > 0:
                cost_per_service = (
                    self.config.cost_fixed_per_service_annual +
                    self.config.cost_variable_per_km * row['distance_km']
                ) * 365
                actual_cost += additional * cost_per_service
        
        budget_utilization = (actual_cost / self.annual_budget) * 100
        
        summary = {
            'base_services': len(self.schedule_base),
            'added_services': total_added,
            'total_services': len(schedule_cf),
            'routes_enhanced': routes_enhanced,
            'budget_total_billion': self.annual_budget / 1e9,
            'budget_used_billion': actual_cost / 1e9,
            'budget_utilization_pct': budget_utilization,
            'service_types': service_counts.to_dict(),
            'track_types': track_counts.to_dict(),
            'beta': self.config.beta,
            'speed_improvement_pct': (1 - self.config.travel_time_improvement_factor) * 100
        }
        
        print(f"\n✓ Counterfactual successfully built:")
        print(f"  Base services (1990): {summary['base_services']}")
        print(f"  Added services: {summary['added_services']}")
        print(f"  Total services: {summary['total_services']}")
        print(f"  Routes enhanced: {summary['routes_enhanced']}")
        print(f"  Budget used: €{summary['budget_used_billion']:.2f}B ({budget_utilization:.1f}%)")
        
        return schedule_cf, df_routes, summary


# Example usage
if __name__ == "__main__":
    print("Counterfactual Builder Module")
    print("See COUNTERFACTUAL_METHODOLOGY.md for detailed documentation")




