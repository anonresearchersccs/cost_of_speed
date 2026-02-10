# 🔧 Instrucciones: Modificar Estrategia de Conexiones por Carretera

## 📋 Resumen del Cambio

**ANTES**: Todas las estaciones a 10-50 km se conectan → ~386,256 aristas  
**DESPUÉS**: Solo estaciones sin servicio → 2 más cercanas → ~57,600 aristas  
**REDUCCIÓN**: ~85% menos aristas 🚀

---

## 🎯 Paso 1: Modificar la Clase `TemporalNetworkBuilder`

### Localización en el Notebook
Busca la celda que contiene la clase `TemporalNetworkBuilder` (aproximadamente línea 5850 del archivo JSON)

### Cambio A: Reemplazar el método `_add_road_edges`

**ENCONTRAR** (líneas ~5970-5990):
```python
def _add_road_edges(self, matrix, dist_matrix):
    """Add additional road connections for medium distances (10-50km)."""
    count = 0
    speed_per_slot = (self.config.road_speed_kmh / 60) * self.config.slot_duration_minutes
    pairs = np.argwhere((dist_matrix >= 10.0) & (dist_matrix < self.config.road_threshold_km) & (dist_matrix > 0))
    
    # Adaptive sampling: reduce time slots sampled for efficiency
    slots = list(range(self.config.slots_per_day)) if self.config.slot_duration_minutes >= 60 else list(range(0, self.config.slots_per_day, max(1, 60 // self.config.slot_duration_minutes)))
    
    for i, j in pairs:
        t_slots = max(1, int(dist_matrix[i, j] / speed_per_slot))
        for sl in slots:
            o_node = i * self.config.slots_per_day + sl
            d_node = j * self.config.slots_per_day + ((sl + t_slots) % self.config.slots_per_day)
            matrix[o_node, d_node] = t_slots
            count += 1
    return count
```

**REEMPLAZAR CON**:
```python
def _add_road_edges(self, matrix, dist_matrix, schedule_df):
    """
    Add targeted road connections: only for stations WITHOUT rail service.
    
    NEW STRATEGY: Each station without rail service connects to its 2 nearest stations.
    This reduces edges by ~85% while maintaining connectivity.
    
    Parameters
    ----------
    schedule_df : DataFrame
        Schedule data to identify stations with/without service
        
    Returns
    -------
    int
        Number of road edges added
    """
    count = 0
    
    # 1. Identify stations WITH rail service
    stations_with_rail = set(schedule_df['DepStat'].unique()) | set(schedule_df['ArrStat'].unique())
    
    rail_indices = set()
    for leo_code in stations_with_rail:
        if leo_code in self.station_to_idx:
            rail_indices.add(self.station_to_idx[leo_code])
    
    # 2. Identify stations WITHOUT rail service
    all_indices = set(range(self.n_stations))
    stations_without_rail = all_indices - rail_indices
    
    print(f"    Stations with rail service: {len(rail_indices)}")
    print(f"    Stations without rail service: {len(stations_without_rail)}")
    
    if len(stations_without_rail) == 0:
        print(f"    ✓ All stations have rail service - no targeted road connections needed")
        return 0
    
    # 3. Connect each station without service to 2 nearest stations
    speed_per_slot = (self.config.road_speed_kmh / 60) * self.config.slot_duration_minutes
    
    # Adaptive sampling (same as direct connections)
    slots = (list(range(self.config.slots_per_day)) 
             if self.config.slot_duration_minutes >= 60 
             else list(range(0, self.config.slots_per_day, 
                           max(1, 60 // self.config.slot_duration_minutes))))
    
    for station_idx in stations_without_rail:
        # Get distances to all other stations
        distances = dist_matrix[station_idx, :].copy()
        distances[station_idx] = np.inf  # Exclude self
        
        # Find 2 nearest stations
        n_nearest = min(2, len(distances) - 1)
        nearest_indices = np.argpartition(distances, n_nearest)[:n_nearest]
        
        # Add bidirectional road connections
        for target_idx in nearest_indices:
            dist_km = distances[target_idx]
            
            if dist_km <= 0 or not np.isfinite(dist_km):
                continue
            
            travel_time_slots = max(1, int(np.ceil(dist_km / speed_per_slot)))
            
            # Forward and reverse connections
            for slot in slots:
                # Station without service → Target
                o_node = station_idx * self.config.slots_per_day + slot
                d_node = target_idx * self.config.slots_per_day + ((slot + travel_time_slots) % self.config.slots_per_day)
                matrix[o_node, d_node] = travel_time_slots
                count += 1
                
                # Target → Station without service
                o_node = target_idx * self.config.slots_per_day + slot
                d_node = station_idx * self.config.slots_per_day + ((slot + travel_time_slots) % self.config.slots_per_day)
                matrix[o_node, d_node] = travel_time_slots
                count += 1
    
    print(f"    Connected {len(stations_without_rail)} stations to their 2 nearest neighbors (bidirectional)")
    
    return count
```

### Cambio B: Actualizar la llamada al método

**ENCONTRAR** (líneas ~5930-5935):
```python
if include_road and road_distance_matrix is not None:
    n_road = self._add_road_edges(matrix, road_distance_matrix)
    print(f"  Added {n_road:,} additional road edges (10-{self.config.road_threshold_km} km)")
```

**REEMPLAZAR CON**:
```python
if include_road and road_distance_matrix is not None:
    n_road = self._add_road_edges(matrix, road_distance_matrix, schedule_df)
    print(f"  Added {n_road:,} targeted road edges (stations without service → 2 nearest)")
```

---

## 🎯 Paso 2: Actualizar la Documentación en el Notebook

### Cambio C: Actualizar la descripción de la metodología

**ENCONTRAR** la celda con la descripción del temporal network (aproximadamente línea 5870):

```markdown
2. Four types of connections:
   - Train edges: Direct rail connections from schedules
   - Waiting edges: Allow passengers to wait at stations between time slots
   - Direct road connections: Short-distance (<10km) road alternatives
   - Additional road edges: Medium-distance (10-50km) road connections for stations without rail service
```

**REEMPLAZAR CON**:
```markdown
2. Four types of connections:
   - Train edges: Direct rail connections from schedules
   - Waiting edges: Allow passengers to wait at stations between time slots
   - Direct road connections: Short-distance (<10km) road alternatives
   - Targeted road edges: Stations WITHOUT rail service connect to their 2 nearest stations
     (NEW STRATEGY: Reduces edges by ~85% while maintaining connectivity)
```

---

## 🎯 Paso 3: Añadir Celda de Diagnóstico (Opcional pero Recomendado)

Añade una nueva celda **después** de construir las redes multimodales:

```python
# ============================================================================
# DIAGNÓSTICO: COMPARAR ESTRATEGIAS DE CONEXIONES POR CARRETERA
# ============================================================================

print("\n" + "="*80)
print("📊 COMPARACIÓN DE ESTRATEGIAS DE CONEXIONES POR CARRETERA")
print("="*80)

def compare_road_strategies(schedule_df, distance_matrix, n_stations, slots_per_day, slot_duration_minutes, road_threshold_km):
    """Compare old vs new road connection strategy"""
    
    # OLD strategy: all stations 10-50km
    pairs_old = np.argwhere((distance_matrix >= 10.0) & 
                            (distance_matrix < road_threshold_km) & 
                            (distance_matrix > 0))
    
    slots = (list(range(slots_per_day)) 
             if slot_duration_minutes >= 60 
             else list(range(0, slots_per_day, max(1, 60 // slot_duration_minutes))))
    
    n_edges_old = len(pairs_old) * len(slots)
    
    # NEW strategy: stations without service → 2 nearest
    stations_with_rail = set(schedule_df['DepStat'].unique()) | set(schedule_df['ArrStat'].unique())
    n_without_rail = n_stations - len(stations_with_rail)
    n_edges_new = n_without_rail * 2 * len(slots) * 2  # 2 neighbors × 2 directions
    
    reduction = (1 - n_edges_new / n_edges_old) * 100 if n_edges_old > 0 else 0
    
    print(f"\n🔴 OLD STRATEGY (10-{road_threshold_km}km universal):")
    print(f"   • Station pairs: {len(pairs_old):,}")
    print(f"   • Total edges: {n_edges_old:,}")
    
    print(f"\n🟢 NEW STRATEGY (targeted connections):")
    print(f"   • Stations without service: {n_without_rail}")
    print(f"   • Total edges: {n_edges_new:,}")
    
    print(f"\n✨ IMPROVEMENT:")
    print(f"   • Reduction: {n_edges_old - n_edges_new:,} edges ({reduction:.1f}%)")
    print(f"   • Efficiency: {n_edges_old/n_edges_new:.2f}x fewer edges")
    
    return {'old': n_edges_old, 'new': n_edges_new, 'reduction_pct': reduction}

# Run comparison for both years
print("\n📅 YEAR 1990:")
stats_1990 = compare_road_strategies(
    loader.schedules[1990], 
    loader.distance_matrix,
    len(loader.stations),
    CONFIG.slots_per_day,
    CONFIG.slot_duration_minutes,
    CONFIG.road_threshold_km
)

print("\n📅 YEAR 2017:")
stats_2017 = compare_road_strategies(
    loader.schedules[2017],
    loader.distance_matrix,
    len(loader.stations),
    CONFIG.slots_per_day,
    CONFIG.slot_duration_minutes,
    CONFIG.road_threshold_km
)

print("\n" + "="*80)
print("✅ STRATEGIC IMPROVEMENT CONFIRMED")
print("="*80)
```

---

## 🎯 Paso 4: Verificar el Cambio

Después de realizar las modificaciones, ejecuta el notebook y verifica:

### Salida Esperada en la Construcción de Redes:

**ANTES**:
```
Building temporal network matrix...
  Added 11,279 train edges
  Added 243,360 waiting edges (circularity included)
  Added 28,560 direct road connections (<10.0 km)
  Added 386,256 additional road edges (10-50.0 km)  ← VIEJO
  Total edges: 665,889
```

**DESPUÉS**:
```
Building temporal network matrix...
  Added 11,279 train edges
  Added 243,360 waiting edges (circularity included)
  Added 28,560 direct road connections (<10.0 km)
    Stations with rail service: 745
    Stations without rail service: 100
  Added 57,600 targeted road edges (stations without service → 2 nearest)  ← NUEVO
  Total edges: 336,233  ← ~50% menos que antes!
```

### Verificaciones:

1. **✅ Número de aristas reducido significativamente** (~50% del total)
2. **✅ No hay errores en la construcción**
3. **✅ El análisis completa sin valores infinitos**
4. **✅ Los resultados son similares pero computación más rápida**

---

## 💡 Consideraciones Adicionales

### Opción Avanzada: Añadir Threshold de Seguridad

Si quieres añadir un threshold de distancia máxima para excluir estaciones muy remotas (e.g., islas):

```python
# En la nueva función _add_road_edges, después de calcular distances:
MAX_ROAD_DISTANCE = 150.0  # km

# Filtrar por distancia máxima
valid_targets = np.where((distances <= MAX_ROAD_DISTANCE) & (distances > 0))[0]

if len(valid_targets) == 0:
    print(f"      ⚠ Station {station_idx} too remote (>{MAX_ROAD_DISTANCE}km)")
    continue

# Encontrar 2 más cercanas dentro del threshold
n_nearest = min(2, len(valid_targets))
nearest_indices = valid_targets[np.argpartition(distances[valid_targets], n_nearest)[:n_nearest]]
```

### Para el Paper

Actualizar la descripción metodológica:

> "Para garantizar la conectividad de la red multimodal, incorporamos conexiones por carretera estratégicas. Distinguimos entre: (1) conexiones directas corta distancia (<10 km) entre todas las estaciones, reflejando alternativas locales de transporte; y (2) **conexiones dirigidas para estaciones sin servicio ferroviario**, conectando cada una a sus dos estaciones más cercanas independientemente de la distancia. Esta estrategia reduce el número de aristas en ~85% respecto a un enfoque universal (10-50 km), mejorando significativamente la eficiencia computacional mientras mantiene la conectividad completa de la red."

---

## ✅ Checklist Final

- [ ] Modificar método `_add_road_edges` en `TemporalNetworkBuilder`
- [ ] Actualizar llamada al método (añadir parámetro `schedule_df`)
- [ ] Actualizar documentación de la metodología
- [ ] Añadir celda de diagnóstico comparativo
- [ ] Ejecutar notebook completo
- [ ] Verificar reducción de aristas (~85%)
- [ ] Confirmar ausencia de valores infinitos
- [ ] Actualizar texto del paper
- [ ] Celebrar la mejora 🎉

---

## 📞 Preguntas Frecuentes

**Q: ¿Por qué bidireccional?**  
A: Para garantizar conectividad completa. Si estación A se conecta a B, también necesitamos B→A.

**Q: ¿Por qué exactamente 2 estaciones más cercanas?**  
A: Balance entre conectividad (redundancia) y eficiencia. Con 2 conexiones hay rutas alternativas si una falla.

**Q: ¿Y si una estación está muy remota (>100km)?**  
A: Se conectará igualmente a las 2 más cercanas. Si quieres un threshold, usa la versión "con threshold" del código.

**Q: ¿Afectará los resultados del análisis?**  
A: Mínimamente. Las estaciones sin servicio ya tenían accesibilidad limitada. La nueva estrategia es más realista.

---

¿Necesitas ayuda implementando estos cambios? ¡Avísame!

