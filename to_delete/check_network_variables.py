"""
Celda para verificar qué variables de red existen en memoria
Copia y pega esto en una celda del notebook
"""

print("=" * 80)
print("VERIFICANDO VARIABLES DE RED EN MEMORIA")
print("=" * 80)

# Lista de posibles nombres de variables de red
possible_names = [
    'network_1990', 'network_1990_rail', 'network_1990_multi',
    'network_2017', 'network_2017_rail', 'network_2017_multi',
    'network_cf', 'network_counterfactual',
    'networks'  # A veces se guarda como diccionario
]

print("\nBuscando variables de red:")
print("-" * 80)

found_networks = []

for var_name in possible_names:
    if var_name in globals():
        var = globals()[var_name]
        if hasattr(var, 'nnz'):  # Es una matriz sparse
            print(f"✓ {var_name:30s} -> {var.nnz:,} edges")
            found_networks.append(var_name)
        elif isinstance(var, dict):  # Es un diccionario
            print(f"✓ {var_name:30s} -> diccionario con {len(var)} items")
            for key in var.keys():
                print(f"    {key}: {var[key].nnz:,} edges" if hasattr(var[key], 'nnz') else f"    {key}: {type(var[key])}")
            found_networks.append(var_name)
        else:
            print(f"? {var_name:30s} -> existe pero no es red (tipo: {type(var).__name__})")
    else:
        print(f"✗ {var_name:30s} -> no encontrada")

print("-" * 80)

if len(found_networks) == 0:
    print("\n❌ NO SE ENCONTRARON REDES EN MEMORIA")
    print("\nEsto significa que las celdas que construyen las redes NO se ejecutaron.")
    print("\nBuscar en el notebook celdas que contengan:")
    print("  - builder.build_network(...)")
    print("  - TemporalNetworkBuilder")
    print("\nY ejecutar esas celdas primero.")
else:
    print(f"\n✓ Encontradas {len(found_networks)} variables de red:")
    for name in found_networks:
        print(f"  - {name}")

print("=" * 80)





