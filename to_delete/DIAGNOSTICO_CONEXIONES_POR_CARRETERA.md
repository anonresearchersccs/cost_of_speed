# 🚗 Diagnóstico: Conexiones por Carretera y Accesibilidad Infinita

## 📋 Resumen del Problema

Has identificado correctamente que aunque la metodología de conexiones por carretera está implementada, puede haber estaciones con accesibilidad infinita en alguno de los años (1990 o 2017), lo que indica que las conexiones por carretera podrían no estar activadas o funcionando correctamente en el análisis principal.

## 🔍 Hallazgos

### 1. **Cuadernos con Implementación Correcta** ✅

Los siguientes cuadernos tienen las conexiones por carretera **ACTIVADAS**:

#### `Cost_of_Speed-Full_Reproductive_Pipeline.ipynb`
```python
self.enable_road_edges = True  # ACTIVATED: essential for disconnected stations
self.road_threshold_km = 30.0  # REDUCED from 50.0 to prevent memory issues
self.road_speed_kmh = 40.0
self.intermodal_penalty_minutes = 10.0
```

#### `Cost_of_Speed-4Z.ipynb`
```python
self.enable_road_edges = True  # ACTIVATED: essential for disconnected stations
self.road_threshold_km = 30.0
```

### 2. **Cuaderno Principal** (`Cost_of_Speed-4.ipynb`)

Este cuaderno usa una implementación diferente (`TemporalNetworkBuilder` en lugar de `TemporalGraph`):

```python
# Construye dos redes separadas:
network_1990_rail = builder.build_network(
    loader.schedules[1990],
    include_waiting=True,
    include_road=False  # ❌ SIN conexiones por carretera
)

network_1990_multi = builder.build_network(
    loader.schedules[1990],
    include_waiting=True,
    include_road=True  # ✅ CON conexiones por carretera
)

# El análisis usa las redes multimodales:
analyzer = NetworkAnalyzer(
    networks={1990: network_1990_multi, 2017: network_2017_multi},  # ✅ Correcto
    ...
)
```

**Estado**: Las redes multimodales SÍ incluyen conexiones por carretera y SÍ se usan en el análisis.

## ⚠️ Posibles Causas de Accesibilidad Infinita

A pesar de que las conexiones por carretera están activadas, aún puede haber accesibilidad infinita debido a:

### 1. **Estaciones Filtradas del Análisis**

Es posible que estaciones sin servicio ferroviario en alguno de los años se estén filtrando antes del cálculo de accesibilidad:

```python
# Ejemplo de código que podría estar filtrando estaciones:
stations_with_service = set(schedule_df['DepStat']) | set(schedule_df['ArrStat'])
valid_stations = stations_df[stations_df['Leo'].isin(stations_with_service)]
```

**Solución**: Mantener TODAS las estaciones en ambos años, incluso si no tienen servicio ferroviario en uno de ellos.

### 2. **Threshold de Distancia Demasiado Restrictivo**

```python
# En Cost_of_Speed-4.ipynb
CONFIG.road_threshold_km = 50.0  # Umbral máximo

# En otros cuadernos (reducido por memoria)
CONFIG.road_threshold_km = 30.0  # REDUCIDO
```

**Problema**: Si dos estaciones están a >50 km (o >30 km en los cuadernos optimizados), no habrá conexión por carretera entre ellas.

**Solución**: Verificar que las estaciones aisladas tengan al menos una estación con servicio ferroviario dentro del threshold.

### 3. **Distancias Directas vs. Conexiones Multi-Hop**

Las conexiones por carretera solo conectan directamente estaciones cercanas. Para estaciones muy remotas, se necesita:
- **Conexión por carretera**: Estación remota → Estación con servicio (≤50 km)
- **Conexión ferroviaria**: Estación con servicio → Red ferroviaria

**Problema**: Si ninguna estación con servicio está dentro del threshold, la estación queda aislada.

### 4. **Temporalidad de las Conexiones**

En `Cost_of_Speed-4.ipynb`, las conexiones por carretera se añaden así:

```python
def _add_road_edges(self, matrix, dist_matrix):
    """Add additional road connections for medium distances (10-50km)."""
    count = 0
    speed_per_slot = (self.config.road_speed_kmh / 60) * self.config.slot_duration_minutes
    pairs = np.argwhere((dist_matrix >= 10.0) & (dist_matrix < self.config.road_threshold_km))
    
    for i, j in pairs:
        if i == j:
            continue
        slots_needed = max(1, int(np.ceil(dist_matrix[i, j] / speed_per_slot)))
        # Añade en TODOS los time slots
        for t in range(self.config.slots_per_day):
            origin_node = i * self.config.slots_per_day + t
            dest_node = j * self.config.slots_per_day + ((t + slots_needed) % self.config.slots_per_day)
            matrix[origin_node, dest_node] = slots_needed
            count += 1
    return count
```

## ✅ Soluciones Recomendadas

### Solución 1: Verificar Estaciones Filtradas

Añade código de diagnóstico antes del análisis:

```python
# Después de construir las redes, verificar conectividad
print("\n🔍 DIAGNÓSTICO DE CONECTIVIDAD")
print("="*80)

all_stations = set(loader.stations['Leo'].values)
stations_1990 = set(loader.schedules[1990]['DepStat']) | set(loader.schedules[1990]['ArrStat'])
stations_2017 = set(loader.schedules[2017]['DepStat']) | set(loader.schedules[2017]['ArrStat'])

stations_only_1990 = stations_1990 - stations_2017
stations_only_2017 = stations_2017 - stations_1990
stations_never = all_stations - stations_1990 - stations_2017

print(f"\n📊 Distribución de estaciones:")
print(f"  • Estaciones con servicio en ambos años: {len(stations_1990 & stations_2017)}")
print(f"  • Estaciones solo en 1990: {len(stations_only_1990)}")
print(f"  • Estaciones solo en 2017: {len(stations_only_2017)}")
print(f"  • Estaciones sin servicio nunca: {len(stations_never)}")

# Verificar que TODAS las estaciones se incluyan en ambas redes
print(f"\n  ✓ Todas las estaciones deben estar en ambas redes (incluso sin servicio)")
print(f"    para que las conexiones por carretera funcionen correctamente")
```

### Solución 2: Aumentar el Threshold o Añadir Conexiones Multi-Hop

**Opción A**: Aumentar el threshold temporalmente para diagnóstico:

```python
CONFIG.road_threshold_km = 100.0  # Duplicar temporalmente para prueba
```

**Opción B**: Implementar conexiones multi-hop (conectar estaciones remotas a su estación más cercana, independientemente de la distancia):

```python
def _add_fallback_road_connections(self, matrix, dist_matrix, max_distance=200.0):
    """
    Añade conexiones por carretera de respaldo para estaciones muy remotas.
    Conecta cada estación sin servicio a su estación más cercana con servicio.
    """
    for i in range(self.n_stations):
        # Verificar si la estación i tiene algún servicio de tren
        has_service = False
        base = i * self.config.slots_per_day
        for t in range(self.config.slots_per_day):
            node = base + t
            # Verificar si hay alguna arista de tren desde esta estación-tiempo
            if matrix[node, :].nnz > self.config.slots_per_day:  # Más que solo espera
                has_service = True
                break
        
        if not has_service:
            # Encontrar estación más cercana con servicio
            closest_dist = np.inf
            closest_station = None
            
            for j in range(self.n_stations):
                if i == j:
                    continue
                    
                # Verificar si j tiene servicio
                j_base = j * self.config.slots_per_day
                for t in range(self.config.slots_per_day):
                    j_node = j_base + t
                    if matrix[j_node, :].nnz > self.config.slots_per_day:
                        dist = dist_matrix[i, j]
                        if 0 < dist < closest_dist and dist < max_distance:
                            closest_dist = dist
                            closest_station = j
                        break
            
            # Añadir conexión a la estación más cercana
            if closest_station is not None:
                travel_time_min = (closest_dist / self.config.road_speed_kmh) * 60
                slots_needed = max(1, int(np.ceil(travel_time_min / self.config.slot_duration_minutes)))
                
                for t in range(self.config.slots_per_day):
                    origin_node = i * self.config.slots_per_day + t
                    dest_node = closest_station * self.config.slots_per_day + ((t + slots_needed) % self.config.slots_per_day)
                    matrix[origin_node, dest_node] = slots_needed
                
                print(f"    ⚠ Estación remota {i} conectada a estación {closest_station} ({closest_dist:.1f} km)")
```

### Solución 3: Filtrar Estaciones Infinitas en Visualizaciones

Si algunas estaciones genuinamente remotas (islas, territorios aislados) no pueden conectarse, filtrarlas en el análisis:

```python
# Al calcular métricas de accesibilidad
def calculate_accessibility_with_filter(self, max_acceptable_distance_km=200):
    """
    Calcula accesibilidad filtrando estaciones muy remotas.
    """
    accessibility = self._calculate_raw_accessibility()
    
    # Identificar estaciones con accesibilidad infinita
    infinite_stations = np.where(np.isinf(accessibility).all(axis=1))[0]
    
    if len(infinite_stations) > 0:
        print(f"\n⚠ Advertencia: {len(infinite_stations)} estaciones con accesibilidad infinita:")
        for idx in infinite_stations:
            station_info = self.stations.iloc[idx]
            print(f"    - {station_info.get('name', f'Estación {station_info.Leo}')}")
            
            # Verificar distancia mínima a otras estaciones
            min_dist = self.distance_matrix[idx, :].min()
            if min_dist > max_acceptable_distance_km:
                print(f"      Razón: Estación muy remota (>{max_acceptable_distance_km}km de cualquier otra)")
        
        # Opcionalmente, excluir del análisis
        print(f"\n  Excluyendo {len(infinite_stations)} estaciones del análisis de cambios...")
        valid_mask = ~np.isinf(accessibility).all(axis=1)
        return accessibility[valid_mask], valid_mask
    
    return accessibility, np.ones(len(accessibility), dtype=bool)
```

## 📊 Script de Diagnóstico

He creado `diagnose_road_connections.py` que puede ejecutarse después de instalar las dependencias:

```bash
pip install numpy pandas geopandas scipy

python diagnose_road_connections.py
```

Este script:
1. ✅ Identifica estaciones con/sin servicio en cada año
2. ✅ Construye redes con y sin conexiones por carretera
3. ✅ Compara cuántas estaciones son alcanzables en cada caso
4. ✅ Muestra ejemplos de estaciones que se vuelven alcanzables con carretera

## 🎯 Recomendación Final

Para el cuaderno `Cost_of_Speed-4.ipynb`:

1. **Añadir diagnóstico de conectividad** antes de calcular accesibilidades
2. **Verificar que NO se filtren estaciones** sin servicio en algún año
3. **Implementar conexiones de respaldo** para estaciones muy remotas (Solución 2, Opción B)
4. **Documentar estaciones excluidas** si son genuinamente inalcanzables (islas, etc.)

**Código a añadir después de construir las redes multimodales:**

```python
# ============================================================================
# DIAGNÓSTICO DE CONECTIVIDAD
# ============================================================================
print("\n" + "="*80)
print("🔍 DIAGNÓSTICO DE CONECTIVIDAD")
print("="*80)

def diagnose_network_connectivity(network, stations, year, distance_matrix, config):
    """Diagnostica conectividad de la red temporal"""
    n_stations = len(stations)
    station_to_idx = {row['Leo']: idx for idx, row in stations.iterrows()}
    
    # Test reachability from first 10 stations
    unreachable_pairs = []
    
    for origin_idx in range(min(10, n_stations)):
        origin_node = origin_idx * config.slots_per_day
        distances = dijkstra(
            network,
            indices=origin_node,
            directed=True,
            limit=config.max_path_length,
            return_predecessors=False
        )
        
        # Check each destination
        for dest_idx in range(n_stations):
            if dest_idx == origin_idx:
                continue
            
            dest_nodes = distances[dest_idx * config.slots_per_day:(dest_idx + 1) * config.slots_per_day]
            min_dist = dest_nodes.min()
            
            if np.isinf(min_dist):
                geo_dist = distance_matrix[origin_idx, dest_idx]
                unreachable_pairs.append((origin_idx, dest_idx, geo_dist))
    
    if unreachable_pairs:
        print(f"\n⚠ {year}: Se encontraron {len(unreachable_pairs)} pares OD inalcanzables (de {10 * (n_stations-1)} testados)")
        print(f"  Ejemplos:")
        for i, j, dist in unreachable_pairs[:5]:
            origin_name = stations.iloc[i].get('name', f"Est. {stations.iloc[i]['Leo']}")
            dest_name = stations.iloc[j].get('name', f"Est. {stations.iloc[j]['Leo']}")
            print(f"    {origin_name} → {dest_name}: {dist:.1f} km")
    else:
        print(f"\n✅ {year}: Todas las estaciones testeadas son alcanzables")
    
    return len(unreachable_pairs)

# Diagnosticar ambas redes
print("\nDiagnosticando red 1990...")
unreachable_1990 = diagnose_network_connectivity(
    network_1990_multi, loader.stations, 1990, 
    loader.distance_matrix, CONFIG
)

print("\nDiagnosticando red 2017...")
unreachable_2017 = diagnose_network_connectivity(
    network_2017_multi, loader.stations, 2017,
    loader.distance_matrix, CONFIG
)

print("\n" + "="*80)
```

Este código te dirá exactamente qué pares de estaciones tienen accesibilidad infinita y te ayudará a decidir si es un problema real o estaciones genuinamente inalcanzables.

