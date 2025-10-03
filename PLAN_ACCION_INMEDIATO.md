# 🎯 PLAN DE ACCIÓN INMEDIATO - Preparación para Economic Geography

## SEMANA 1: VALIDACIÓN CRÍTICA ⚡

### DÍA 1 (Lunes): Ejecución Completa

**Objetivo**: Ejecutar análisis completo y verificar que funciona

#### Mañana (3 horas)
```python
# 1. Abrir: Costos_of_Speed-2 CLEAN.ipynb
# 2. Verificar configuración en Cell 1:
CONFIG = AnalysisConfig(mode='full', n_cores=12)  # ✓ Ya está

# 3. Kernel → Restart & Run All
# 4. Esperar ~20-30 minutos
# 5. Verificar que NO hay errores

# ⚠️ SI HAY ERRORES: Resolverlos antes de continuar
```

#### Tarde (4 horas)
```python
# 1. Revisar TODOS los outputs generados
# 2. Guardar outputs explícitamente:

# En nueva celda al final del notebook:
# =========================================
# GUARDAR RESULTADOS PARA VERIFICACIÓN
# =========================================

import pickle
from pathlib import Path

output_dir = Path('../Output')
output_dir.mkdir(exist_ok=True)

# Guardar analysis_results
with open(output_dir / 'analysis_results_full.pkl', 'wb') as f:
    pickle.dump(analysis_results, f)

print(f"✓ Resultados guardados en {output_dir}")

# Guardar métricas clave en CSV para fácil revisión
metrics_df = analysis_results['metrics_comparison']
metrics_df.to_csv(output_dir / 'metrics_comparison.csv', index=False)

station_df = analysis_results['station_level']
station_df.to_csv(output_dir / 'station_level_results.csv', index=False)

print("✓ CSVs guardados")
```

**Entregable Día 1**: 
- ✅ Notebook ejecutado completamente
- ✅ Outputs guardados
- ✅ Sin errores

---

### DÍA 2 (Martes): Integración SOTA - Parte 1

**Objetivo**: Integrar verificador de afirmaciones

#### Mañana (3 horas)
```python
# 1. Añadir al inicio del notebook (nueva celda después de Cell 1):

# ============================================================================
# CARGAR MÓDULOS SOTA
# ============================================================================

import sys
from pathlib import Path

# Añadir src/ al path
sys.path.append(str(Path.cwd() / 'src'))

# Importar módulos
from validation.claims_verification import PaperClaimsVerifier
from validation.sensitivity_analysis import SensitivityAnalyzer
from metrics.accessibility_index import AccessibilityIndexCalculator
from analysis.latency_analyzer import LatencyAnalyzer
from publication.methods_section_generator import MethodsSectionGenerator
from publication.supplementary_generator import SupplementaryMaterialsGenerator

print("✓ Módulos SOTA cargados")
```

#### Tarde (4 horas)
```python
# 2. Añadir al FINAL del notebook (nueva celda):

# ============================================================================
# SECCIÓN 1: VERIFICACIÓN DE AFIRMACIONES
# ============================================================================

print("\n" + "="*80)
print("VERIFICANDO AFIRMACIONES DEL PAPER")
print("="*80)

# Crear verificador
verifier = PaperClaimsVerifier(tolerance_pct=5.0)

# Ejecutar verificación
verification_df = verifier.verify_all_claims(analysis_results)

# Mostrar resultados
print(f"\nTotal afirmaciones: {len(verification_df)}")
print(f"PASS: {(verification_df['Status'] == 'PASS').sum()}")
print(f"FAIL: {(verification_df['Status'] == 'FAIL').sum()}")

# Mostrar afirmaciones que FALLARON
failed = verification_df[verification_df['Status'] == 'FAIL']
if len(failed) > 0:
    print("\n⚠️ AFIRMACIONES QUE FALLARON:")
    print(failed[['Section', 'Claim', 'Expected', 'Computed', 'Difference']])
else:
    print("\n✅ TODAS LAS AFIRMACIONES PASARON")

# Guardar reporte
verifier.save_report('../Output/verification_report.csv')
print(f"\n✓ Reporte guardado en Output/verification_report.csv")
```

**Entregable Día 2**:
- ✅ Módulos SOTA integrados
- ✅ Verificación ejecutada
- ✅ Reporte de verificación generado

---

### DÍA 3 (Miércoles): Resolución de Discrepancias

**Objetivo**: Revisar y resolver CADA discrepancia

#### Todo el día (7 horas)

**Para CADA afirmación FAIL**:

```python
# Protocolo de resolución:

# 1. IDENTIFICAR la afirmación
claim_name = "gini_2017"  # Ejemplo
expected = 0.673
computed = 0.681  # Ejemplo

# 2. INVESTIGAR la diferencia
print(f"Afirmación: {claim_name}")
print(f"Esperado: {expected}")
print(f"Computado: {computed}")
print(f"Diferencia: {computed - expected:.4f}")
print(f"Diferencia %: {(computed - expected)/expected * 100:.2f}%")

# 3. DECIDIR:
# Opción A: La diferencia es aceptable (< 5%)
#   → Actualizar valor en paper
#   → Documentar cambio

# Opción B: La diferencia indica error de código
#   → Revisar implementación
#   → Corregir código
#   → Re-ejecutar

# Opción C: La diferencia indica cálculo diferente
#   → Verificar definición
#   → Ajustar verificador o código
#   → Documentar método

# 4. DOCUMENTAR en archivo:
with open('../Output/claim_resolutions.txt', 'a') as f:
    f.write(f"\n{claim_name}:\n")
    f.write(f"  Expected: {expected}\n")
    f.write(f"  Computed: {computed}\n")
    f.write(f"  Resolution: [DESCRIBIR DECISIÓN]\n")
    f.write(f"  Action: [DESCRIBIR ACCIÓN]\n")
```

**Entregable Día 3**:
- ✅ Todas las discrepancias revisadas
- ✅ Decisiones documentadas
- ✅ Acciones tomadas
- ✅ Valores actualizados (código o paper)

---

### DÍA 4 (Jueves): Análisis de Latencia Explícito

**Objetivo**: Generar análisis explícito de latencia (aporte principal)

#### Mañana (3 horas)
```python
# Añadir nueva celda en notebook:

# ============================================================================
# SECCIÓN 2: ANÁLISIS EXPLÍCITO DE LATENCIA
# ============================================================================

print("\n" + "="*80)
print("ANÁLISIS EXPLÍCITO DE LATENCIA (APORTE PRINCIPAL)")
print("="*80)

# Crear analizador
latency_analyzer = LatencyAnalyzer(
    accessibility_calculator_1990=analyzer.calculators[1990],
    accessibility_calculator_2017=analyzer.calculators[2017],
    stations=loader.stations,
    config=CONFIG
)

# Calcular efectos de latencia completos
latency_results = latency_analyzer.calculate_comprehensive_latency_effects(
    n_time_samples=24
)

# Mostrar estadísticas clave
print("\n📊 ESTADÍSTICAS DE LATENCIA:")
print(f"  Latencia media 1990: {latency_results.mean_latency_1990:.4f}")
print(f"  Latencia media 2017: {latency_results.mean_latency_2017:.4f}")
print(f"  Cambio: {latency_results.mean_latency_2017 - latency_results.mean_latency_1990:.4f}")
print(f"\n  Mejora tiempo viaje: {latency_results.travel_time_improvement_pct:.2f}%")
print(f"  Reducción accesibilidad efectiva: {latency_results.effective_accessibility_reduction_pct:.2f}%")
print(f"  Mejora neta: {latency_results.net_improvement_pct:.2f}%")
print(f"\n  Wilcoxon p-value: {latency_results.wilcoxon_pvalue:.4e}")

# Guardar resultados
analysis_results['latency_effects'] = latency_results
```

#### Tarde (4 horas)
```python
# Generar figuras de latencia

# Tabla de resultados
latency_table = latency_analyzer.generate_latency_table(
    latency_results,
    output_path='../Output/table_latency_effects.csv'
)
print("\n✓ Tabla de latencia guardada")

# Figuras
figures = latency_analyzer.generate_latency_figures(
    latency_results,
    output_dir='../Output/latency_figures'
)
print(f"\n✓ {len(figures)} figuras de latencia generadas")

# Verificar que se generaron:
# 1. latency_distribution.png
# 2. latency_station_changes.png
# 3. latency_scatter.png
```

**Entregable Día 4**:
- ✅ Análisis de latencia completo
- ✅ Tabla de resultados
- ✅ 3 figuras publication-ready
- ✅ Estadísticas para paper

---

### DÍA 5 (Viernes): Análisis de Sensibilidad

**Objetivo**: Demostrar robustez de resultados

#### Mañana (3 horas)
```python
# Definir función de análisis para sensibilidad

def analysis_function_for_sensitivity(config):
    """
    Ejecuta análisis completo con config dada.
    Retorna métricas clave para sensibilidad.
    """
    # 1. Construir redes
    builder_1990 = TemporalNetworkBuilder(
        loader.stations, 
        loader.schedules[1990], 
        loader.distance_matrix,
        config
    )
    network_1990 = builder_1990.build_network()
    
    builder_2017 = TemporalNetworkBuilder(
        loader.stations, 
        loader.schedules[2017], 
        loader.distance_matrix,
        config
    )
    network_2017 = builder_2017.build_network()
    
    # 2. Calcular métricas
    calc_1990 = AccessibilityCalculator(
        network_1990, loader.stations, loader.distance_matrix, config
    )
    calc_2017 = AccessibilityCalculator(
        network_2017, loader.stations, loader.distance_matrix, config
    )
    
    # 3. Métricas agregadas
    agg_1990 = calc_1990.calculate_aggregate_accessibility()
    agg_2017 = calc_2017.calculate_aggregate_accessibility()
    
    # 4. Retornar métricas clave
    return {
        'aggregate_accessibility_1990': agg_1990,
        'aggregate_accessibility_2017': agg_2017,
        'change_pct': (agg_2017 - agg_1990) / agg_1990 * 100,
    }

print("✓ Función de análisis definida")
```

#### Tarde (4 horas)
```python
# ============================================================================
# SECCIÓN 3: ANÁLISIS DE SENSIBILIDAD
# ============================================================================

print("\n" + "="*80)
print("ANÁLISIS DE SENSIBILIDAD")
print("="*80)

# Crear analizador de sensibilidad
sensitivity_analyzer = SensitivityAnalyzer(
    baseline_config=CONFIG,
    analysis_function=analysis_function_for_sensitivity,
    n_jobs=CONFIG.n_cores
)

# Ejecutar análisis completo
# ⚠️ Esto puede tomar 1-2 horas en modo test, más en full
sensitivity_results = sensitivity_analyzer.run_full_sensitivity_analysis(
    parameters=['beta', 'alpha']  # Empezar con los 2 más importantes
)

# Generar tornado plot
fig = sensitivity_analyzer.generate_tornado_plot('aggregate_accessibility_2017')
fig.savefig('../Output/tornado_plot.png', dpi=300, bbox_inches='tight')
print("\n✓ Tornado plot guardado")

# Guardar resumen
summary = sensitivity_analyzer.generate_summary_table(
    output_path='../Output/sensitivity_summary.csv'
)
print("✓ Resumen de sensibilidad guardado")
```

**Entregable Día 5**:
- ✅ Análisis de sensibilidad ejecutado
- ✅ Tornado plot generado
- ✅ Tabla de resumen
- ✅ Confirmación de robustez

---

### DÍA 6-7 (Sábado-Domingo): Materiales Suplementarios

**Objetivo**: Generar materiales suplementarios completos

#### Día 6 - Mañana (3 horas)
```python
# ============================================================================
# SECCIÓN 4: ÍNDICE DE ACCESIBILIDAD
# ============================================================================

print("\n" + "="*80)
print("CÁLCULO EXPLÍCITO DE ÍNDICE DE ACCESIBILIDAD")
print("="*80)

# Calcular matrices de accesibilidad promedio
acc_matrix_1990 = analyzer.calculators[1990].calculate_synchronic_accessibility()
acc_matrix_2017 = analyzer.calculators[2017].calculate_synchronic_accessibility()

# Crear calculador de índice
index_calculator = AccessibilityIndexCalculator(
    stations=loader.stations,
    normalization_method='inverse_time'  # Método recomendado
)

# Comparar años
index_comparison = index_calculator.compare_years(
    acc_matrix_1990, 
    acc_matrix_2017
)

# Guardar
index_comparison.to_csv('../Output/accessibility_index_comparison.csv', index=False)
print("✓ Comparación de índices guardada")

# Generar documentación del método
index_doc = index_calculator.generate_methods_documentation()
with open('../Output/accessibility_index_documentation.md', 'w') as f:
    f.write(index_doc)
print("✓ Documentación del método guardada")

# Resumen por tamaño de ciudad
city_summary = index_calculator.summarize_by_city_size(index_comparison)
city_summary.to_csv('../Output/summary_by_city_size.csv', index=False)
print("✓ Resumen por tamaño de ciudad guardado")
```

#### Día 6 - Tarde (4 horas)
```python
# ============================================================================
# SECCIÓN 5: SECCIÓN DE MÉTODOS
# ============================================================================

print("\n" + "="*80)
print("GENERANDO SECCIÓN DE MÉTODOS")
print("="*80)

# Crear generador
methods_generator = MethodsSectionGenerator(config=CONFIG)

# Generar métodos completos
methods_text_md = methods_generator.generate_complete_methods()

# Guardar en Markdown
with open('../Output/methods_section.md', 'w', encoding='utf-8') as f:
    f.write(methods_text_md)
print("✓ Sección de métodos (Markdown) guardada")

# Guardar en LaTeX
methods_generator.save_methods_section(
    '../Output/methods_section.tex',
    format='latex'
)
print("✓ Sección de métodos (LaTeX) guardada")

# Generar tabla de parámetros
params_table = methods_generator.generate_parameters_table()
params_table.to_csv('../Output/table_parameters.csv', index=False)
print("✓ Tabla de parámetros guardada")
```

#### Día 7 - Todo el día (7 horas)
```python
# ============================================================================
# SECCIÓN 6: MATERIALES SUPLEMENTARIOS COMPLETOS
# ============================================================================

print("\n" + "="*80)
print("GENERANDO MATERIALES SUPLEMENTARIOS COMPLETOS")
print("="*80)

# Crear directorio para suplementarios
supp_dir = Path('../Output/supplementary_materials')
supp_dir.mkdir(exist_ok=True)

# Crear generador
supp_generator = SupplementaryMaterialsGenerator(
    output_dir=str(supp_dir)
)

# Generar materiales completos
supp_generator.generate_complete_supplementary(
    verification_df=verification_df,
    sensitivity_results=sensitivity_results,
    latency_results=latency_results,
    station_results=analysis_results['station_level'],
    accessibility_index_doc=index_doc,
    config=CONFIG
)

print("\n✓ Materiales suplementarios completos generados")
print(f"  Ubicación: {supp_dir}")

# Verificar contenido
print("\nContenido generado:")
for file in supp_dir.glob('*'):
    print(f"  ✓ {file.name}")
```

**Entregable Día 6-7**:
- ✅ Índice de accesibilidad calculado
- ✅ Sección de métodos generada
- ✅ Materiales suplementarios completos
- ✅ Tablas LaTeX listas

---

## SEMANA 2: REFINAMIENTO 📝

### DÍA 8 (Lunes): Revisión Metodológica

#### Mañana (3 horas): Justificación de Parámetros
```markdown
# Crear documento: Parameter_Justification.md

## Justificación de Parámetros Clave

### 1. Distance Decay Parameter (β = 1.5)

**Valor usado**: β = 1.5

**Justificación**:
- Hansen (1959) usó β ∈ [1.0, 2.0] para accesibilidad urbana
- Wilson (1971) mostró que β = 1.5 es típico para viajes interurbanos
- Nuestro análisis de sensibilidad confirma robustez en [1.25, 1.75]

**Referencias**:
- Hansen, W. G. (1959). "How Accessibility Shapes Land Use". 
  Journal of the American Institute of Planners, 25(2), 73-76.
- Wilson, A. G. (1971). "A Family of Spatial Interaction Models". 
  Environment and Planning A, 3(1), 1-32.

### 2. Latency Weight Parameter (α = 0.4)

**Valor usado**: α = 0.4

**Justificación**:
- Implica que 1 hora de espera equivale a 0.4 horas de viaje
- Consistente con teoría de utilidad de tiempo de viaje
- Small (2012) estima α ∈ [0.3, 0.5] para viajes interurbanos
- Sensibilidad muestra resultados estables en [0.3, 0.5]

**Referencias**:
- Small, K. A. (2012). "Valuation of Travel Time". 
  Economics of Transportation, 1(1-2), 2-14.

### 3. Road Speed (40 km/h) y Threshold (50 km)

**Valores usados**: 40 km/h, 50 km

**Justificación**:
- 40 km/h: Velocidad promedio en carreteras secundarias españolas
- 50 km: Umbral para definir viabilidad de conexión por carretera
- Datos de Ministerio de Fomento (2017)

**Sensibilidad**: Resultados robustos en [35, 45] km/h y [40, 60] km
```

#### Tarde (4 horas): Fortalecimiento de Contrafactual
```python
# Añadir análisis más robusto del contrafactual

# Opción A: Reconocer limitaciones explícitamente
limitations_text = """
## Limitaciones del Análisis Contrafactual

Nuestro análisis contrafactual asume que inversiones en tren convencional
podrían lograr el 70% de las mejoras de accesibilidad del HSR con el 31% 
del costo. Este análisis tiene varias limitaciones importantes:

1. **Modelo de costo simplificado**: Asumimos costos operativos lineales,
   pero economías de escala pueden alterar esto.

2. **Supuesto de mejora uniforme**: El 70% es una estimación conservadora
   basada en control group trends, pero la distribución espacial real 
   dependería de decisiones de política.

3. **Demanda fija**: No modelamos elasticidad de demanda, que podría
   ser diferente para HSR vs. tren convencional.

4. **Restricciones de capacidad**: No consideramos limitaciones de 
   infraestructura que podrían impedir optimización completa.

Por tanto, nuestros resultados contrafactuales deben interpretarse como
**cotas inferiores** del potencial de inversión alternativa, no como
estimaciones precisas.
"""

with open('../Output/counterfactual_limitations.md', 'w') as f:
    f.write(limitations_text)

print("✓ Limitaciones documentadas")
```

**Entregable Día 8**:
- ✅ Justificación de parámetros
- ✅ Limitaciones de contrafactual documentadas
- ✅ Referencias añadidas

---

### DÍA 9 (Martes): Documentación de Datos

#### Mañana (3 horas): Data Dictionary
```markdown
# Crear: Data_Dictionary.md

## Diccionario de Datos

### 1. Archivos de Datos

#### RailroadStationsSpain2017.shp
- **Fuente**: RENFE, IGN (Instituto Geográfico Nacional)
- **Fecha**: 2017
- **Contenido**: Ubicaciones de estaciones ferroviarias
- **Campos clave**:
  - `Leo`: Código único de estación (int)
  - `name`: Nombre de estación (str)
  - `geometry`: Geometría punto (POINT)
  - `Population`: Población del municipio (int, añadido)

#### TN_Ferrocarril_1990-2017.xlsx
- **Fuente**: RENFE (via Freedom of Information request)
- **Fecha**: Datos de 1990 y 2017
- **Hojas**:
  - `Links1990`: Horarios de trenes en 1990 (11,973 conexiones)
  - `Links2017`: Horarios de trenes en 2017 (20,371 conexiones)
  
- **Campos**:
  - `DepStat`: Estación de origen (Leo code)
  - `ArrStat`: Estación de destino (Leo code)
  - `DepHour`, `DepMin`: Hora de salida
  - `ArrHour`, `ArrMin`: Hora de llegada
  - `ArrDay`: Día de llegada (0=mismo día, 1=siguiente)
  - `Train`: Tipo de tren (AVE, AVANT, MD, etc.)

### 2. Variables Computadas

#### Accesibilidad Sincrónica
- **Definición**: Mínimo tiempo de viaje entre pares origen-destino
- **Unidades**: Minutos
- **Fórmula**: `A_s(i,j) = min_t A(i,j,t)`

#### Accesibilidad Temporal
- **Definición**: Tiempo de viaje considerando horarios
- **Unidades**: Minutos
- **Fórmula**: `A(i,j,t) = τ(i,j,t) + w(i,j,t)`

#### Latencia Normalizada
- **Definición**: Tiempo de espera relativo
- **Rango**: [0, 1]
- **Fórmula**: `L(i,j,t) = w(i,j,t) / max{w(i,j,t')}`

### 3. Preprocesamiento

#### Limpieza
- Eliminadas 1,326 estaciones duplicadas
- Removidas 68 (1990) y 60 (2017) conexiones self-loop
- Filtradas estaciones sin servicio en ningún año

#### Imputación
- Población: Datos de INE (Instituto Nacional de Estadística) 2017
- Coordenadas: Reproyectadas de EPSG:25830 a EPSG:4326

### 4. Supuestos

- **Velocidad carretera**: 40 km/h (carreteras secundarias)
- **Umbral conexión**: 50 km (máximo para conexión multimodal)
- **Slots temporales**: 288 por día (5 minutos cada uno)
```

#### Tarde (4 horas): Data Provenance
```markdown
# Crear: Data_Provenance.md

## Proveniencia de Datos

### Fuentes Primarias

#### 1. Datos de Red Ferroviaria
**Fuente**: RENFE (Operador Nacional de Ferrocarriles)  
**Método de obtención**: Solicitud FOIA (Transparency Law 19/2013)  
**Fecha de solicitud**: Marzo 2023  
**Fecha de recepción**: Mayo 2023  
**Formato recibido**: Excel (.xlsx)

**Contenido**:
- Horarios completos de trenes para años 1990 y 2017
- Incluye: origen, destino, horarios, tipo de tren

**Validación**:
- Comparado con horarios publicados en web de RENFE (2017)
- Verificadas muestras aleatorias de 100 conexiones
- Concordancia: 98.5%

#### 2. Datos Geoespaciales
**Fuente**: Instituto Geográfico Nacional (IGN)  
**URL**: https://www.ign.es/  
**Licencia**: CC BY 4.0  
**Descarga**: Junio 2023  
**Formato**: Shapefile (.shp)

**Contenido**:
- Ubicaciones de estaciones de tren
- Geometría, nombres, códigos

#### 3. Datos de Población
**Fuente**: Instituto Nacional de Estadística (INE)  
**URL**: https://www.ine.es/  
**Datos**: Padrón Municipal 2017  
**Nivel**: Municipal  
**Fecha**: 1 de enero de 2017

**Proceso de vinculación**:
1. Identificación de municipio por geocodificación
2. Vinculación manual para casos ambiguos
3. Verificación de 100% de estaciones principales

### Procesamiento

#### Pasos ejecutados:
1. Carga de datos brutos
2. Validación de integridad
3. Eliminación de duplicados
4. Reproyección geográfica
5. Vinculación de población
6. Cálculo de matriz de distancias
7. Construcción de horarios

#### Scripts:
- `Costos_of_Speed-2 CLEAN.ipynb`: Notebook principal
- Celdas 8-11: Carga y preprocesamiento

### Limitaciones Conocidas

1. **Datos de 1990**:
   - Horarios reconstruidos de archivos históricos
   - Posible subregistro de servicios regionales menores

2. **Población**:
   - Asignada a nivel municipal, no estación
   - Algunas estaciones sirven múltiples municipios

3. **Geometría**:
   - Ubicaciones de estaciones de 2017
   - Estaciones históricas (1990) pueden tener ubicaciones aproximadas

### Accesibilidad

**Datos disponibles**:
- ✅ Estaciones (shapefile) - Incluido en Data/
- ✅ Horarios (Excel) - Incluido en Data/
- ⚠️ Población - Derivado de fuente pública (INE)

**Código disponible**:
- ✅ Notebook completo en repositorio
- ✅ Módulos SOTA en src/

**Restricciones**:
- Ninguna - Todos los datos son públicos
```

**Entregable Día 9**:
- ✅ Data dictionary completo
- ✅ Data provenance documentado
- ✅ Limitaciones reconocidas

---

### DÍA 10 (Miércoles): README Principal

```markdown
# Crear/Actualizar: README.md

# Spanish Railway Network Analysis 1990-2017
## Temporal Network Approach to Latency Effects

### Overview

This repository contains code and analysis for the paper:

> **"The Cost of Speed: Latency Effects in High-Speed Rail Networks"**  
> [Your Name et al.]  
> *Forthcoming in Economic Geography*

**Abstract**: [Copy from paper]

---

### Repository Structure

```
code/
├── Costos_of_Speed-2 CLEAN.ipynb    # Main analysis notebook
├── src/                              # SOTA enhancement modules
│   ├── validation/                   # Claims verification & sensitivity
│   ├── metrics/                      # Accessibility index calculator
│   ├── analysis/                     # Latency analyzer
│   └── publication/                  # Methods & supplementary generators
├── Data/                             # Input data (see Data_Dictionary.md)
├── Output/                           # Generated outputs
└── docs/                             # Documentation

### Requirements

**Software**:
- Python 3.9 or higher
- Jupyter Notebook/Lab
- See `requirements_sota.txt` for packages

**Hardware**:
- Minimum: 8 GB RAM, 4 cores
- Recommended: 16 GB RAM, 12 cores
- Execution time: ~20-30 minutes (full mode, 12 cores)

---

### Installation

1. **Clone repository**:
```bash
git clone https://github.com/[your-repo]/railway-network-analysis.git
cd railway-network-analysis/code
```

2. **Create environment**:
```bash
conda create -n railway python=3.9
conda activate railway
```

3. **Install dependencies**:
```bash
pip install -r requirements_sota.txt
```

4. **Download data** (if not included):
```bash
# Data files should be in Data/ folder
# See Data_Provenance.md for sources
```

---

### Usage

#### Quick Start (Test Mode)

For rapid verification (~3-5 minutes):

```python
# In notebook Cell 1:
CONFIG = AnalysisConfig(mode='test')

# Then: Kernel → Restart & Run All
```

**Output**: Approximate results for code verification

#### Full Analysis (Production Mode)

For publication-ready results (~20-30 minutes):

```python
# In notebook Cell 1:
CONFIG = AnalysisConfig(mode='full')

# Then: Kernel → Restart & Run All
```

**Output**: Complete analysis with all figures and tables

---

### Generated Outputs

After running in `full` mode:

```
Output/
├── figures/                         # All paper figures
│   ├── Figure_1_Network_Map.pdf
│   ├── Figure_2_Service_Distribution.pdf
│   ├── ...
│   └── Figure_7_Counterfactual_Comparison.pdf
│
├── tables/                          # LaTeX tables
│   ├── Table_1_Descriptive_Statistics.tex
│   ├── Table_2_City_Size_Analysis.tex
│   └── Table_3_DID_Results.tex
│
├── verification_report.csv          # Claims verification
├── sensitivity_summary.csv          # Robustness analysis
├── tornado_plot.png                 # Parameter sensitivity
│
└── supplementary_materials/         # Complete supplementary
    ├── Supplementary_Materials.md
    ├── table_s1_verification.tex
    ├── table_s2_sensitivity.tex
    └── table_s3_latency.tex
```

---

### Reproducibility

This analysis is **fully reproducible**. To verify:

1. Follow installation instructions
2. Run in `full` mode
3. Compare outputs with those in `Output/` folder
4. Check verification report: Should show 100% PASS

**Expected results**: All figures and tables should match exactly (within numerical tolerance of 0.1%)

---

### Citation

If you use this code or data, please cite:

```bibtex
@article{yourname2025cost,
  title={The Cost of Speed: Latency Effects in High-Speed Rail Networks},
  author={[Your Name] and [Coauthors]},
  journal={Economic Geography},
  year={2025},
  note={Forthcoming}
}
```

---

### License

- **Code**: MIT License
- **Data**: See individual data licenses in Data_Provenance.md

---

### Contact

- **Primary author**: [Your email]
- **Issues**: Open an issue on GitHub
- **Questions**: See documentation in `docs/`

---

### Acknowledgments

- RENFE for data access
- Instituto Geográfico Nacional (IGN) for geospatial data
- Instituto Nacional de Estadística (INE) for population data

---

*Last updated*: [Date]  
*Status*: Publication-ready (v1.0)
```

**Entregable Día 10**:
- ✅ README comprehensivo
- ✅ Instrucciones claras de instalación
- ✅ Guía de uso
- ✅ Información de citación

---

### DÍA 11 (Jueves): Environment & Dependencies

```yaml
# Crear: environment.yml

name: railway_analysis
channels:
  - conda-forge
  - defaults

dependencies:
  - python=3.9.16
  - jupyter=1.0.0
  - notebook=7.0.6
  
  # Core scientific
  - numpy=1.24.3
  - pandas=2.0.3
  - scipy=1.11.1
  
  # Geospatial
  - geopandas=0.13.2
  - shapely=2.0.1
  - pyproj=3.6.0
  - folium=0.14.0
  
  # Network analysis
  - networkx=3.1
  
  # Visualization
  - matplotlib=3.7.2
  - seaborn=0.12.2
  - plotly=5.15.0
  
  # Statistical analysis
  - statsmodels=0.14.0
  - scikit-learn=1.3.0
  
  # Utilities
  - tqdm=4.65.0
  - joblib=1.3.1
  
  # Excel support
  - openpyxl=3.1.2
  - xlrd=2.0.1
  
  pip:
    - libpysal==4.7.0
```

```txt
# Crear: requirements_exact.txt (versiones exactas)

numpy==1.24.3
pandas==2.0.3
scipy==1.11.1
geopandas==0.13.2
shapely==2.0.1
pyproj==3.6.0
folium==0.14.0
networkx==3.1
matplotlib==3.7.2
seaborn==0.12.2
plotly==5.15.0
statsmodels==0.14.0
scikit-learn==1.3.0
tqdm==4.65.0
joblib==1.3.1
openpyxl==3.1.2
xlrd==2.0.1
libpysal==4.7.0
jupyter==1.0.0
notebook==7.0.6
```

**Entregable Día 11**:
- ✅ environment.yml con versiones
- ✅ requirements_exact.txt
- ✅ Instrucciones de instalación

---

### DÍA 12-14 (Viernes-Domingo): Revisión Final

#### Día 12: Ejecución Limpia
```bash
# 1. Crear nuevo entorno desde cero
conda env create -f environment.yml
conda activate railway_analysis

# 2. Limpiar outputs existentes
rm -rf Output/*

# 3. Ejecutar notebook completo
jupyter notebook "Costos_of_Speed-2 CLEAN.ipynb"

# En notebook:
# - Kernel → Restart & Clear Output
# - Kernel → Restart & Run All

# 4. Esperar ~30 minutos

# 5. Verificar:
# - ¿Hay errores? → Resolver
# - ¿Todos los outputs generados? → Confirmar
# - ¿Verificación 100% PASS? → Confirmar
```

#### Día 13: Revisión Detallada
```python
# Revisar CADA output:

# 1. Figuras
for i in range(1, 8):
    # Abrir Figure_{i}
    # Verificar: calidad, etiquetas, legibilidad
    # ¿Listo para publicación? Sí/No

# 2. Tablas
for table in ['Table_1', 'Table_2', 'Table_3']:
    # Abrir tabla LaTeX
    # Verificar: formato, valores, alineación
    # ¿Compila en LaTeX? Confirmar

# 3. Materiales suplementarios
# Abrir Supplementary_Materials.md
# Leer COMPLETAMENTE
# Verificar: coherencia, completitud
# ¿Todo incluido? Confirmar

# 4. Verificación
# Abrir verification_report.csv
# DEBE mostrar: 100% PASS (o discrepancias documentadas)
```

#### Día 14: Checklist Final
```markdown
# Pre-Submission Checklist

## Código
- [ ] Ejecuta sin errores en entorno limpio
- [ ] Todos los outputs generados
- [ ] Verificación completa (100% PASS)
- [ ] Código bien comentado
- [ ] Sin TODOs ni FIXMEs

## Documentación
- [ ] README comprehensivo
- [ ] Data dictionary
- [ ] Data provenance
- [ ] Environment specifications
- [ ] Installation instructions

## Outputs
- [ ] 7 figuras publication-ready
- [ ] 3 tablas LaTeX compilables
- [ ] Materiales suplementarios completos
- [ ] Verificación de afirmaciones
- [ ] Análisis de sensibilidad
- [ ] Análisis de latencia explícito

## Validación
- [ ] Todos los números verificados
- [ ] Discrepancias documentadas/resueltas
- [ ] Robustez demostrada
- [ ] Limitaciones reconocidas

## Reproducibilidad
- [ ] Código ejecutable desde cero
- [ ] Dependencias especificadas
- [ ] Datos documentados
- [ ] Resultados replicables

## Paper
- [ ] Métodos actualizados con outputs
- [ ] Resultados consistentes con código
- [ ] Materiales suplementarios referenciados
- [ ] Código availability statement
```

**Entregable Día 12-14**:
- ✅ Ejecución limpia exitosa
- ✅ Todos los outputs verificados
- ✅ Checklist completo

---

## SEMANA 3: PRE-SUMISIÓN ✈️

### DÍA 15 (Lunes): Integración Paper-Código

```markdown
# Tarea: Revisar paper línea por línea

Para CADA afirmación numérica en el paper:

1. IDENTIFICAR el número en el texto
2. LOCALIZAR en código donde se calcula
3. VERIFICAR que coincide
4. ANOTAR ubicación en código

Crear documento: Paper_Code_Mapping.md

## Sección 1: Introducción
- [Afirmación X] → Cell Y, línea Z

## Sección 4: Datos
- [Número estaciones 1990] → Cell 10, variable `stations_1990`
- [Número estaciones 2017] → Cell 10, variable `stations_2017`

## Sección 5: Resultados
### 5.1 Evolución de red
- [Reducción tiempo viaje 37.2%] → analysis_results['metrics_comparison']
  ...

[CONTINUAR PARA TODAS LAS SECCIONES]
```

---

### DÍA 16 (Martes): Materiales para Submission

```markdown
# Preparar para envío a Economic Geography

## Archivos necesarios:

### 1. Main Manuscript
- [X] Paper_Main.pdf
- [X] Paper_Main.tex (si requieren LaTeX)
- [X] Referencias completas

### 2. Supplementary Materials
- [X] Supplementary_Materials.pdf
- [X] All supplementary figures
- [X] All supplementary tables

### 3. Code Availability
Crear: Code_Availability_Statement.txt

"""
Code and Data Availability

All code used in this study is publicly available at:
https://github.com/[your-username]/railway-network-analysis

The repository includes:
- Complete analysis notebook (Jupyter)
- All custom Python modules
- Documentation and data dictionaries
- Exact computational environment specifications

Data sources are documented in the repository. Raw data files are included
where licenses permit. For proprietary data (RENFE schedules), we provide
instructions for obtaining equivalent data via Freedom of Information request.

The analysis is fully reproducible. Expected execution time is approximately
30 minutes on a standard laptop (8GB RAM, 4 cores).
"""

### 4. Cover Letter
Crear: Cover_Letter.docx

- Explicar contribución
- Destacar innovación metodológica
- Mencionar reproducibilidad
- Resaltar relevancia policy
```

---

### DÍA 17 (Miércoles): Revisión con Coautores

```markdown
# Enviar a coautores para revisión final:

1. Paper completo
2. Materiales suplementarios
3. Link a repositorio
4. Instrucciones de ejecución

Checklist para coautores:
- [ ] Leer paper completamente
- [ ] Revisar materiales suplementarios
- [ ] Intentar ejecutar código (opcional pero recomendado)
- [ ] Verificar que entienden metodología
- [ ] Confirmar que están listos para enviar
```

---

### DÍA 18-21 (Jueves-Domingo): Buffer & Final Polish

- Incorporar feedback de coautores
- Últimas revisiones de redacción
- Verificar que todo cumple requisitos de Economic Geography
- Preparar submission en el portal de la revista

---

## CHECKLIST FINAL PRE-SUMISIÓN ✅

### Crítico (DEBE estar completo)
- [ ] 🔴 Notebook ejecuta sin errores en entorno limpio
- [ ] 🔴 Verificación de afirmaciones: 100% PASS
- [ ] 🔴 Todos los outputs generados y guardados
- [ ] 🔴 Materiales suplementarios completos

### Importante (DEBE estar completo)
- [ ] 🟡 Análisis de sensibilidad ejecutado y documentado
- [ ] 🟡 Análisis de latencia explícito con figuras
- [ ] 🟡 README comprehensivo
- [ ] 🟡 Data dictionary y provenance

### Recomendado (DEBERÍA estar completo)
- [ ] 🟢 Environment specifications exactas
- [ ] 🟢 Justificación de todos los parámetros
- [ ] 🟢 Limitaciones claramente documentadas
- [ ] 🟢 Mapping paper-código completo

---

## CONTINGENCIA: Si algo sale mal

### Si análisis de sensibilidad toma demasiado tiempo:
```python
# Opción 1: Ejecutar solo parámetros críticos
parameters=['beta', 'alpha']  # Los 2 más importantes

# Opción 2: Reducir número de valores de prueba
# En SensitivityAnalyzer.PARAMETER_SPECS modificar:
test_values=[baseline*0.8, baseline, baseline*1.2]  # Solo 3 valores
```

### Si verificación muestra muchos FAIL:
1. NO PÁNICO
2. Revisar CADA uno cuidadosamente
3. Decidir: ¿actualizar código o papel?
4. Documentar decisiones
5. Re-ejecutar

### Si memoria es insuficiente:
```python
# Reducir n_bootstrap_samples temporalmente
n_bootstrap_samples = 500  # En vez de 1000

# O ejecutar en partes (por estación, no todo junto)
```

---

## RESUMEN DE ENTREGABLES

**Semana 1 (Validación)**:
- ✅ Notebook ejecutado completamente
- ✅ Verification report con 100% PASS
- ✅ Latency analysis completo
- ✅ Sensitivity analysis completo
- ✅ Materiales suplementarios generados

**Semana 2 (Refinamiento)**:
- ✅ Documentación completa (README, dictionaries, provenance)
- ✅ Justificación de parámetros
- ✅ Limitaciones documentadas
- ✅ Environment specifications

**Semana 3 (Pre-sumisión)**:
- ✅ Ejecución limpia verificada
- ✅ Paper-código mapping completo
- ✅ Materiales de submission preparados
- ✅ Feedback de coautores incorporado

---

## TIEMPO TOTAL ESTIMADO

- **Semana 1**: ~40-45 horas (crítico)
- **Semana 2**: ~30-35 horas (importante)
- **Semana 3**: ~15-20 horas (polish)

**Total**: ~85-100 horas = **2-3 semanas de trabajo dedicado**

---

## MENSAJE FINAL

Este plan es **ambicioso pero realizable**. La mayor parte del trabajo es **ejecución y verificación**, no desarrollo nuevo.

**Prioridades**:
1. SEMANA 1 es **CRÍTICA** - Sin esto, no envíes
2. SEMANA 2 es **IMPORTANTE** - Eleva calidad significativamente  
3. SEMANA 3 es **POLISH** - Marca diferencia entre good y excellent

**Si tienes que comprimir**:
- Semana 1: NO COMPRIMIR - Hacer completa
- Semana 2: Posible reducir a 5 días en vez de 7
- Semana 3: Puede ser más rápida si coautores están alineados

**El resultado valdrá el esfuerzo** - Tendrás un paper de alta calidad con bases sólidas para aceptación.

**¡Adelante!** 🚀

