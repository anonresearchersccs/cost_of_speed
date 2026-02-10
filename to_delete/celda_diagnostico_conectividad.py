# ============================================================================
# 🔍 DIAGNÓSTICO DE CONECTIVIDAD DE REDES TEMPORALES
# ============================================================================
# Añade esta celda después de construir network_1990_multi y network_2017_multi
# para verificar si hay estaciones con accesibilidad infinita y por qué.

print("\n" + "="*80)
print("🔍 DIAGNÓSTICO DE CONECTIVIDAD Y ACCESIBILIDAD INFINITA")
print("="*80)

def diagnose_network_connectivity(network, stations, schedule_df, year, distance_matrix, config):
    """
    Diagnostica conectividad de la red temporal e identifica estaciones
    con accesibilidad infinita.
    
    Parameters
    ----------
    network : scipy.sparse matrix
        Red temporal construida
    stations : DataFrame
        Datos de estaciones
    schedule_df : DataFrame
        Horarios del año
    year : int
        Año analizado
    distance_matrix : ndarray
        Matriz de distancias entre estaciones
    config : AnalysisConfig
        Configuración del análisis
        
    Returns
    -------
    dict
        Diccionario con estadísticas de conectividad
    """
    n_stations = len(stations)
    station_to_idx = {row['Leo']: idx for idx, row in stations.iterrows()}
    idx_to_station = {idx: row['Leo'] for idx, row in stations.iterrows()}
    
    # 1. Identificar estaciones con servicio ferroviario
    stations_with_rail = set(schedule_df['DepStat'].unique()) | set(schedule_df['ArrStat'].unique())
    stations_without_rail = set(stations['Leo'].values) - stations_with_rail
    
    print(f"\n📊 ESTADÍSTICAS DE SERVICIO ({year})")
    print(f"  • Total estaciones: {n_stations}")
    print(f"  • Con servicio ferroviario: {len(stations_with_rail)}")
    print(f"  • Sin servicio ferroviario: {len(stations_without_rail)}")
    
    # 2. Test de alcanzabilidad desde todas las estaciones
    print(f"\n🔍 PRUEBA DE ALCANZABILIDAD")
    print(f"  Calculando alcanzabilidad desde todas las estaciones...")
    
    unreachable_pairs = []
    unreachable_destinations = {}  # Cuenta cuántas veces cada destino es inalcanzable
    
    # Test desde todas las estaciones (o muestra si hay muchas)
    n_test = min(50, n_stations)  # Probar primeras 50 estaciones
    
    for origin_idx in range(n_test):
        origin_node = origin_idx * config.slots_per_day  # Slot 0 como punto de partida
        
        try:
            distances = dijkstra(
                network,
                indices=origin_node,
                directed=True,
                limit=config.max_path_length,
                return_predecessors=False
            )
        except Exception as e:
            print(f"  ⚠ Error calculando desde estación {origin_idx}: {e}")
            continue
        
        # Verificar accesibilidad a cada destino
        for dest_idx in range(n_stations):
            if dest_idx == origin_idx:
                continue
            
            # Obtener mínima distancia a través de todos los time slots de destino
            dest_nodes = slice(
                dest_idx * config.slots_per_day,
                (dest_idx + 1) * config.slots_per_day
            )
            min_dist = distances[dest_nodes].min()
            
            if np.isinf(min_dist):
                geo_dist = distance_matrix[origin_idx, dest_idx]
                origin_leo = idx_to_station[origin_idx]
                dest_leo = idx_to_station[dest_idx]
                
                unreachable_pairs.append({
                    'origin_idx': origin_idx,
                    'dest_idx': dest_idx,
                    'origin_leo': origin_leo,
                    'dest_leo': dest_leo,
                    'geo_distance_km': geo_dist,
                    'origin_has_rail': origin_leo in stations_with_rail,
                    'dest_has_rail': dest_leo in stations_with_rail
                })
                
                # Contar destinos inalcanzables
                if dest_leo not in unreachable_destinations:
                    unreachable_destinations[dest_leo] = 0
                unreachable_destinations[dest_leo] += 1
    
    # 3. Análisis de resultados
    total_pairs_tested = n_test * (n_stations - 1)
    n_unreachable = len(unreachable_pairs)
    pct_unreachable = (n_unreachable / total_pairs_tested * 100) if total_pairs_tested > 0 else 0
    
    print(f"\n📈 RESULTADOS")
    print(f"  • Pares OD probados: {total_pairs_tested:,}")
    print(f"  • Pares inalcanzables: {n_unreachable:,} ({pct_unreachable:.2f}%)")
    
    if n_unreachable > 0:
        print(f"\n  ⚠ ADVERTENCIA: Se encontraron pares OD con accesibilidad INFINITA")
        
        # Mostrar destinos más problemáticos
        print(f"\n  🎯 Destinos más problemáticos (inalcanzables desde múltiples orígenes):")
        sorted_dests = sorted(unreachable_destinations.items(), key=lambda x: x[1], reverse=True)
        
        for dest_leo, count in sorted_dests[:10]:
            dest_idx = station_to_idx[dest_leo]
            dest_info = stations.iloc[dest_idx]
            dest_name = dest_info.get('name', f'Estación {dest_leo}')
            has_rail = dest_leo in stations_with_rail
            rail_status = "CON servicio" if has_rail else "SIN servicio"
            
            # Encontrar distancia mínima a cualquier estación con servicio
            if not has_rail:
                min_dist_to_rail = np.inf
                for rail_leo in stations_with_rail:
                    if rail_leo in station_to_idx:
                        rail_idx = station_to_idx[rail_leo]
                        dist = distance_matrix[dest_idx, rail_idx]
                        if 0 < dist < min_dist_to_rail:
                            min_dist_to_rail = dist
                
                print(f"    • {dest_name} (Leo: {dest_leo}): inalcanzable desde {count}/{n_test} orígenes")
                print(f"      - {rail_status} ferroviario")
                print(f"      - Distancia a estación más cercana con servicio: {min_dist_to_rail:.1f} km")
                if min_dist_to_rail > config.road_threshold_km:
                    print(f"      ⚠ Causa probable: Distancia > threshold de carretera ({config.road_threshold_km} km)")
            else:
                print(f"    • {dest_name} (Leo: {dest_leo}): inalcanzable desde {count}/{n_test} orígenes")
                print(f"      - {rail_status} ferroviario (¿problema de circularidad temporal?)")
        
        # Mostrar algunos ejemplos de pares problemáticos
        print(f"\n  📋 Ejemplos de pares OD inalcanzables:")
        for pair in unreachable_pairs[:5]:
            origin_info = stations.iloc[pair['origin_idx']]
            dest_info = stations.iloc[pair['dest_idx']]
            
            origin_name = origin_info.get('name', f"Est. {pair['origin_leo']}")
            dest_name = dest_info.get('name', f"Est. {pair['dest_leo']}")
            
            print(f"    {origin_name} → {dest_name}:")
            print(f"      - Distancia geográfica: {pair['geo_distance_km']:.1f} km")
            print(f"      - Origen {'CON' if pair['origin_has_rail'] else 'SIN'} servicio ferroviario")
            print(f"      - Destino {'CON' if pair['dest_has_rail'] else 'SIN'} servicio ferroviario")
            
            if pair['geo_distance_km'] > config.road_threshold_km:
                print(f"      ⚠ Distancia > threshold ({config.road_threshold_km} km)")
    else:
        print(f"  ✅ Todas las estaciones probadas son mutuamente alcanzables")
    
    # 4. Recomendaciones
    if n_unreachable > 0:
        print(f"\n💡 RECOMENDACIONES:")
        
        # Verificar si es problema de threshold
        max_dist_unreachable = max([p['geo_distance_km'] for p in unreachable_pairs 
                                    if not p['dest_has_rail']])
        
        if max_dist_unreachable > config.road_threshold_km:
            print(f"  1. Considerar aumentar 'road_threshold_km' de {config.road_threshold_km} a {int(max_dist_unreachable)+10} km")
            print(f"     (Esto permitiría conectar estaciones actualmente aisladas)")
        
        # Verificar estaciones muy remotas
        very_remote = [d for d, c in unreachable_destinations.items() 
                      if c > n_test * 0.5]  # Inalcanzable desde >50% de orígenes
        
        if very_remote:
            print(f"  2. Las siguientes estaciones son muy remotas y podrían excluirse del análisis:")
            for dest_leo in very_remote[:5]:
                dest_idx = station_to_idx[dest_leo]
                dest_info = stations.iloc[dest_idx]
                dest_name = dest_info.get('name', f'Est. {dest_leo}')
                print(f"     - {dest_name} (Leo: {dest_leo})")
        
        print(f"  3. Alternativamente, filtrar pares OD con accesibilidad infinita en visualizaciones:")
        print(f"     accessibility_valid = accessibility[np.isfinite(accessibility)]")
    
    return {
        'n_stations': n_stations,
        'n_with_rail': len(stations_with_rail),
        'n_without_rail': len(stations_without_rail),
        'n_pairs_tested': total_pairs_tested,
        'n_unreachable': n_unreachable,
        'pct_unreachable': pct_unreachable,
        'unreachable_pairs': unreachable_pairs,
        'problematic_destinations': unreachable_destinations
    }


# ============================================================================
# EJECUTAR DIAGNÓSTICO PARA AMBOS AÑOS
# ============================================================================

print("\n" + "="*80)
print("DIAGNÓSTICO AÑO 1990")
print("="*80)
results_1990 = diagnose_network_connectivity(
    network_1990_multi,
    loader.stations,
    loader.schedules[1990],
    1990,
    loader.distance_matrix,
    CONFIG
)

print("\n\n" + "="*80)
print("DIAGNÓSTICO AÑO 2017")
print("="*80)
results_2017 = diagnose_network_connectivity(
    network_2017_multi,
    loader.stations,
    loader.schedules[2017],
    2017,
    loader.distance_matrix,
    CONFIG
)

# ============================================================================
# COMPARACIÓN ENTRE AÑOS
# ============================================================================

print("\n\n" + "="*80)
print("📊 COMPARACIÓN 1990 vs 2017")
print("="*80)

print(f"\nEstaciones con servicio ferroviario:")
print(f"  1990: {results_1990['n_with_rail']}")
print(f"  2017: {results_2017['n_with_rail']}")
print(f"  Cambio: {results_2017['n_with_rail'] - results_1990['n_with_rail']:+d} estaciones")

print(f"\nPares OD con accesibilidad infinita:")
print(f"  1990: {results_1990['n_unreachable']:,} ({results_1990['pct_unreachable']:.2f}%)")
print(f"  2017: {results_2017['n_unreachable']:,} ({results_2017['pct_unreachable']:.2f}%)")

if results_1990['n_unreachable'] > 0 or results_2017['n_unreachable'] > 0:
    print(f"\n⚠ IMPACTO EN EL ANÁLISIS:")
    print(f"  Los pares OD con accesibilidad infinita deben ser filtrados o excluidos")
    print(f"  para evitar distorsiones en las métricas agregadas.")
    print(f"\n  Código sugerido para filtrar:")
    print(f"  ```python")
    print(f"  # En cálculos de accesibilidad promedio")
    print(f"  valid_access = accessibility[np.isfinite(accessibility) & (accessibility > 0)]")
    print(f"  mean_access = valid_access.mean()")
    print(f"  ```")
else:
    print(f"\n✅ No hay problemas de conectividad. Todas las estaciones son alcanzables.")

print("\n" + "="*80)

# Guardar resultados para análisis posterior
analysis_results['connectivity_diagnostics'] = {
    1990: results_1990,
    2017: results_2017
}

print(f"\n✓ Resultados de diagnóstico guardados en analysis_results['connectivity_diagnostics']")

