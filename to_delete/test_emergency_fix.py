"""
Test para verificar si _add_emergency_connections funciona correctamente
"""

from scipy.sparse import dok_matrix

# Simular la detección de estaciones aisladas
def test_detection():
    # Crear una matriz pequeña para testing
    n_stations = 10
    n_slots = 4
    n_nodes = n_stations * n_slots
    
    matrix = dok_matrix((n_nodes, n_nodes), dtype=int)
    
    # Añadir algunas conexiones para la estación 0
    matrix[0, 1] = 1
    matrix[0, 2] = 1
    
    # La estación 5 queda sin conexiones
    # (solo tiene self-loop si acaso)
    
    print("Testing isolated station detection...")
    print(f"Matrix shape: {matrix.shape}")
    print(f"Matrix nnz: {matrix.nnz}")
    
    # Método 1: getrow (puede fallar en DOK)
    print("\nMétodo 1: matrix.getrow()")
    for station_idx in range(n_stations):
        has_outgoing = False
        for slot in range(n_slots):
            node = station_idx * n_slots + slot
            row = matrix.getrow(node)
            if row.nnz > 0:
                has_outgoing = True
                break
        print(f"  Station {station_idx}: has_outgoing = {has_outgoing}")
    
    # Método 2: Convertir a CSR primero
    print("\nMétodo 2: matrix.tocsr().getrow()")
    matrix_csr = matrix.tocsr()
    for station_idx in range(n_stations):
        has_outgoing = False
        for slot in range(n_slots):
            node = station_idx * n_slots + slot
            row = matrix_csr.getrow(node)
            if row.nnz > 0:
                has_outgoing = True
                break
        print(f"  Station {station_idx}: has_outgoing = {has_outgoing}")
    
    # Método 3: Verificar directamente en DOK
    print("\nMétodo 3: Verificar keys en DOK")
    for station_idx in range(n_stations):
        has_outgoing = False
        for slot in range(n_slots):
            node = station_idx * n_slots + slot
            # Verificar si hay alguna clave (i, j) donde i == node
            for key in matrix.keys():
                if key[0] == node:
                    has_outgoing = True
                    break
            if has_outgoing:
                break
        print(f"  Station {station_idx}: has_outgoing = {has_outgoing}")

if __name__ == "__main__":
    test_detection()





