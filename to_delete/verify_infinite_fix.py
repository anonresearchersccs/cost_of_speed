"""
Verificación del fix para valores infinitos en accesibilidad
"""

import json

def verify_infinite_fix():
    """Verifica que el fix para valores infinitos está aplicado"""
    
    print("=" * 80)
    print("VERIFICACION: FIX VALORES INFINITOS")
    print("=" * 80)
    
    # Leer notebook
    with open('Cost_of_Speed-6.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    # Encontrar celda con TemporalNetworkBuilder
    builder_cell_idx = None
    for i, cell in enumerate(nb['cells']):
        source = ''.join(cell.get('source', []))
        if 'class TemporalNetworkBuilder:' in source:
            builder_cell_idx = i
            builder_source = source
            break
    
    if builder_cell_idx is None:
        print("\n[ERROR] No se encontro TemporalNetworkBuilder")
        return False
    
    print(f"\nTemporalNetworkBuilder encontrado en celda {builder_cell_idx}")
    print("-" * 80)
    
    # Verificar cambios en _add_road_edges
    checks = {
        "_add_road_edges usa todos los slots": 
            "slots = list(range(self.config.slots_per_day))  # ALL slots" in builder_source,
        
        "_add_road_edges tiene comentario critico":
            "CRITICAL: Use ALL slots for stations without service" in builder_source,
        
        "_add_direct_road_connections modo-aware":
            "if self.config.slots_per_day <= 12:" in builder_source,
        
        "_add_direct_road_connections comentario critico":
            "CRITICAL: Use adaptive sampling with minimum" in builder_source,
        
        "No usa sampling problematico en _add_road_edges":
            "60 // self.config.slot_duration_minutes" not in builder_source.split("def _add_road_edges")[1].split("def ")[0] if "def _add_road_edges" in builder_source else False
    }
    
    print("\nVerificando cambios:")
    print("-" * 80)
    
    all_pass = True
    for check_name, result in checks.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status}: {check_name}")
        all_pass = all_pass and result
    
    print("-" * 80)
    
    if all_pass:
        print("\n*** TODOS LOS CHECKS PASARON! ***")
        print("\nEl fix esta correctamente aplicado.")
        print("\nProximos pasos:")
        print("  1. Abrir Cost_of_Speed-6.ipynb en Jupyter")
        print("  2. Kernel -> Restart Kernel")
        print("  3. Cell -> Run All")
        print("\nResultado esperado:")
        print("  - NO mas errores 'posx and posy should be finite values'")
        print("  - Todas las visualizaciones funcionan correctamente")
        print("  - Valores finitos en todas las matrices de accesibilidad")
    else:
        print("\n*** ALGUNOS CHECKS FALLARON ***")
        print("\nEl fix puede no estar completamente aplicado.")
        print("Revisa FIX_INFINITE_ACCESSIBILITY_VALUES.md para mas detalles.")
    
    print("=" * 80)
    
    return all_pass

if __name__ == "__main__":
    success = verify_infinite_fix()
    exit(0 if success else 1)





