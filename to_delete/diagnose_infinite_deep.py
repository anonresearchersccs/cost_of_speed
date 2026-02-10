"""
Diagnóstico profundo de valores infinitos
Identifica EXACTAMENTE qué estaciones tienen accesibilidad infinita y por qué
"""

import numpy as np
import pandas as pd
from pathlib import Path

def deep_diagnosis():
    print("=" * 80)
    print("DIAGNÓSTICO PROFUNDO: VALORES INFINITOS")
    print("=" * 80)
    
    # Cargar datos
    data_dir = Path('Data')
    
    # 1. Cargar estaciones
    stations_file = data_dir / 'Stations_Data.csv'
    if not stations_file.exists():
        print(f"\n[ERROR] No se encuentra {stations_file}")
        return
    
    stations = pd.read_csv(stations_file)
    print(f"\n1. ESTACIONES")
    print(f"   Total estaciones: {len(stations)}")
    
    # 2. Cargar matriz de distancias
    dist_file = data_dir / 'distance_matrix_stations.npy'
    if not dist_file.exists():
        print(f"\n[ERROR] No se encuentra {dist_file}")
        return
    
    distances = np.load(dist_file)
    print(f"\n2. MATRIZ DE DISTANCIAS")
    print(f"   Shape: {distances.shape}")
    print(f"   Min distance: {distances[distances > 0].min():.2f} km")
    print(f"   Max distance: {distances.max():.2f} km")
    print(f"   Valores infinitos: {np.isinf(distances).sum()}")
    
    # 3. Analizar aislamiento de estaciones
    print(f"\n3. ANÁLISIS DE AISLAMIENTO (umbral 50 km)")
    print("=" * 80)
    
    threshold_km = 50.0
    isolated_stations = []
    
    for i in range(len(stations)):
        # Contar vecinos dentro de 50 km
        neighbors_50km = np.sum((distances[i, :] > 0) & (distances[i, :] <= threshold_km))
        
        if neighbors_50km == 0:
            station_name = stations.iloc[i].get('name', f'Station_{i}')
            leo_code = stations.iloc[i].get('Leo', i)
            
            # Encontrar vecino más cercano
            nearest_dist = distances[i, distances[i, :] > 0].min() if np.any(distances[i, :] > 0) else np.inf
            
            isolated_stations.append({
                'Index': i,
                'Leo': leo_code,
                'Name': station_name,
                'Nearest_km': nearest_dist,
                'Neighbors_50km': neighbors_50km
            })
    
    if isolated_stations:
        print(f"\n⚠️ ENCONTRADAS {len(isolated_stations)} ESTACIONES AISLADAS")
        print(f"   (Sin vecinos dentro de 50 km)")
        print("\n" + "-" * 80)
        
        df_isolated = pd.DataFrame(isolated_stations)
        df_isolated = df_isolated.sort_values('Nearest_km', ascending=False)
        
        print(f"\n{'Index':<6} {'Leo':<6} {'Nearest(km)':<12} {'Name':<40}")
        print("-" * 80)
        
        for _, row in df_isolated.head(20).iterrows():
            print(f"{row['Index']:<6} {row['Leo']:<6} {row['Nearest_km']:<12.1f} {row['Name']:<40}")
        
        if len(df_isolated) > 20:
            print(f"\n... y {len(df_isolated) - 20} estaciones más")
    else:
        print("\n✓ No hay estaciones completamente aisladas (todas tienen al menos 1 vecino <50km)")
    
    # 4. Cargar horarios para ver qué estaciones tienen servicio
    print(f"\n4. SERVICIO DE TREN")
    print("=" * 80)
    
    schedule_2017 = data_dir / 'Updated_Schedule_2017.csv'
    if schedule_2017.exists():
        sched = pd.read_csv(schedule_2017)
        stations_with_service = set(sched['DepStat'].unique()) | set(sched['ArrStat'].unique())
        
        print(f"   Estaciones con servicio en 2017: {len(stations_with_service)}")
        print(f"   Estaciones sin servicio: {len(stations) - len(stations_with_service)}")
        
        # De las estaciones aisladas, ¿cuántas tienen servicio?
        if isolated_stations:
            isolated_leo_codes = [s['Leo'] for s in isolated_stations]
            isolated_with_service = sum(1 for leo in isolated_leo_codes if leo in stations_with_service)
            isolated_without_service = len(isolated_stations) - isolated_with_service
            
            print(f"\n   De las {len(isolated_stations)} estaciones aisladas:")
            print(f"      - Con servicio de tren: {isolated_with_service}")
            print(f"      - Sin servicio de tren: {isolated_without_service}")
    
    # 5. SOLUCIÓN PROPUESTA
    print(f"\n5. SOLUCIÓN PROPUESTA")
    print("=" * 80)
    
    if isolated_stations:
        max_distance = max(s['Nearest_km'] for s in isolated_stations)
        print(f"""
PROBLEMA IDENTIFICADO:
----------------------
Hay {len(isolated_stations)} estaciones más allá de 50 km de cualquier otra estación.
La estación más aislada está a {max_distance:.1f} km de su vecino más cercano.

SOLUCIONES POSIBLES:
--------------------

OPCIÓN 1 (RECOMENDADA): Aumentar umbral de carretera
   - Cambiar road_threshold_km de 50.0 a {max(100.0, max_distance + 10):.0f} km
   - Esto garantiza que TODAS las estaciones estén conectadas
   - Justificación metodológica: carreteras secundarias en España permiten 
     conexiones de larga distancia (aunque lentas)

OPCIÓN 2: Filtrar estaciones aisladas del análisis
   - Excluir las {len(isolated_stations)} estaciones sin conectividad razonable
   - Documentar en paper como limitación de cobertura de datos
   - Menos satisfactorio metodológicamente

OPCIÓN 3: Conexión especial para estaciones muy aisladas
   - Conectar solo estaciones aisladas a su vecino MÁS cercano (sin límite)
   - Mantener 50 km para el resto
   - Preserva eficiencia computacional

IMPLEMENTACIÓN RECOMENDADA:
---------------------------
Modificar TemporalNetworkBuilder para incluir "conexiones de último recurso":

def _add_emergency_road_connections(self, matrix, dist_matrix):
    \"\"\"
    Conecta estaciones completamente aisladas a su vecino más cercano.
    Garantiza que no queden valores infinitos.
    \"\"\"
    # Identificar estaciones sin vecinos < 50km
    # Conectar cada una a su vecino más cercano (sin límite de distancia)
""")
    else:
        print("""
NO HAY ESTACIONES AISLADAS FÍSICAMENTE.

Si todavía hay infinitos, el problema puede estar en:
1. Kernel no reiniciado después del fix
2. Problemas en el cálculo de accesibilidad (no en construcción de red)
3. Conexiones temporales que no cubren todos los horarios

VERIFICAR:
- ¿Se reinició el kernel después de aplicar el fix?
- ¿Los errores aparecen en qué visualización específicamente?
""")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    deep_diagnosis()

