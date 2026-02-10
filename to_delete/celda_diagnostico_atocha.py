"""
CELDA DE DIAGNÓSTICO: Conectividad desde Atocha
================================================

Esta celda verifica exhaustivamente si desde Madrid-Atocha se puede llegar
a TODAS las estaciones en TODOS los slots temporales, para 1990, 2017 y 
contrafactual.

Copia y pega este código en una nueva celda del notebook.
"""

# ============================================================================
# DIAGNÓSTICO EXHAUSTIVO: CONECTIVIDAD DESDE ATOCHA
# ============================================================================

import numpy as np
from scipy.sparse.csgraph import dijkstra

print("=" * 80)
print("DIAGNÓSTICO: CONECTIVIDAD DESDE MADRID-ATOCHA")
print("=" * 80)

# 1. Identificar índice de Atocha
atocha_names = ['Madrid-Puerta de Atocha', 'Atocha', 'Madrid Atocha']
atocha_idx = None

for possible_name in atocha_names:
    matches = loader.stations[loader.stations['name'].str.contains(possible_name, case=False, na=False)]
    if len(matches) > 0:
        atocha_idx = matches.index[0]
        atocha_leo = matches.iloc[0]['Leo']
        atocha_name = matches.iloc[0]['name']
        break

if atocha_idx is None:
    print("\n⚠️ ERROR: No se encontró estación de Atocha")
    print("Estaciones disponibles con 'Madrid':")
    madrid_stations = loader.stations[loader.stations['name'].str.contains('Madrid', case=False, na=False)]
    for idx, row in madrid_stations.iterrows():
        print(f"  {idx}: {row['name']} (Leo: {row['Leo']})")
else:
    print(f"\n✓ Atocha encontrada:")
    print(f"  Índice: {atocha_idx}")
    print(f"  Leo: {atocha_leo}")
    print(f"  Nombre: {atocha_name}")

# 2. Función de diagnóstico
def diagnose_connectivity_from_station(network_matrix, station_idx, station_name, 
                                       year_label, n_stations, n_slots):
    """
    Verifica conectividad exhaustiva desde una estación.
    """
    print(f"\n{'=' * 80}")
    print(f"RED: {year_label}")
    print(f"Desde: {station_name} (índice {station_idx})")
    print(f"{'=' * 80}")
    
    print(f"\nDimensiones de red:")
    print(f"  Estaciones: {n_stations}")
    print(f"  Slots temporales: {n_slots}")
    print(f"  Nodos temporales: {n_stations * n_slots}")
    print(f"  Edges en matriz: {network_matrix.nnz:,}")
    
    # Verificar conectividad para cada slot de salida
    unreachable_by_slot = {}
    total_unreachable = set()
    
    for departure_slot in range(n_slots):
        origin_node = station_idx * n_slots + departure_slot
        
        # Calcular distancias con Dijkstra
        distances = dijkstra(
            network_matrix,
            indices=origin_node,
            directed=True,
            return_predecessors=False,
            limit=1440  # Max 24 horas
        )
        
        # Verificar alcanzabilidad a cada estación
        unreachable_stations = []
        
        for dest_station in range(n_stations):
            if dest_station == station_idx:
                continue  # Skip self
            
            # Mínima distancia a esta estación desde cualquier slot de llegada
            dest_nodes = slice(dest_station * n_slots, (dest_station + 1) * n_slots)
            min_dist = distances[dest_nodes].min()
            
            if not np.isfinite(min_dist):
                unreachable_stations.append(dest_station)
                total_unreachable.add(dest_station)
        
        if unreachable_stations:
            unreachable_by_slot[departure_slot] = unreachable_stations
    
    # Reporte de resultados
    print(f"\n{'─' * 80}")
    print(f"RESULTADOS:")
    print(f"{'─' * 80}")
    
    if len(total_unreachable) == 0:
        print(f"✅ ¡PERFECTO! Desde {station_name} se puede llegar a TODAS las estaciones")
        print(f"   en TODOS los slots temporales ({n_slots} slots)")
        return True
    else:
        print(f"❌ PROBLEMA DETECTADO:")
        print(f"   Estaciones inalcanzables: {len(total_unreachable)} de {n_stations-1}")
        print(f"   Slots problemáticos: {len(unreachable_by_slot)} de {n_slots}")
        
        # Mostrar detalles
        print(f"\n   Estaciones NUNCA alcanzables (desde ningún slot):")
        always_unreachable = total_unreachable.copy()
        for slot, unreachable in unreachable_by_slot.items():
            always_unreachable &= set(unreachable)
        
        if always_unreachable:
            print(f"   ⚠️ {len(always_unreachable)} estaciones NUNCA alcanzables:")
            for station_idx in list(always_unreachable)[:20]:  # Mostrar primeras 20
                station_info = loader.stations.iloc[station_idx]
                print(f"      - {station_info['name']} (Leo: {station_info['Leo']})")
            if len(always_unreachable) > 20:
                print(f"      ... y {len(always_unreachable) - 20} más")
        
        # Slots más problemáticos
        print(f"\n   Slots con más problemas:")
        sorted_slots = sorted(unreachable_by_slot.items(), 
                            key=lambda x: len(x[1]), reverse=True)
        for slot, unreachable in sorted_slots[:5]:
            hour = (slot * CONFIG.slot_duration_minutes) // 60
            minute = (slot * CONFIG.slot_duration_minutes) % 60
            print(f"      Slot {slot} ({hour:02d}:{minute:02d}): {len(unreachable)} inalcanzables")
        
        return False

# 3. Ejecutar diagnóstico para las tres redes
if atocha_idx is not None:
    results = {}
    
    # Red 1990
    if 'network_1990_multi' in globals():
        print(f"\n{'█' * 80}")
        results['1990'] = diagnose_connectivity_from_station(
            network_1990_multi, atocha_idx, atocha_name, "1990",
            len(loader.stations), CONFIG.slots_per_day
        )
    else:
        print("\n⚠️ Red 1990 no encontrada en memoria")
    
    # Red 2017
    if 'network_2017_multi' in globals():
        print(f"\n{'█' * 80}")
        results['2017'] = diagnose_connectivity_from_station(
            network_2017_multi, atocha_idx, atocha_name, "2017",
            len(loader.stations), CONFIG.slots_per_day
        )
    else:
        print("\n⚠️ Red 2017 no encontrada en memoria")
    
    # Red Contrafactual
    if 'network_cf' in globals():
        print(f"\n{'█' * 80}")
        results['CF'] = diagnose_connectivity_from_station(
            network_cf, atocha_idx, atocha_name, "CONTRAFACTUAL",
            len(loader.stations), CONFIG.slots_per_day
        )
    else:
        print("\n⚠️ Red contrafactual no encontrada en memoria")
    
    # Resumen final
    print(f"\n{'=' * 80}")
    print("RESUMEN FINAL")
    print(f"{'=' * 80}")
    
    for year, is_ok in results.items():
        status = "✅ OK" if is_ok else "❌ PROBLEMAS"
        print(f"  {year}: {status}")
    
    if all(results.values()):
        print(f"\n✅✅✅ ¡TODAS LAS REDES TIENEN CONECTIVIDAD COMPLETA!")
        print(f"Si aún ves errores 'finite values', el problema está en:")
        print(f"  - Cálculo de accesibilidad agregada")
        print(f"  - Procesamiento de matrices intermedias")
        print(f"  - Código de visualización")
    else:
        print(f"\n❌ PROBLEMA CONFIRMADO: Hay estaciones inalcanzables")
        print(f"Esto explica los valores infinitos.")
        print(f"\nSoluciones:")
        print(f"  1. Verificar que _add_failsafe_connections se ejecutó")
        print(f"  2. Reiniciar kernel y ejecutar todo de nuevo")
        print(f"  3. Aumentar road_threshold_km en CONFIG")

print(f"\n{'=' * 80}")





