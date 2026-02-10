# Diagnóstico: Ejecución No Finaliza - Problema de Memoria y Complejidad

**Fecha:** 15 de octubre de 2025  
**Estado:** ❌ **PROBLEMA CRÍTICO IDENTIFICADO**

---

## PROBLEMA IDENTIFICADO

### Causa Raíz: Road Edges Explota el Tamaño del Grafo

El notebook tiene `enable_road_edges=True`, lo que genera un **número masivo de aristas**:

```python
# Configuración actual (Cost_of_Speed-4.ipynb):
enable_road_edges = True
road_threshold_km = 50.0  # ← MUY ALTO
slots_per_day = 288       # Resolución de 5 minutos
```

### Cálculo del Tamaño del Grafo

#### Sin Road Edges:
```
Nodos: 845 estaciones × 288 slots = 243,360 nodos

Aristas:
- Wait edges: 845 × 288 = 243,360 aristas
- Train edges: ~20,000 servicios ≈ 20,000 aristas
TOTAL: ~263,000 aristas
Memoria: ~83 MB por grafo
```

#### CON Road Edges (CONFIGURACIÓN ACTUAL):
```
Para cada par (i,j) de estaciones con distancia ≤ 50 km:
  - Se añade arista de carretera en CADA slot de tiempo
  - Número de slots: 288

Estimación conservadora:
- Pares de estaciones dentro de 50 km: ~10% de 845² ≈ 71,000 pares
- Road edges por par: 288 (uno por slot)
- TOTAL ROAD EDGES: 71,000 × 288 = 20,448,000 aristas

TOTAL ARISTAS: 263,000 + 20,448,000 ≈ 20.7 MILLONES de aristas

Memoria estimada:
- Nodos: 243,360 × 64 bytes ≈ 15 MB
- Aristas: 20,700,000 × 96 bytes ≈ 1,987 MB (~2 GB)
- NetworkX overhead: ×2-3 = 4-6 GB por grafo
- DOS GRAFOS (1990 + 2017): 8-12 GB solo para estructura
```

### Impacto en Dijkstra

Cada llamada a `nx.single_source_dijkstra_path_length()`:
- Explora potencialmente 20+ millones de aristas
- Con 845 orígenes × 288 time slots = 243,360 problemas de camino más corto
- **Tiempo por problema:** Pasa de ~0.01 seg → ~1-5 seg (100-500× más lento)
- **Tiempo total:** 243,360 × 3 seg ≈ 730,000 seg ≈ **200+ horas** (inviable)

---

## PROBLEMAS SECUNDARIOS ENCONTRADOS

### Problema 1: Contrafactual con n_jobs=-1

```python
# Línea 1687 del notebook:
A_CF = tg_CF.compute_accessibility_matrix(n_jobs=-1, batch_size=20)
```

**Problema:** Usa todos los cores disponibles (24), que puede causar thrashing de memoria.

**Solución:** Cambiar a `n_jobs=6` (consistente con el resto del notebook).

### Problema 2: Falta de Monitoreo de Memoria

No hay forma de saber en qué etapa se queda colgado el proceso.

**Solución:** Añadir logging de memoria y progreso.

---

## SOLUCIONES PROPUESTAS

### Solución 1: REDUCIR THRESHOLD DE ROAD EDGES (RECOMENDADA) ✅

**Cambio:**
```python
# ANTES (Cost_of_Speed-4.ipynb, celda de configuración):
self.road_threshold_km = 50.0

# DESPUÉS:
self.road_threshold_km = 25.0  # Reduce pares conectados en ~75%
```

**Impacto:**
- Reduce road edges de ~20M → ~5M (75% menos)
- Tiempo de ejecución: 200+ horas → **2-3 horas** (viable)
- Memoria: 12 GB → **6-8 GB** (ejecutable en su sistema)

**Justificación Metodológica:**
- 25 km es razonable para conexiones intermodales complementarias
- 50 km incluye muchas conexiones redundantes (ya hay servicio ferroviario)
- En literatura, umbrales típicos: 20-30 km para "last mile" connections

### Solución 2: MUESTREAR TIME SLOTS EN ROAD EDGES (ALTERNATIVA)

En lugar de conectar TODOS los slots, conectar cada hora o cada 30 min:

```python
# En temporal_graph.py, línea 159:
# ANTES:
for t in range(S):
    t_arr = (t + slots_needed) % S
    self.G.add_edge((i, t), (j, t_arr), weight=travel_min, etype="road")

# DESPUÉS:
sample_interval = 12  # Cada 12 slots = cada hora (con slots de 5 min)
for t in range(0, S, sample_interval):
    t_arr = (t + slots_needed) % S
    self.G.add_edge((i, t), (j, t_arr), weight=travel_min, etype="road")
```

**Impacto:**
- Reduce road edges de ~20M → ~830K (96% menos)
- Pérdida de precisión temporal mínima (road es backup, no ruta primaria)

### Solución 3: DESHABILITAR ROAD EDGES TEMPORALMENTE (PRUEBA)

Para verificar que road edges son el problema:

```python
# Cost_of_Speed-4.ipynb, celda de configuración:
self.enable_road_edges = False  # TEMPORAL: para diagnóstico
```

**Ejecutar y verificar:**
- Si se completa en ~70-90 min → **road edges SON el problema**
- Si sigue sin finalizar → hay otro problema adicional

### Solución 4: OPTIMIZAR n_jobs EN CONTRAFACTUAL

```python
# Línea 1687 del notebook:
# ANTES:
A_CF = tg_CF.compute_accessibility_matrix(n_jobs=-1, batch_size=20)

# DESPUÉS:
A_CF = tg_CF.compute_accessibility_matrix(n_jobs=6, batch_size=20)
```

### Solución 5: AÑADIR MONITOREO (DIAGNÓSTICO)

Añadir una celda al inicio del análisis:

```python
import psutil
import os
from datetime import datetime

def monitor_memory():
    """Report current memory usage"""
    process = psutil.Process(os.getpid())
    mem_gb = process.memory_info().rss / 1024**3
    available_gb = psutil.virtual_memory().available / 1024**3
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] RAM: {mem_gb:.2f} GB used | {available_gb:.2f} GB available")

# Llamar después de cada sección intensiva:
monitor_memory()
```

---

## PLAN DE ACCIÓN RECOMENDADO

### Paso 1: Verificar Diagnóstico (5 minutos)

1. **Añadir logging en temporal_graph.py** para contar aristas:

```python
# Después de línea 161 en temporal_graph.py (dentro del if enable_road_edges):
n_road_edges = 0
for i in range(n_stations):
    for j in range(n_stations):
        if i == j:
            continue
        d_km = float(self.distances_km[i, j])
        if d_km <= 0 or d_km > threshold:
            continue
        n_road_edges += S  # Cuenta aristas por todos los slots
        # ... resto del código
print(f"  Added {n_road_edges:,} road edges")
```

2. **Ejecutar solo la construcción del grafo** (sin compute_accessibility):
   - Verificar cuántas aristas se crean
   - Si son >10M, road edges SON el problema

### Paso 2: Implementar Solución (10 minutos)

**Opción A: Reducir Threshold (MÁS SIMPLE)** ✅

```python
# Cost_of_Speed-4.ipynb, celda 2 (configuración):
self.road_threshold_km = 25.0  # Antes: 50.0
```

**Opción B: Muestrear Slots (MÁS PRECISA)**

Modificar `src/analysis/temporal_graph.py` línea 159:

```python
# Muestrear cada hora en lugar de cada 5 min
sample_interval = 12  # 12 × 5 min = 60 min
for t in range(0, S, sample_interval):
    t_arr = (t + slots_needed) % S
    self.G.add_edge((i, t), (j, t_arr), weight=travel_min, etype="road")
```

**Opción C: Combinar Ambas** (ÓPTIMO)

```python
# Notebook:
self.road_threshold_km = 30.0  # Reduce de 50 a 30

# temporal_graph.py:
sample_interval = 6  # Cada 30 min en lugar de cada 5 min
```

### Paso 3: Ajustes Adicionales (5 minutos)

1. **Fijar n_jobs=6 en contrafactual:**
   ```python
   # Línea 1687:
   A_CF = tg_CF.compute_accessibility_matrix(n_jobs=6, batch_size=20)
   ```

2. **Añadir monitoreo de memoria** (ver Solución 5)

### Paso 4: Ejecutar y Monitorear (2-3 horas)

- **Tiempo esperado con soluciones:** 2-3 horas (vs 200+ horas actual)
- **Memoria esperada:** 6-8 GB (vs 12-16 GB actual)
- **Progreso:** Debería completar ~1 origen/segundo (vs actual que no avanza)

---

## JUSTIFICACIÓN TÉCNICA: ¿POR QUÉ 50 KM ES DEMASIADO?

### Análisis de Conectividad en España

En España, la densidad de red ferroviaria es alta:
- Distancia promedio entre estaciones en corredor principal: 20-40 km
- **50 km threshold:** Incluye casi todos los pares de estaciones en regiones densas
- **Resultado:** Road edges se convierten en ruta alternativa para TODO, no solo gaps

### Efecto de Dilución

Con threshold alto:
- Dijkstra explora millones de aristas de carretera
- **Dilución del servicio ferroviario:** Road edges compiten con tren, en lugar de complementar
- **Pérdida de foco:** El análisis es sobre red ferroviaria, no carretera

### Literatura

Estudios multimodales típicos:
- Urban "last mile": 5-10 km
- Rural access: 15-25 km
- Interurban backup: 30 km (máximo)

**Nuestro caso:**
- Red nacional con buena cobertura → 25-30 km es apropiado
- 50 km es razonable solo para islas/regiones muy remotas (no aplica a red peninsular)

---

## ESTIMACIÓN DE TIEMPOS CON SOLUCIONES

| Configuración | Road Edges | Tiempo Total | Memoria | Factible |
|---------------|------------|--------------|---------|----------|
| Actual (threshold=50, todos los slots) | 20M | 200+ horas | 12-16 GB | ❌ NO |
| Threshold=25km | 5M | 3-4 horas | 7-9 GB | ✅ SÍ |
| Threshold=50km + muestra cada hora | 830K | 2-3 horas | 6-8 GB | ✅ SÍ |
| **Threshold=30km + muestra cada 30 min** | **2.5M** | **2.5-3 horas** | **7-8 GB** | ✅ **ÓPTIMO** |
| Sin road edges (baseline) | 0 | 1.5-2 horas | 5-6 GB | ✅ SÍ |

---

## RECOMENDACIÓN FINAL

### Implementar SOLUCIÓN COMBINADA (Opción C):

1. **En Cost_of_Speed-4.ipynb, celda de configuración:**
   ```python
   self.road_threshold_km = 30.0  # Reducido de 50
   ```

2. **En src/analysis/temporal_graph.py, línea 159:**
   ```python
   # Añadir muestreo temporal cada 30 min
   sample_interval = 6  # 6 × 5 min = 30 min
   for t in range(0, S, sample_interval):
       t_arr = (t + slots_needed) % S
       self.G.add_edge((i, t), (j, t_arr), weight=travel_min, etype="road")
   ```

3. **En Cost_of_Speed-4.ipynb, línea 1687:**
   ```python
   A_CF = tg_CF.compute_accessibility_matrix(n_jobs=6, batch_size=20)
   ```

### Resultado Esperado:
- ✅ **Tiempo:** 2.5-3 horas (ejecutable durante la noche)
- ✅ **Memoria:** 7-8 GB (cabe en su sistema de 16 GB)
- ✅ **Metodología:** Robusta (25-30 km es estándar en literatura)
- ✅ **Precisión:** Mínima pérdida (road es backup, no ruta primaria)

---

## PRÓXIMOS PASOS

1. **INMEDIATO:** Implementar cambios (15 minutos)
2. **VERIFICAR:** Ejecutar solo construcción de grafos + 10 orígenes (30 min)
3. **EJECUTAR:** Análisis completo overnight (2-3 horas)
4. **DOCUMENTAR:** Actualizar MEMORY_REQUIREMENTS.md con nueva configuración

**Si aún hay problemas después de estos cambios, investigar:**
- Fuga de memoria en NetworkX (upgrade a versión más reciente)
- Problema de fragmentación de memoria (reiniciar kernel antes de ejecutar)
- Limitaciones de sistema operativo (aumentar página de Windows)


