"""
Celda para verificar si el builder tiene los métodos failsafe y emergency
Copia y pega en una celda del notebook
"""

print("=" * 80)
print("VERIFICANDO VERSIÓN DE TemporalNetworkBuilder EN MEMORIA")
print("=" * 80)

# Verificar si la clase existe
if 'TemporalNetworkBuilder' not in globals():
    print("\n❌ ERROR: TemporalNetworkBuilder NO está definida en memoria")
    print("   Solución: Ejecutar Cell 24 primero")
else:
    print("\n✓ TemporalNetworkBuilder encontrada")
    
    # Verificar métodos
    builder_class = globals()['TemporalNetworkBuilder']
    
    methods_to_check = {
        '_add_train_edges': 'Básico (train)',
        '_add_waiting_edges': 'Básico (waiting)',
        '_add_direct_road_connections': 'Básico (direct road)',
        '_add_road_edges': 'Fix 2 (targeted road)',
        '_add_emergency_connections': 'Fix 3 (emergency)',
        '_add_failsafe_connections': 'Fix 4 (FAILSAFE) 🔥',
    }
    
    print("\nMétodos disponibles:")
    print("-" * 80)
    
    missing = []
    for method_name, description in methods_to_check.items():
        has_method = hasattr(builder_class, method_name)
        status = "✓" if has_method else "✗"
        print(f"  {status} {method_name:30s} [{description}]")
        if not has_method:
            missing.append(method_name)
    
    print("-" * 80)
    
    if len(missing) == 0:
        print("\n✅ ¡PERFECTO! Todos los métodos están presentes")
        print("   El builder tiene TODOS los fixes (incluyendo failsafe)")
    else:
        print(f"\n❌ PROBLEMA: Faltan {len(missing)} métodos:")
        for method in missing:
            print(f"   - {method}")
        print("\nEsto significa que Cell 24 NO se ejecutó después de los cambios.")
        print("\nSOLUCIÓN:")
        print("  1. Ir a Cell 24")
        print("  2. Ejecutar esa celda (Shift+Enter)")
        print("  3. Ejecutar esta celda de nuevo para verificar")
    
    # Verificar si build_network llama a failsafe
    import inspect
    try:
        build_method = getattr(builder_class, 'build_network')
        source = inspect.getsource(build_method)
        
        print("\n" + "=" * 80)
        print("VERIFICANDO build_network():")
        print("=" * 80)
        
        checks = {
            '_add_emergency_connections': 'Emergency connections',
            '_add_failsafe_connections': 'Failsafe connections (CRÍTICO)',
        }
        
        for method_call, desc in checks.items():
            if method_call in source:
                print(f"  ✓ Llama a {desc}")
            else:
                print(f"  ✗ NO llama a {desc}")
    except:
        print("\n⚠️ No se pudo inspeccionar build_network()")

print("\n" + "=" * 80)





