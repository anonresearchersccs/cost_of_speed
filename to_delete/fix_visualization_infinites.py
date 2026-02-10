"""
FIX: Filtrar infinitos en visualizaciones
==========================================

El problema: Las visualizaciones reciben datos con valores infinitos,
matplotlib falla al calcular bounding boxes.

Solución: Añadir filtrado de infinitos antes de cada visualización.

Copia y pega estas funciones ANTES de las celdas de visualización.
"""

import numpy as np
import matplotlib.pyplot as plt

def filter_infinite_values(data_dict, verbose=True):
    """
    Filtra valores infinitos de diccionarios de datos para visualización.
    
    Parameters
    ----------
    data_dict : dict
        Diccionario {node_id: value}
    verbose : bool
        Mostrar estadísticas de filtrado
        
    Returns
    -------
    dict
        Diccionario filtrado sin infinitos
    """
    original_count = len(data_dict)
    filtered_dict = {k: v for k, v in data_dict.items() 
                    if np.isfinite(v)}
    removed_count = original_count - len(filtered_dict)
    
    if verbose and removed_count > 0:
        print(f"  ⚠️ Filtrados {removed_count} valores infinitos/NaN de {original_count}")
    
    return filtered_dict


def safe_plot_metric_on_map(G, metric_dict, ax, title, cmap='viridis', 
                            vmin=None, vmax=None, metric_name='Metric'):
    """
    Versión segura de plot_metric_on_map que filtra infinitos.
    
    Reemplaza las llamadas a plot_metric_on_map con esta función.
    """
    # Filtrar infinitos
    metric_dict_clean = filter_infinite_values(metric_dict, verbose=True)
    
    if len(metric_dict_clean) == 0:
        ax.text(0.5, 0.5, f"No hay datos finitos para {title}", 
               ha='center', va='center', transform=ax.transAxes)
        return
    
    # Extraer valores y nodos
    values = list(metric_dict_clean.values())
    
    # Calcular vmin/vmax si no se proporcionan
    if vmin is None:
        vmin = np.min(values)
    if vmax is None:
        vmax = np.max(values)
    
    # Asegurar que vmin y vmax son finitos
    if not np.isfinite(vmin):
        vmin = 0
    if not np.isfinite(vmax):
        vmax = 1
    
    # Dibujar nodos con color según métrica
    node_colors = [metric_dict_clean.get(node, vmin) for node in G.nodes()]
    
    # Verificar que todos los colores son finitos
    node_colors = [c if np.isfinite(c) else vmin for c in node_colors]
    
    try:
        # Obtener posiciones de nodos
        pos = nx.get_node_attributes(G, 'pos')
        
        # Verificar que las posiciones son finitas
        pos_clean = {k: v for k, v in pos.items() 
                    if np.all(np.isfinite(v))}
        
        if len(pos_clean) == 0:
            ax.text(0.5, 0.5, f"No hay posiciones válidas para {title}", 
                   ha='center', va='center', transform=ax.transAxes)
            return
        
        # Dibujar
        nx.draw_networkx_nodes(G, pos_clean, node_color=node_colors, 
                              cmap=cmap, vmin=vmin, vmax=vmax, 
                              node_size=50, ax=ax)
        
        # Dibujar edges (solo si las posiciones existen)
        edges_to_draw = [(u, v) for u, v in G.edges() 
                        if u in pos_clean and v in pos_clean]
        if edges_to_draw:
            nx.draw_networkx_edges(G, pos_clean, edgelist=edges_to_draw, 
                                  alpha=0.3, ax=ax)
        
        ax.set_title(title, fontsize=10)
        ax.axis('off')
        
        # Colorbar
        sm = plt.cm.ScalarMappable(cmap=cmap, 
                                   norm=plt.Normalize(vmin=vmin, vmax=vmax))
        sm.set_array([])
        plt.colorbar(sm, ax=ax, label=metric_name, fraction=0.046, pad=0.04)
        
    except Exception as e:
        print(f"  ⚠️ Error al dibujar {title}: {e}")
        ax.text(0.5, 0.5, f"Error: {str(e)[:50]}", 
               ha='center', va='center', transform=ax.transAxes)


def safe_savefig(fig, filepath, **kwargs):
    """
    Versión segura de savefig que maneja errores de bbox_inches.
    
    Reemplaza fig.savefig(...) con safe_savefig(fig, ...)
    """
    try:
        # Intentar con bbox_inches='tight'
        fig.savefig(filepath, bbox_inches='tight', **kwargs)
        print(f"✓ Guardado: {filepath}")
    except (ValueError, RuntimeError) as e:
        print(f"⚠️ Error con bbox_inches='tight': {e}")
        try:
            # Intentar sin bbox_inches
            kwargs_no_bbox = {k: v for k, v in kwargs.items() 
                            if k != 'bbox_inches'}
            fig.savefig(filepath, **kwargs_no_bbox)
            print(f"✓ Guardado (sin tight bbox): {filepath}")
        except Exception as e2:
            print(f"✗ No se pudo guardar {filepath}: {e2}")


# Función helper para filtrar matrices de accesibilidad
def filter_accessibility_matrix(A_matrix):
    """
    Filtra valores infinitos de una matriz de accesibilidad.
    Reemplaza infinitos con NaN para que no afecten visualizaciones.
    
    Parameters
    ----------
    A_matrix : ndarray
        Matriz de accesibilidad (puede tener infinitos)
        
    Returns
    -------
    ndarray
        Matriz con infinitos reemplazados por NaN
    """
    A_clean = A_matrix.copy()
    inf_mask = ~np.isfinite(A_clean)
    n_inf = inf_mask.sum()
    
    if n_inf > 0:
        print(f"  ⚠️ Encontrados {n_inf} valores infinitos/NaN en matriz")
        print(f"     Reemplazándolos con NaN para visualización")
        A_clean[inf_mask] = np.nan
    
    return A_clean


print("✓ Funciones de filtrado de infinitos cargadas")
print("\nUso:")
print("  1. Antes de plot_metric_on_map() → usar safe_plot_metric_on_map()")
print("  2. Antes de fig.savefig() → usar safe_savefig(fig, ...)")
print("  3. Antes de procesar matrices → usar filter_accessibility_matrix()")





