# Plan de Optimización Paralela para Cost_of_Speed-6.ipynb
## Hardware: 12 núcleos, 128 GB RAM

## Estado Actual
- ✅ 2 operaciones ya paralelizadas
- ⚠️ 8 operaciones intensivas SIN paralelizar
- 📊 Tiempo estimado actual: 15-30 min
- 🎯 Objetivo: Reducir a 5-10 min con paralelización completa

## Oportunidades Identificadas

### 1. Cell 37 (exec 20) - Cálculo de Accesibilidad con Dijkstra ⭐⭐⭐
**Problema**: Loop sobre estaciones calculando shortest paths
**Solución**: Paralelizar cálculo por estación origen
**Speedup estimado**: 10-12x (near-linear con 12 cores)

### 2. Cell 40 (exec 21) - Análisis Temporal de Accesibilidad ⭐⭐⭐
**Problema**: Loop sobre estaciones sin paralelización
**Solución**: Paralelizar cálculo por estación
**Speedup estimado**: 10-12x

### 3. Cell 42 (exec 22) - Bootstrap Analysis ⭐⭐
**Problema**: Loop de bootstrap secuencial (potencialmente 100-1000 iteraciones)
**Solución**: Paralelizar iteraciones de bootstrap
**Speedup estimado**: 8-10x

### 4. Cell 67 (exec 35) - Second Bootstrap Analysis ⭐⭐
**Problema**: Otro loop de bootstrap sin paralelizar
**Solución**: Paralelizar iteraciones
**Speedup estimado**: 8-10x

### 5. Cell 42 (exec 22) - Matriz de Accesibilidad ⭐⭐
**Problema**: Cálculo de matriz completa sin paralelización
**Solución**: Paralelizar por filas de la matriz
**Speedup estimado**: 10-12x

## Optimizaciones de Memoria (128 GB disponibles)

### 1. Pre-allocación de Arrays
```python
# En lugar de append en loops
results = np.zeros((n_stations, n_metrics))  # Pre-allocate
```

### 2. Uso de Sparse Matrices
```python
from scipy.sparse import csr_matrix, lil_matrix
# Para matrices de conectividad grandes
```

### 3. Chunking Inteligente
```python
# Procesar estaciones en chunks óptimos para cache
chunk_size = n_stations // (n_cores * 4)  # Multiple chunks per core
```

## Estrategia de Implementación

### Fase 1: Paralelizar Dijkstra (Mayor Impacto)
- Cell 37, 40: Cálculos de caminos más cortos
- Función wrapper para procesamiento paralelo
- Uso de `parallel_map` existente

### Fase 2: Paralelizar Bootstrap
- Cells 42, 67: Análisis estadístico
- Distribución uniforme de iteraciones entre cores

### Fase 3: Optimizar Memoria
- Pre-allocación de todas las matrices grandes
- Uso de dtypes optimizados (float32 donde sea posible)
- Limpieza de variables intermedias grandes

## Código de Utilidades Mejoradas

```python
def parallel_dijkstra(network, origins, n_cores=12):
    """
    Compute shortest paths in parallel.
    
    Parameters
    ----------
    network : sparse matrix or network object
    origins : list of origin nodes
    n_cores : int, number of cores to use
    
    Returns
    -------
    distances : ndarray, shape (len(origins), n_nodes)
    """
    from joblib import Parallel, delayed
    
    def compute_paths(origin):
        return dijkstra(network, indices=origin, directed=False)
    
    results = Parallel(n_jobs=n_cores, backend='loky', verbose=1)(
        delayed(compute_paths)(orig) for orig in origins
    )
    
    return np.array(results)

def parallel_bootstrap(func, data, n_iterations=1000, n_cores=12, **kwargs):
    """
    Parallel bootstrap with progress bar.
    """
    from joblib import Parallel, delayed
    import numpy as np
    
    def single_bootstrap(seed):
        np.random.seed(seed)
        sample_indices = np.random.choice(len(data), len(data), replace=True)
        return func(data[sample_indices], **kwargs)
    
    seeds = np.random.randint(0, 2**31, n_iterations)
    
    results = Parallel(n_jobs=n_cores, backend='loky', verbose=1)(
        delayed(single_bootstrap)(seed) for seed in seeds
    )
    
    return np.array(results)
```

## Mejoras Adicionales

### 1. Usar joblib en lugar de multiprocessing
**Ventaja**: Mejor manejo de memoria compartida, progress bars, backend optimizado

### 2. Numba JIT para funciones críticas
```python
from numba import jit, prange

@jit(nopython=True, parallel=True)
def fast_accessibility_calculation(distances, populations):
    # Compilación JIT para loops intensivos
    ...
```

### 3. Dask para operaciones Out-of-Core (si fuera necesario)
```python
import dask.array as da
# Aunque con 128GB probablemente no sea necesario
```

## Speedup Esperado Total

| Componente | Tiempo Actual | Tiempo Optimizado | Speedup |
|------------|---------------|-------------------|---------|
| Network Building | 2 min | 0.5 min | 4x |
| Dijkstra (Cell 37) | 8 min | 0.8 min | 10x |
| Temporal Analysis | 5 min | 0.5 min | 10x |
| Bootstrap (x2) | 10 min | 1.5 min | 6.7x |
| Otros | 5 min | 3 min | 1.7x |
| **TOTAL** | **30 min** | **6.3 min** | **4.8x** |

## Monitoring y Profiling

```python
# Añadir al inicio del notebook
import psutil
import time

def monitor_resources():
    cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
    mem = psutil.virtual_memory()
    print(f"CPU: {np.mean(cpu_percent):.1f}% (cores: {cpu_percent})")
    print(f"RAM: {mem.percent:.1f}% ({mem.used/1e9:.1f}/{mem.total/1e9:.1f} GB)")

# Usar antes/después de operaciones intensivas
```

## Próximos Pasos

1. ✅ Identificar operaciones críticas (COMPLETADO)
2. ⏭️ Implementar parallel_dijkstra
3. ⏭️ Implementar parallel_bootstrap  
4. ⏭️ Refactorizar Cells 37, 40, 42, 67
5. ⏭️ Benchmarking y validación de resultados
6. ⏭️ Documentar mejoras de rendimiento




