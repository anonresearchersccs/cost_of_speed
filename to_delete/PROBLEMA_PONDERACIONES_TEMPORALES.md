# ⚠️ PROBLEMA DETECTADO: Ponderaciones Temporales No Aplicadas Consistentemente

## 🔍 Diagnóstico

He identificado una **inconsistencia crítica** en la aplicación de los esquemas de ponderación temporal en el análisis.

---

## 📊 Situación Actual

Existen **DOS flujos de análisis paralelos** que usan diferentes calculadores:

### 1. **Análisis Principal** (❌ NO USA PONDERACIONES)

**Ubicación**: Celda 42 - `NetworkAnalyzer`

**Calculador usado**: `AccessibilityCalculator` (línea 31428)

**Problema**: En línea 31260, el método `calculate_aggregate_accessibility` hace:

```python
accessibility_by_time = np.array(accessibility_by_time)

if return_temporal:
    return accessibility_by_time
else:
    return accessibility_by_time.mean()  # ❌ PROMEDIO UNIFORME SIN PONDERACIONES
```

**Impacto**: 
- ✅ Análisis de red (topología, servicios, Gini)
- ❌ DID regressions
- ❌ Comparaciones 1990 vs 2017
- ❌ Análisis por tamaño de ciudad
- ❌ Análisis contrafactual

**TODOS estos análisis usan ponderación uniforme implícita**, no los tres esquemas.

---

### 2. **Análisis de Sensibilidad** (✅ USA PONDERACIONES)

**Ubicación**: Celdas 60-62

**Calculador usado**: `TemporalAccessibilityCalculator` (desde `src/metrics/temporal_accessibility.py`)

**Correcto**: Aplica los tres esquemas:

```python
schemes_1990 = temporal_calc.calculate_all_schemes(accessibility_3d_1990)
schemes_2017 = temporal_calc.calculate_all_schemes(accessibility_3d_2017)
```

**Pero**: Este análisis es **separado y posterior**. No se integra con el análisis principal.

---

## 🎯 Consecuencias

### Problema Metodológico:

1. **Paper dice**: "We calculate accessibility with two complementary temporal aggregation schemes" (Celda 4)

2. **Realidad**: El análisis principal (NetworkAnalyzer) solo usa **ponderación uniforme implícita**

3. **Los tres esquemas solo se calculan en el análisis de sensibilidad**, que es:
   - Separado del flujo principal
   - No se usa para DID, comparaciones, etc.
   - Solo genera una tabla/figura al final

### Impacto en Resultados:

- **Tablas 1-3**: Basadas en NetworkAnalyzer → solo uniform (implícito)
- **DID analysis**: Solo uniform (implícito)  
- **Counterfactual**: Solo uniform (implícito)
- **Tabla/Figura de esquemas temporales**: SÍ usa los tres esquemas, pero es post-hoc

---

## ✅ Solución Propuesta

### Opción A: **Integración Completa** (Recomendada)

Modificar `NetworkAnalyzer` para usar `TemporalAccessibilityCalculator` y calcular métricas para los TRES esquemas.

#### Cambios necesarios:

1. **En `NetworkAnalyzer.__init__`** (línea 31412):

```python
def __init__(
    self,
    networks: Dict[int, csr_matrix],
    stations: gpd.GeoDataFrame,
    schedules: Dict[int, pd.DataFrame],
    distance_matrix: np.ndarray,
    config: AnalysisConfig,
    temporal_calc: TemporalAccessibilityCalculator  # ← AÑADIR
):
    self.networks = networks
    self.stations = stations
    self.schedules = schedules
    self.distance_matrix = distance_matrix
    self.config = config
    self.temporal_calc = temporal_calc  # ← AÑADIR
    
    # Initialize accessibility calculators for each year
    self.calculators = {
        year: AccessibilityCalculator(net, stations, distance_matrix, config)
        for year, net in networks.items()
    }
    
    # Storage for results
    self.results = {}
```

2. **Nuevo método para calcular accesibilidades con ponderaciones**:

```python
def calculate_accessibility_all_schemes(self, year: int) -> Dict[str, np.ndarray]:
    """
    Calculate accessibility for all temporal weighting schemes.
    
    Returns
    -------
    dict
        {scheme_name: accessibility_matrix} for each scheme
    """
    # 1. Build 3D accessibility matrix A(i,j,t)
    n_stations = len(self.stations)
    n_slots = self.config.slots_per_day
    
    # Sample time slots for computational efficiency
    sample_interval = max(1, 60 // self.config.slot_duration_minutes)  # Every ~1 hour
    time_slots_sampled = list(range(0, n_slots, sample_interval))
    
    print(f"  Calculating 3D accessibility for {year}...")
    print(f"    Origins: {n_stations}, Destinations: {n_stations}, Time slots: {len(time_slots_sampled)}")
    
    A_3d = np.full((n_stations, n_stations, len(time_slots_sampled)), np.inf)
    
    calc = self.calculators[year]
    
    for i, station_idx in enumerate(range(n_stations)):
        if (i + 1) % 50 == 0:
            print(f"      Processed {i+1}/{n_stations} origins...")
        
        for t_idx, slot in enumerate(time_slots_sampled):
            A_3d[station_idx, :, t_idx] = calc.calculate_temporal_accessibility(
                station_idx, slot
            )
    
    # 2. Apply all weighting schemes
    print(f"  Applying temporal weighting schemes...")
    
    # Interpolate to full temporal resolution if sampled
    if len(time_slots_sampled) < n_slots:
        # Simple interpolation to full resolution
        A_3d_full = np.zeros((n_stations, n_stations, n_slots))
        for i in range(n_stations):
            for j in range(n_stations):
                A_3d_full[i, j, :] = np.interp(
                    np.arange(n_slots),
                    time_slots_sampled,
                    A_3d[i, j, :]
                )
        A_3d = A_3d_full
    
    schemes_results = self.temporal_calc.calculate_all_schemes(A_3d)
    
    print(f"  ✓ Calculated for {len(schemes_results)} schemes")
    
    return schemes_results
```

3. **Modificar `analyze_all_metrics` para usar los tres esquemas**:

```python
def analyze_all_metrics(self) -> pd.DataFrame:
    """
    Calculate comprehensive accessibility metrics for all years and schemes.
    """
    print("\n" + "=" * 60)
    print("COMPREHENSIVE NETWORK ANALYSIS (ALL TEMPORAL SCHEMES)")
    print("=" * 60)
    
    all_results = []
    
    # Calculate for each year and each scheme
    for year in sorted(self.networks.keys()):
        print(f"\n--- Analyzing {year} Network ---")
        
        # Get accessibility for all schemes
        schemes = self.calculate_accessibility_all_schemes(year)
        
        for scheme_name, A_daily in schemes.items():
            print(f"\n  Scheme: {scheme_name}")
            
            # Calculate metrics for this scheme
            mean_acc = A_daily[A_daily > 0].mean()
            median_acc = np.median(A_daily[A_daily > 0])
            
            # Bootstrap CI
            mean_ci_lower, mean_ci_upper = bootstrap_confidence_interval(
                A_daily[A_daily > 0].flatten(),
                np.mean
            )[1:]
            
            all_results.append({
                'Year': year,
                'Scheme': scheme_name,
                'Metric': 'Mean_Accessibility_Min',
                'Value': mean_acc,
                'CI_Lower': mean_ci_lower,
                'CI_Upper': mean_ci_upper
            })
            
            print(f"    Mean accessibility: {mean_acc:.2f} min")
        
        # Add scheme-independent metrics (service Gini, etc.)
        # ... resto del código
    
    results_df = pd.DataFrame(all_results)
    return results_df
```

4. **Actualizar llamada en celda 42**:

```python
analyzer = NetworkAnalyzer(
    networks={1990: network_1990_multi, 2017: network_2017_multi},
    stations=loader.stations,
    schedules=loader.schedules,
    distance_matrix=loader.distance_matrix,
    config=CONFIG,
    temporal_calc=temporal_calc  # ← AÑADIR
)

# Calculate all metrics (now with all schemes)
metrics_df = analyzer.analyze_all_metrics()
```

---

### Opción B: **Documentación Explícita** (Rápida pero menos rigurosa)

Si no quieres rehacer el análisis, al menos documenta claramente:

1. **En el paper**: 
   > "The main analysis (Tables 1-3, DID) uses uniform temporal weighting for computational efficiency and interpretability. Section X.X presents a robustness check comparing uniform, stylized demand, and business hours weighting schemes, confirming that qualitative conclusions are robust to temporal aggregation choices."

2. **Añadir nota en notebook**:
   ```markdown
   **Note**: The NetworkAnalyzer uses uniform temporal weighting (simple average over time slots) for the main analysis. The dual temporal weighting analysis (Cells 60-62) serves as a robustness check, demonstrating that conclusions hold under different temporal aggregation schemes.
   ```

---

### Opción C: **Enfoque Híbrido** (Equilibrio)

1. Mantener NetworkAnalyzer con uniform (para análisis principal)
2. Añadir método `analyze_with_all_schemes()` separado que:
   - Calcula métricas clave con los tres esquemas
   - Genera tabla comparativa
   - Se usa para el análisis de sensibilidad

3. En el paper, estructura clara:
   - **Main results** (Tables 1-3): Uniform weighting
   - **Robustness** (Table/Figure X): All three schemes
   - **Conclusion**: "Results are robust to temporal aggregation..."

---

## 📋 Recomendación

**OPCIÓN A** es la más rigurosa metodológicamente:

✅ **Ventajas**:
- Completamente transparente
- Todas las métricas se calculan con los tres esquemas
- Permite analizar si HSR impacto difiere por esquema
- Mayor rigor científico

❌ **Desventajas**:
- Requiere más tiempo computacional (~3x)
- Requiere modificar NetworkAnalyzer y re-ejecutar análisis
- Tablas más complejas (una fila por año×esquema)

Si el tiempo es limitado, **OPCIÓN C** es un buen compromiso.

---

## 🚨 Acción Inmediata Requerida

Decide qué opción prefieres y te ayudo a implementarla. El análisis actual está **metodológicamente inconsistente** con lo que se describe en el paper.

---

## 📊 Verificación Rápida

Para confirmar el problema, ejecuta en una celda nueva:

```python
# Ver qué hace AccessibilityCalculator
calc = analyzer.calculators[1990]
agg = calc.calculate_aggregate_accessibility(return_temporal=True)

print(f"Aggregate accessibility (temporal): {agg}")
print(f"Mean of temporal: {agg.mean()}")  # Esto es lo que se está usando

# Vs lo que deberías usar:
schemes = temporal_calc.calculate_all_schemes(accessibility_3d_1990)
for name, A in schemes.items():
    print(f"{name}: {A[A>0].mean():.2f}")
```

¿Los valores son diferentes? → Confirmación del problema.

---

¿Qué opción prefieres implementar?

