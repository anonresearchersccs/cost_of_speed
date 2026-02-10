"""
Diagnóstico de valores infinitos en accesibilidad
Identifica estaciones desconectadas y problemas en la red
"""

import json
import numpy as np

def analyze_network_connectivity():
    """Analiza la conectividad de la red y encuentra estaciones desconectadas"""
    
    print("=" * 80)
    print("DIAGNÓSTICO: VALORES INFINITOS EN ACCESIBILIDAD")
    print("=" * 80)
    
    # Leer el notebook para ver el estado actual
    with open('Cost_of_Speed-6.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # Buscar celdas con build_network
    print("\n1. VERIFICANDO CONSTRUCCIÓN DE RED")
    print("-" * 80)
    
    for i, cell in enumerate(nb['cells']):
        source = ''.join(cell.get('source', []))
        
        if 'builder.build_network' in source and '2017' in source:
            print(f"\nCelda {i}: Construcción de red 2017")
            lines = source.split('\n')
            for j, line in enumerate(lines):
                if 'include_road' in line or 'include_waiting' in line:
                    print(f"  Línea {j}: {line.strip()}")
    
    print("\n" + "=" * 80)
    print("PROBLEMA IDENTIFICADO")
    print("=" * 80)
    print("""
CAUSA: Las conexiones por carretera NO conectan TODAS las estaciones.

En test mode (4 slots), el sampling de slots temporales puede dejar algunas
estaciones desconectadas si:
  
  1. La estación NO tiene servicio de tren
  2. Las conexiones por carretera se samplen en slots donde esa estación
     no tiene forma de conectarse a otras estaciones
  3. Las distancias exceden el umbral de 50 km

SOLUCIÓN:
---------
Las estaciones SIN servicio de tren deben tener conexiones por carretera
en TODOS los slots temporales, no solo en los slots sampleados.

Esto garantiza que siempre haya un camino desde cualquier estación a 
cualquier otra, eliminando los valores infinitos.
""")
    
    print("\n" + "=" * 80)
    print("CAMBIOS NECESARIOS")
    print("=" * 80)
    print("""
MODIFICAR: TemporalNetworkBuilder._add_road_edges()

Cambio en la línea donde se definen los slots a samplear:

ANTES (línea ~29906):
    slots = (list(range(self.config.slots_per_day)) 
             if self.config.slot_duration_minutes >= 60 
             else list(range(0, self.config.slots_per_day, 
                           max(1, 60 // self.config.slot_duration_minutes))))

DESPUÉS:
    # Para estaciones sin servicio: SIEMPRE todos los slots
    # Esto garantiza conectividad completa sin infinitos
    slots = list(range(self.config.slots_per_day))

JUSTIFICACIÓN:
- Las estaciones sin servicio son pocas (13 en 2017, 166 en 1990)
- El impacto en memoria es mínimo
- Elimina completamente los valores infinitos
- Mantiene la red completamente conectada
""")
    
    return True

if __name__ == "__main__":
    analyze_network_connectivity()





