# 🔬 DIAGNÓSTICO: Causa Raíz de Valores Infinitos

## ❓ La Pregunta Correcta

**¿Por qué hay estaciones con accesibilidad infinita si las conexiones por carretera deberían garantizar conectividad completa?**

## 🎯 Hipótesis Posibles

### 1. **Islas y Territorios No Conectables** (Geográfico)

**Hipótesis**: Baleares, Canarias, Ceuta, Melilla físicamente NO pueden conectarse por carretera.

**Verificación necesaria**:
- Identificar estaciones en islas
- Ver si el dataset incluye estaciones insulares
- Determinar si deberían excluirse del análisis

---

### 2. **Threshold de 50 km Insuficiente** (Metodológico)

**Hipótesis**: Hay estaciones remotas a >50 km de CUALQUIER otra estación.

**Verificación necesaria**:
- Calcular distancia mínima de cada estación a cualquier otra
- Identificar estaciones con min_dist > 50 km
- Decidir si aumentar threshold o excluir estaciones

---

### 3. **Conexiones No Se Aplican en Análisis Real** (Bug de Código)

**Hipótesis**: 
- El diagnóstico (celda 44) muestra "-85%" pero es solo estimación
- Las conexiones NO se añaden realmente en la red usada por NetworkAnalyzer
- O se añaden pero no funcionan (bug en el grafo temporal)

**Verificación necesaria**:
- Verificar que `include_road=True` se pasa correctamente
- Verificar que `road_distance_matrix` no es None
- Verificar que el código `_add_road_edges` se ejecuta
- Contar aristas reales en la red construida

---

### 4. **Estaciones Filtradas Antes de Añadir Carreteras** (Orden de Operaciones)

**Hipótesis**: 
- Estaciones sin servicio ferroviario se filtran del análisis
- DESPUÉS se intentan añadir conexiones por carretera
- Pero ya no están en la red → quedan infinitos

**Verificación necesaria**:
- Ver si se filtran estaciones en algún punto
- Verificar orden: filtrado vs construcción de red

---

### 5. **Problema con station_to_idx Mapping** (Bug Técnico)

**Hipótesis**:
- Los índices de estaciones no coinciden entre diferentes partes
- Las conexiones por carretera se añaden pero con índices incorrectos

**Verificación necesaria**:
- Verificar mapping consistente de Leo codes a índices
- Verificar que todas las estaciones tienen índice válido

---

## 🔍 CÓDIGO DE DIAGNÓSTICO

Necesito ejecutar esto en el notebook (celda nueva después de construcción de redes):

```python
# ============================================================================
# DIAGNÓSTICO: ¿Por qué hay valores infinitos?
# ============================================================================

print("="*80)
print("DIAGNÓSTICO DE ACCESIBILIDAD INFINITA")
print("="*80)

# 1. Verificar construcción de red
print("\n1. Verificando red multimodal 2017...")
print(f"   Total aristas: {network_2017_multi.nnz:,}")

# Desglosar por tipo (aproximado)
# Si hay ~28,560 directas + 57,600 targeted = ~86,160 de carretera
# Más ~11,990 tren + ~243,360 espera = ~255,350 base
# Total esperado: ~341,510

n_stations = len(loader.stations)
n_slots = CONFIG.slots_per_day

# Aristas de espera esperadas
expected_waiting = n_stations * n_slots
print(f"   Aristas de espera esperadas: {expected_waiting:,}")

# 2. Test de alcanzabilidad
print("\n2. Testeando alcanzabilidad desde 10 estaciones aleatorias...")

from scipy.sparse.csgraph import dijkstra

unreachable_pairs = []

for test_idx in np.random.choice(n_stations, min(10, n_stations), replace=False):
    origin_node = test_idx * n_slots  # Slot 0
    
    distances = dijkstra(
        network_2017_multi,
        indices=origin_node,
        directed=True,
        limit=CONFIG.max_path_length,
        return_predecessors=False
    )
    
    # Verificar cada destino
    for dest_idx in range(n_stations):
        if dest_idx == test_idx:
            continue
        
        dest_nodes = distances[dest_idx * n_slots:(dest_idx + 1) * n_slots]
        min_dist = dest_nodes.min()
        
        if np.isinf(min_dist):
            origin_leo = loader.stations.iloc[test_idx]['Leo']
            dest_leo = loader.stations.iloc[dest_idx]['Leo']
            geo_dist = loader.distance_matrix[test_idx, dest_idx]
            
            origin_name = loader.stations.iloc[test_idx].get('name', f'Est {origin_leo}')
            dest_name = loader.stations.iloc[dest_idx].get('name', f'Est {dest_leo}')
            
            unreachable_pairs.append({
                'origin_idx': test_idx,
                'dest_idx': dest_idx,
                'origin_name': origin_name,
                'dest_name': dest_name,
                'origin_leo': origin_leo,
                'dest_leo': dest_leo,
                'geo_distance_km': geo_dist
            })

# 3. Analizar resultados
print(f"\n3. Resultados del test de alcanzabilidad:")
print(f"   Pares OD testeados: {10 * (n_stations - 1):,}")
print(f"   Pares inalcanzables: {len(unreachable_pairs)}")

if len(unreachable_pairs) > 0:
    print(f"\n   ⚠️ SE ENCONTRARON PARES INALCANZABLES")
    print(f"\n   Primeros 5 ejemplos:")
    
    for pair in unreachable_pairs[:5]:
        print(f"\n   {pair['origin_name']} → {pair['dest_name']}")
        print(f"      Distancia geográfica: {pair['geo_distance_km']:.1f} km")
        
        # Verificar por qué no hay conexión
        if pair['geo_distance_km'] > CONFIG.road_threshold_km:
            print(f"      ⚠️ CAUSA: Distancia > threshold ({CONFIG.road_threshold_km} km)")
        else:
            print(f"      ⚠️ CAUSA DESCONOCIDA: Distancia < threshold pero no conecta")
            print(f"         → Posible BUG en _add_road_edges")
        
        # Verificar si están en islas
        origin_coords = (loader.stations.iloc[pair['origin_idx']]['Latitude'], 
                        loader.stations.iloc[pair['origin_idx']]['Longitude'])
        dest_coords = (loader.stations.iloc[pair['dest_idx']]['Latitude'],
                      loader.stations.iloc[pair['dest_idx']]['Longitude'])
        
        # España peninsular: ~36-44°N, -10 a 5°E
        # Baleares: ~39-40°N, 2-4°E (pero islasno conectables)
        # Canarias: ~27-29°N, -18 a -13°E
        
        if dest_coords[0] < 35 or dest_coords[0] > 44:
            print(f"         → Posible ISLA/TERRITORIO: coords ({dest_coords[0]:.2f}, {dest_coords[1]:.2f})")
    
    # 4. Identificar estaciones más problemáticas
    print(f"\n4. Estaciones más frecuentemente inalcanzables:")
    
    dest_counts = {}
    for pair in unreachable_pairs:
        dest_leo = pair['dest_leo']
        if dest_leo not in dest_counts:
            dest_counts[dest_leo] = {
                'name': pair['dest_name'],
                'count': 0,
                'min_dist': float('inf')
            }
        dest_counts[dest_leo]['count'] += 1
        dest_counts[dest_leo]['min_dist'] = min(
            dest_counts[dest_leo]['min_dist'],
            pair['geo_distance_km']
        )
    
    sorted_dests = sorted(dest_counts.items(), key=lambda x: x[1]['count'], reverse=True)
    
    for leo, info in sorted_dests[:5]:
        print(f"\n   {info['name']} (Leo {leo}):")
        print(f"      Inalcanzable desde {info['count']}/10 orígenes testeados")
        print(f"      Distancia mínima a otra estación: {info['min_dist']:.1f} km")
        
        if info['min_dist'] > CONFIG.road_threshold_km:
            print(f"      → CAUSA: Estación muy remota (>{CONFIG.road_threshold_km}km)")
        else:
            print(f"      → CAUSA: Desconocida (debería estar conectada)")

else:
    print(f"\n   ✅ TODAS LAS ESTACIONES SON ALCANZABLES")
    print(f"      Las conexiones por carretera funcionan correctamente")

print("\n" + "="*80)

# 5. Verificar específicamente las conexiones por carretera en la red
print("\n5. Verificando conexiones por carretera en la red construida...")

# Contar aristas no-tren, no-espera (deben ser carretera)
# Esto es aproximado pero útil

n_train_expected = len(loader.schedules[2017])
n_waiting_expected = n_stations * n_slots

print(f"   Aristas tren esperadas: ~{n_train_expected:,}")
print(f"   Aristas espera esperadas: ~{n_waiting_expected:,}")
print(f"   Aristas carretera esperadas: ~86,160 (28,560 directas + 57,600 targeted)")
print(f"   Total esperado: ~{n_train_expected + n_waiting_expected + 86160:,}")
print(f"   Total real: {network_2017_multi.nnz:,}")

difference = network_2017_multi.nnz - (n_train_expected + n_waiting_expected)
print(f"\n   Diferencia (aristas carretera reales): ~{difference:,}")

if difference < 50000:
    print(f"   ⚠️ PROBLEMA: Muy pocas aristas de carretera")
    print(f"      Esperadas: ~86,160")
    print(f"      Reales: ~{difference:,}")
    print(f"      → Las conexiones por carretera NO se están añadiendo correctamente")
elif difference > 100000:
    print(f"   ⚠️ ALERTA: Demasiadas aristas de carretera")
    print(f"      Puede indicar que NO se aplicó la optimización -85%")
else:
    print(f"   ✅ Número de aristas razonable")

print("\n" + "="*80)
print("CONCLUSIONES DEL DIAGNÓSTICO")
print("="*80)

if len(unreachable_pairs) == 0:
    print("\n✅ NO HAY PROBLEMA: Todas las estaciones son alcanzables")
    print("   Los valores infinitos deben venir de otra fuente")
    print("   Posiblemente: filtrado en análisis derivados, no en análisis principal")
else:
    print(f"\n⚠️ PROBLEMA CONFIRMADO: {len(unreachable_pairs)} pares inalcanzables")
    print("\nRECOMENDACIONES:")
    
    # Análisis de causas
    remote_count = sum(1 for p in unreachable_pairs if p['geo_distance_km'] > CONFIG.road_threshold_km)
    close_count = len(unreachable_pairs) - remote_count
    
    if remote_count > 0:
        print(f"\n1. ESTACIONES REMOTAS ({remote_count} pares):")
        print(f"   → Aumentar road_threshold_km de {CONFIG.road_threshold_km} a 100-150 km")
        print(f"   → O excluir estaciones genuinamente inalcanzables (islas)")
    
    if close_count > 0:
        print(f"\n2. BUG POSIBLE ({close_count} pares con dist < {CONFIG.road_threshold_km}km):")
        print(f"   → Verificar que _add_road_edges se ejecuta correctamente")
        print(f"   → Verificar que include_road=True se pasa")
        print(f"   → Revisar lógica de identificación de estaciones sin servicio")

print("\n" + "="*80)
```

---

## 🎯 ACCIÓN INMEDIATA

Voy a crear una celda de diagnóstico que ejecutar en el notebook para identificar exactamente:

1. ¿Cuántas estaciones tienen infinitos?
2. ¿Cuáles son?
3. ¿Están en islas?
4. ¿Cuál es la distancia mínima a otras estaciones?
5. ¿Las conexiones por carretera se añadieron correctamente?

¿Añado esta celda de diagnóstico ahora?


