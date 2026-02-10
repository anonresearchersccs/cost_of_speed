# 📊 Análisis: Mejoras Pendientes en Contrafactual

## 🔍 Resumen del Diagnóstico

He analizado los 3 documentos markdown contrafactuales y comparado con el código en `Cost_of_Speed-6.ipynb`.

**HALLAZGO PRINCIPAL**: El notebook usa `CounterfactualOptimizer` (implementación simplificada) en lugar de `CounterfactualBuilder` (implementación completa del módulo).

---

## 📋 Comparación de Implementaciones

### 1. **CounterfactualBuilder** (src/analysis/counterfactual_builder.py) ✅

**Estado**: COMPLETAMENTE IMPLEMENTADO según `COUNTERFACTUAL_IMPLEMENTATION_IMPROVEMENTS.md`

#### Características Implementadas:

| Característica | Estado | Detalle |
|----------------|--------|---------|
| Parámetro β en función objetivo | ✅ | Líneas 210-216 |
| Restricciones de capacidad por tipo de vía | ✅ | Líneas 244-252 |
| Clasificación de servicios (Express/Regional/Slow) | ✅ | Líneas 118-124 |
| Top N rutas configurable | ✅ | Línea 44, 160-163 |
| Resumen enriquecido | ✅ | Líneas 404-423 |
| Mejora de velocidad 15% | ✅ | Línea 307 |
| Distribución uniforme temporal | ✅ | Líneas 312-323 |
| Topología fija (solo rutas 1990) | ✅ | Líneas 293-300 |

**Método principal**: `build_counterfactual()` retorna:
- `schedule_cf`: Horarios mejorados
- `df_routes`: Detalles de asignación con clasificación
- `summary`: Estadísticas completas

---

### 2. **CounterfactualOptimizer** (Cost_of_Speed-6.ipynb, Celda 40) ❌

**Estado**: IMPLEMENTACIÓN SIMPLIFICADA - Falta implementar mejoras

#### Características:

| Característica | Estado | Problema |
|----------------|--------|----------|
| Parámetro β en función objetivo | ❓ | Necesita verificación |
| Restricciones de capacidad por tipo de vía | ❌ | No implementadas |
| Clasificación de servicios | ❌ | No implementada |
| Top N rutas configurable | ❌ | No configurableß |
| Resumen enriquecido | ❌ | Limitado |
| Mejora de velocidad | ❓ | Necesita verificación |
| Distribución uniforme temporal | ❓ | Necesita verificación |
| Topología fija | ✅ | Probablemente sí |

**Método principal**: `optimize_conventional_frequencies()` - menos completo

---

## 🎯 Mejoras Pendientes en el Notebook

### CRÍTICAS (Rigor Metodológico):

#### 1. **Reemplazar CounterfactualOptimizer con CounterfactualBuilder**

**Actual** (Celda 42, línea ~32989):
```python
cf_optimizer = CounterfactualOptimizer(
    baseline_schedule=loader.schedules[1990],
    stations=loader.stations,
    distance_matrix=loader.distance_matrix,
    config=CONFIG
)

cf_result = cf_optimizer.optimize_conventional_frequencies()
```

**DEBE SER** (usando módulo completo):
```python
from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig

# Configurar análisis contrafactual
cf_config = CounterfactualConfig(
    hsr_investment_billion_eur=60.0,
    beta=1.5,  # Igual que análisis principal
    n_priority_routes=100,
    speed_express_threshold=75.0,
    speed_regional_threshold=55.0
)

# Construir contrafactual
cf_builder = CounterfactualBuilder(
    schedule_1990=loader.schedules[1990],
    stations=loader.stations,
    distances_km=loader.distance_matrix,
    config=cf_config
)

# Ejecutar pipeline completo
schedule_cf, routes_cf, summary_cf = cf_builder.build_counterfactual()
```

---

#### 2. **Construir Red Temporal Contrafactual con Esquemas**

**Añadir después** de construir el schedule:

```python
# Construir red temporal contrafactual
print("\nBuilding counterfactual temporal network...")

builder_cf = TemporalNetworkBuilder(loader.stations, CONFIG)
network_cf = builder_cf.build_network(
    schedule_cf,
    include_waiting=True,
    include_road=True,  # ← Mismas conexiones por carretera
    road_distance_matrix=loader.distance_matrix
)

# Crear NetworkAnalyzer para contrafactual
analyzer_cf = NetworkAnalyzer(
    networks={2017: network_cf},  # Comparar con 2017
    stations=loader.stations,
    schedules={2017: schedule_cf},
    distance_matrix=loader.distance_matrix,
    config=CONFIG,
    temporal_calc=temporal_calc  # ← Usar mismos esquemas temporales
)

# Calcular accesibilidad con los 3 esquemas
schemes_cf = analyzer_cf.calculate_accessibility_all_schemes(2017)
```

---

#### 3. **Comparación Multi-Esquema**

**Añadir análisis de robustez**:

```python
# Comparar escenarios con los 3 esquemas temporales
comparison_results = []

for scheme in ['uniform', 'stylized_demand', 'business_hours']:
    # Accesibilidad actual 2017
    A_actual = analyzer._schemes_cache[2017][scheme]
    
    # Accesibilidad contrafactual
    A_cf = schemes_cf[scheme]
    
    # Métricas
    mean_actual = A_actual[A_actual > 0].mean()
    mean_cf = A_cf[A_cf > 0].mean()
    
    # Gini de cambios
    changes_actual = station_results['Accessibility_Change_Pct'].values
    changes_cf = ((A_cf.mean(axis=1) - analyzer._schemes_cache[1990][scheme].mean(axis=1)) / 
                  analyzer._schemes_cache[1990][scheme].mean(axis=1) * 100)
    
    gini_actual = gini_coefficient(changes_actual[np.isfinite(changes_actual)])
    gini_cf = gini_coefficient(changes_cf[np.isfinite(changes_cf)])
    
    comparison_results.append({
        'Scheme': scheme,
        'Scenario': 'Actual HSR',
        'Mean_Accessibility_2017': mean_actual,
        'Gini_Changes': gini_actual,
        'Pct_Stations_Improved': (changes_actual > 0).sum() / len(changes_actual) * 100
    })
    
    comparison_results.append({
        'Scheme': scheme,
        'Scenario': 'Counterfactual',
        'Mean_Accessibility_2017': mean_cf,
        'Gini_Changes': gini_cf,
        'Pct_Stations_Improved': (changes_cf > 0).sum() / len(changes_cf) * 100
    })

comparison_df = pd.DataFrame(comparison_results)
```

---

#### 4. **Análisis de Sensibilidad β**

**Añadir celda nueva**:

```python
# ============================================================================
# SENSITIVITY ANALYSIS: Distance Decay Parameter β
# ============================================================================

print("="*80)
print("COUNTERFACTUAL SENSITIVITY TO β")
print("="*80)

beta_values = [0.5, 1.0, 1.5, 2.0]
sensitivity_results = []

for beta in beta_values:
    print(f"\nTesting β = {beta}...")
    
    # Build counterfactual with this β
    cf_config_beta = CounterfactualConfig(beta=beta)
    builder_beta = CounterfactualBuilder(
        schedule_1990=loader.schedules[1990],
        stations=loader.stations,
        distances_km=loader.distance_matrix,
        config=cf_config_beta
    )
    
    schedule_cf_beta, routes_cf_beta, summary_beta = builder_beta.build_counterfactual()
    
    sensitivity_results.append({
        'beta': beta,
        'services_added': summary_beta['added_services'],
        'routes_enhanced': summary_beta['routes_enhanced'],
        'budget_utilization': summary_beta['budget_utilization_pct']
    })

sensitivity_df = pd.DataFrame(sensitivity_results)

print("\n" + "="*80)
print("SENSITIVITY RESULTS")
print("="*80)
print(sensitivity_df)

# Interpretation
print("\n📊 INTERPRETATION:")
print(f"  β=0.5 (low penalty): {sensitivity_df[sensitivity_df['beta']==0.5]['services_added'].values[0]} services")
print(f"  β=2.0 (high penalty): {sensitivity_df[sensitivity_df['beta']==2.0]['services_added'].values[0]} services")
print("\n  → Higher β prioritizes faster routes (stronger penalty on travel time)")
```

---

### IMPORTANTES (Documentación y Transparencia):

#### 5. **Documentar Parámetros en Celda Markdown**

**Añadir celda markdown antes del contrafactual**:

```markdown
## 🔬 Counterfactual Analysis: Enhanced Conventional Rail

### Metodología Estricta:

**Restricciones clave**:
1. **Topología fija**: Solo rutas que existían en 1990
2. **Velocidades limitadas**: Mejora 15% (convencional modernizado, NO AVE)
3. **Capacidad de infraestructura**: 12 servicios/día (vía única), 48 (vía doble)
4. **Presupuesto**: €3B/año (amortización 5% sobre €60B)

**Parámetros**:
- β = 1.5 (penalización temporal, igual que análisis principal)
- Mejora velocidad = 15% (Talgo convencional 1990 vs modernizado)
- Top rutas = 100 (por importancia demográfica)
- Distribución temporal = uniforme (minimiza esperas promedio)

**Referencias**:
- Ver `COUNTERFACTUAL_METHODOLOGY.md` para detalles completos
- Ver `COUNTERFACTUAL_SUMMARY.md` para interpretación
```

---

#### 6. **Tabla Comparativa Mejorada**

**En TableGenerator**, añadir:

```python
def table_6_counterfactual_comparison_schemes(self) -> str:
    """
    Table 6: Counterfactual vs Actual (All Temporal Schemes)
    """
    print("\nGenerating Table 6: Counterfactual Comparison (All Schemes)...")
    
    # Esta tabla compara across schemes
    data = []
    
    for scheme in ['uniform', 'stylized_demand', 'business_hours']:
        # Extract from comparison data for this scheme
        ...
    
    # Genera tabla LaTeX mostrando:
    # - Eficiencia por esquema
    # - Equidad (Gini) por esquema
    # - % estaciones mejoradas por esquema
    # - Robustez de conclusiones
```

---

### OPCIONALES (Análisis Adicional):

#### 7. **Función de Bienestar Social**

Implementar análisis con aversión a desigualdad (ε):

```python
def social_welfare_comparison(accessibility_matrix, population, epsilon_values=[0, 0.5, 1.0, 1.5, 2.0]):
    """
    Calculate social welfare with inequality aversion.
    
    W(ε) = [Σ_i p_i × A_i^(1-ε)]^(1/(1-ε))
    
    Where:
    - ε=0: pure efficiency (utilitarian)
    - ε=1: balanced
    - ε=2: high inequality aversion
    """
    results = {}
    
    for epsilon in epsilon_values:
        if epsilon == 1.0:
            # Log case
            welfare = np.exp(np.mean(np.log(accessibility_matrix + 1)))
        else:
            welfare = np.sum(
                population * (accessibility_matrix ** (1 - epsilon))
            ) ** (1 / (1 - epsilon))
        
        results[epsilon] = welfare
    
    return results
```

---

#### 8. **Visualización de Asignación**

Mapa mostrando qué rutas recibieron mejoras:

```python
# Mapa de rutas mejoradas
fig, ax = plt.subplots(figsize=(15, 10))

# Base map
gpd_base.plot(ax=ax, color='lightgray', edgecolor='white')

# Plot routes
for idx, row in routes_cf[routes_cf['additional_services'] > 0].iterrows():
    origin_coords = stations.iloc[row['origin']][['Longitude', 'Latitude']].values
    dest_coords = stations.iloc[row['dest']][['Longitude', 'Latitude']].values
    
    # Thickness proportional to additional services
    linewidth = 1 + (row['additional_services'] / 10)
    
    # Color by service type
    color = {'Express': 'red', 'Regional': 'orange', 'Slow': 'blue'}[row['service_type']]
    
    ax.plot([origin_coords[0], dest_coords[0]], 
            [origin_coords[1], dest_coords[1]],
            color=color, linewidth=linewidth, alpha=0.6)

plt.title('Counterfactual: Enhanced Routes')
plt.savefig(CONFIG.output_dir / 'Figure_Counterfactual_Routes.pdf')
```

---

## ✅ Solución Recomendada: Usar CounterfactualBuilder

### PASO 1: Modificar Celda 40 (Clase CounterfactualOptimizer)

**OPCIÓN A - Eliminar y Usar Módulo** (Recomendada):

```python
# Eliminar toda la clase CounterfactualOptimizer
# En su lugar, solo imports:

from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig

print("✓ Using CounterfactualBuilder from src/analysis/counterfactual_builder.py")
print("  This implementation includes all methodological improvements:")
print("    - β parameter in objective function")
print("    - Track capacity constraints")
print("    - Service classification (Express/Regional/Slow)")
print("    - Configurable top N routes")
print("    - Enhanced summary reporting")
```

**OPCIÓN B - Actualizar CounterfactualOptimizer** (Más trabajo):

Copiar toda la lógica de `CounterfactualBuilder` a `CounterfactualOptimizer`.

---

### PASO 2: Modificar Celda 42 (Uso del Contrafactual)

**Reemplazar**:
```python
cf_optimizer = CounterfactualOptimizer(...)
cf_result = cf_optimizer.optimize_conventional_frequencies()
```

**Con**:
```python
# Configuración contrafactual
cf_config = CounterfactualConfig(
    hsr_investment_billion_eur=60.0,
    annual_amortization_rate=0.05,
    beta=CONFIG.distance_decay_beta,  # Consistente con análisis principal
    n_priority_routes=100,
    travel_time_improvement_factor=0.85,
    speed_express_threshold=75.0,
    speed_regional_threshold=55.0
)

# Construir contrafactual
cf_builder = CounterfactualBuilder(
    schedule_1990=loader.schedules[1990],
    stations=loader.stations,
    distances_km=loader.distance_matrix,
    config=cf_config
)

# Ejecutar pipeline completo
schedule_cf, routes_cf, summary_cf = cf_builder.build_counterfactual()

# Guardar resumen
analysis_results['counterfactual_summary'] = summary_cf
analysis_results['counterfactual_routes'] = routes_cf
```

---

### PASO 3: Construir Red Temporal y Calcular con Esquemas

```python
# Construir red temporal contrafactual
print("\nBuilding counterfactual temporal network...")
network_cf = builder.build_network(
    schedule_cf,
    include_waiting=True,
    include_road=True,
    road_distance_matrix=loader.distance_matrix
)

# Análisis con NetworkAnalyzer (incluye los 3 esquemas)
analyzer_cf = NetworkAnalyzer(
    networks={'Counterfactual': network_cf, 2017: network_2017_multi},
    stations=loader.stations,
    schedules={'Counterfactual': schedule_cf, 2017: loader.schedules[2017]},
    distance_matrix=loader.distance_matrix,
    config=CONFIG,
    temporal_calc=temporal_calc
)

# Calcular métricas con los 3 esquemas
metrics_cf = analyzer_cf.analyze_all_metrics()
analysis_results['metrics_counterfactual'] = metrics_cf
```

---

### PASO 4: Comparación Robusta Multi-Esquema

```python
# Comparar Actual vs Counterfactual con los 3 esquemas
comparison_schemes = []

for scheme in ['uniform', 'stylized_demand', 'business_hours']:
    # Actual 2017
    actual_data = metrics_cf[
        (metrics_cf['Year'] == 2017) &
        (metrics_cf['Scheme'] == scheme) &
        (metrics_cf['Metric'] == 'Mean_Accessibility_Min')
    ]
    
    # Counterfactual
    cf_data = metrics_cf[
        (metrics_cf['Year'] == 'Counterfactual') &
        (metrics_cf['Scheme'] == scheme) &
        (metrics_cf['Metric'] == 'Mean_Accessibility_Min')
    ]
    
    comparison_schemes.append({
        'Scheme': scheme,
        'Actual_2017': actual_data['Value'].values[0],
        'Counterfactual': cf_data['Value'].values[0],
        'Difference': cf_data['Value'].values[0] - actual_data['Value'].values[0],
        'Relative': cf_data['Value'].values[0] / actual_data['Value'].values[0]
    })

cf_comparison_df = pd.DataFrame(comparison_schemes)
analysis_results['cf_comparison'] = cf_comparison_df
```

---

## 📊 Mejoras Adicionales (Avanzadas)

### 1. **Análisis de Sensibilidad Parámetros**

Test de robustez a supuestos clave:

| Parámetro | Baseline | Sensitivity Range | Propósito |
|-----------|----------|-------------------|-----------|
| `beta` | 1.5 | [0.5, 1.0, 1.5, 2.0] | Penalización temporal |
| `travel_time_improvement_factor` | 0.85 | [0.80, 0.85, 0.90] | Mejora de velocidad |
| `n_priority_routes` | 100 | [50, 100, 200] | Alcance optimización |
| `speed_express_threshold` | 75 km/h | [65, 75, 85] | Clasificación servicios |

---

### 2. **Análisis por Corredor**

Identificar qué corredores se benefician más:

```python
# Top 10 rutas con más servicios adicionales
top_routes = routes_cf.nlargest(10, 'additional_services')

print("\nTop 10 Enhanced Routes:")
for idx, row in top_routes.iterrows():
    origin_name = stations.iloc[row['origin']]['name']
    dest_name = stations.iloc[row['dest']]['name']
    
    print(f"  {origin_name} → {dest_name}:")
    print(f"    Services: {row['current_freq']} → {row['current_freq'] + row['additional_services']}")
    print(f"    Type: {row['service_type']}")
    print(f"    Distance: {row['distance_km']:.0f} km")
```

---

### 3. **Función de Bienestar con Aversión a Desigualdad**

Implementar análisis del documento (PASO 7, líneas 170-181):

```python
def social_welfare_comparison(A_matrix, population, epsilon_values):
    """
    W(ε) = [Σ_i p_i × A_i^(1-ε)]^(1/(1-ε))
    
    ε = 0: pure efficiency
    ε = 2: high inequality aversion
    """
    # Implementation as described in methodology
```

---

## 🎯 Prioridades de Implementación

### ALTA PRIORIDAD (Rigor Metodológico):

1. ✅ **Reemplazar CounterfactualOptimizer con CounterfactualBuilder**
   - **Tiempo**: 15 minutos
   - **Impacto**: Todas las mejoras metodológicas
   - **Crítico**: SÍ (revisores lo notarán)

2. ✅ **Calcular contrafactual con 3 esquemas temporales**
   - **Tiempo**: 10 minutos
   - **Impacto**: Consistencia metodológica
   - **Crítico**: SÍ (debe ser consistente)

3. ✅ **Comparación multi-esquema**
   - **Tiempo**: 10 minutos
   - **Impacto**: Robustez de conclusiones
   - **Crítico**: SÍ (muestra que conclusiones son robustas)

---

### MEDIA PRIORIDAD (Análisis Adicional):

4. ⭐ **Análisis de sensibilidad β**
   - **Tiempo**: 20 minutos
   - **Impacto**: Demuestra robustez a supuestos
   - **Crítico**: No, pero muy valioso

5. ⭐ **Análisis por corredor**
   - **Tiempo**: 15 minutos
   - **Impacto**: Insights específicos
   - **Crítico**: No, pero informativo

---

### BAJA PRIORIDAD (Nice to Have):

6. 📊 **Función de bienestar social**
   - **Tiempo**: 30 minutos
   - **Impacto**: Trade-off eficiencia-equidad
   - **Crítico**: No (opcional para paper)

7. 📊 **Visualizaciones adicionales**
   - **Tiempo**: 20 minutos
   - **Impacto**: Figuras para paper/presentaciones
   - **Crítico**: No (puedes hacer después)

---

## 📝 Plan de Acción Recomendado

### Fase 1: AHORA (30-40 min)

1. Reemplazar `CounterfactualOptimizer` con `CounterfactualBuilder`
2. Calcular red contrafactual con 3 esquemas
3. Comparación multi-esquema

**Resultado**: Análisis contrafactual riguroso y consistente

---

### Fase 2: Después (40-60 min) 

4. Análisis de sensibilidad β
5. Análisis por corredor
6. Actualizar tablas/figuras del paper

**Resultado**: Análisis completo para publicación

---

### Fase 3: Opcional

7. Función de bienestar social
8. Visualizaciones adicionales
9. Análisis de sensibilidad multi-paramétrica

---

## ✅ Documentación Disponible

Los 3 documentos MD están **perfectamente alineados**:

1. `COUNTERFACTUAL_SUMMARY.md` - Explicación conceptual ✅
2. `COUNTERFACTUAL_METHODOLOGY.md` - Detalles técnicos (7 pasos) ✅
3. `COUNTERFACTUAL_IMPLEMENTATION_IMPROVEMENTS.md` - Cambios en código ✅

**Problema**: El código del módulo `src/analysis/counterfactual_builder.py` implementa TODO, pero el **notebook NO lo está usando**.

---

## 🚀 ACCIÓN INMEDIATA

¿Quieres que implemente las mejoras de **ALTA PRIORIDAD** (1-3) ahora?

Son solo 3 cambios y en 30 minutos tendrás un análisis contrafactual completamente riguroso y consistente con los 3 esquemas temporales.

**¿Procedo con la implementación?**

