"""
Translate Temporal Analysis Section from Spanish to English
============================================================

This script translates all Spanish text in the temporal analysis sections
of the notebook (cells 61-66 approximately) to English.
"""

import json
import re

# Translation dictionary
TRANSLATIONS = {
    # Headers
    "ANALISIS TEMPORAL DE GESTION FERROVIARIA": "TEMPORAL RAILWAY OPERATIONS ANALYSIS",
    "España 1990 vs 2017": "Spain 1990 vs 2017",
    "Resolucion temporal": "Temporal resolution",
    "slots/dia": "slots/day",
    "Figuras optimized for analisis completo de patterns operational": "Figures optimized for complete operational patterns analysis",
    
    # Section headers
    "CELL 61: HEADER Y PREPARACION DE DATOS TEMPORALES": "CELL 61: HEADER AND TEMPORAL DATA PREPARATION",
    "BATERIA DE FIGURAS PARA ANALISIS TEMPORAL COMPLETE": "BATTERY OF FIGURES FOR COMPLETE TEMPORAL ANALYSIS",
    "CELL 62: FIGURA 1 - PATRONES TEMPORALES DIARIOS": "CELL 62: FIGURE 1 - DAILY TEMPORAL PATTERNS",
    "CELL 64: FIGURA 3 - ANALISIS DE FRECUENCIAS": "CELL 64: FIGURE 3 - FREQUENCY ANALYSIS",
    "CELL 65: FIGURA 4 - ANALISIS DE PICOS DE TRAFICO": "CELL 65: FIGURE 4 - TRAFFIC PEAK ANALYSIS",
    "CELL 66: FIGURA 5 - ANALISIS DE EFICIENCIA TEMPORAL": "CELL 66: FIGURE 5 - TEMPORAL EFFICIENCY ANALYSIS",
    
    # Figure titles and labels
    "FIGURA 5: ANALISIS DE EFICIENCIA TEMPORAL DE LA RED": "FIGURE 5: TEMPORAL EFFICIENCY ANALYSIS OF THE NETWORK",
    "Métrica de Efficiency": "Efficiency Metric",
    "Métricas de Efficiency Temporal": "Temporal Efficiency Metrics",
    "Utilization\\nTemporal": "Temporal\\nUtilization",
    "Densidad\\nServicios": "Service\\nDensity",
    "Dispersión\\nTemporal": "Temporal\\nDispersion",
    "Coverage\\nHoraria": "Time\\nCoverage",
    "Distribución de Actividad by Slot": "Activity Distribution by Slot",
    "Ranking de Slots (by actividad)": "Slot Ranking (by activity)",
    "Number de Services": "Number of Services",
    "slots más activos": "most active slots",
    "Temporal Profile Suavizado": "Smoothed Temporal Profile",
    "Services (smoothed)": "Services (smoothed)",
    "Índice de concentration temporal by franjas": "Temporal concentration index by bands",
    "Concentration Temporal by Bands": "Temporal Concentration by Time Bands",
    "Métricas de Variabilidad": "Variability Metrics",
    "Métrica de Variabilidad": "Variability Metric",
    "Métricas de Variabilidad Temporal": "Temporal Variability Metrics",
    "Métricas de Frequency Agregadas": "Aggregate Frequency Metrics",
    "Métrica": "Metric",
    "Valor": "Value",
    
    # Variables and computations
    "Procesar datos de schedules for analisis temporal": "Process schedule data for temporal analysis",
    "Calculate métricas de eficiencia temporal": "Calculate temporal efficiency metrics",
    "Utilization temporal de la red": "Temporal network utilization",
    "slots with servicio": "slots with service",
    "Densidad de services by slot activo": "Service density per active slot",
    "Dispersión temporal": "Temporal dispersion",
    "Coverage temporal": "Temporal coverage",
    "horas with al menos un servicio": "hours with at least one service",
    "Comparación de métricas de eficiencia": "Comparison of efficiency metrics",
    "Top 50 slots más activos": "Top 50 most active slots",
    "Evolución de la actividad a lo largo del día": "Activity evolution throughout the day",
    "Smooth las curvas for mejor visualización": "Smooth curves for better visualization",
    "Dividir en 6 franjas de 4 horas": "Divide into 6 bands of 4 hours",
    "Cerrar el círculo": "Close the circle",
    "Save métricas for el resumen": "Save metrics for summary",
    
    # Console messages
    "Temporal data processed correctly": "Temporal data processed correctly",
    "Generating Figure 1: Daily Temporal Patterns": "Generating Figure 1: Daily Temporal Patterns",
    "Generating Figure 3: Service Frequency Analysis": "Generating Figure 3: Service Frequency Analysis",
    "Generating Figure 4: Traffic Peak Analysis": "Generating Figure 4: Traffic Peak Analysis",
    "Generating Figure 5: Temporal Efficiency Analysis": "Generating Figure 5: Temporal Efficiency Analysis",
    
    # Summary messages
    "EFICIENCIA TEMPORAL:": "TEMPORAL EFFICIENCY:",
    "Utilization temporal": "Temporal utilization",
    "Coverage horaria": "Time coverage",
    "Analysis de frequencies": "Frequency analysis",
    "Analysis de picos y capacidad": "Traffic peak and capacity analysis",
    "Efficiency temporal": "Temporal efficiency",
    
    # Warnings
    "WARNING: ANALISIS TEMPORAL GRANULAR SOLO DISPONIBLE EN MODO 'FULL'": "WARNING: GRANULAR TEMPORAL ANALYSIS ONLY AVAILABLE IN 'FULL' MODE",
    "ANALISIS TEMPORAL DE GESTION FERROVIARIA": "TEMPORAL RAILWAY OPERATIONS ANALYSIS",
}

def translate_notebook(input_file='Cost_of_Speed-3.ipynb', 
                      output_file='Cost_of_Speed-3_translated.ipynb'):
    """
    Translate Spanish text in notebook to English.
    """
    print("="*70)
    print("TRANSLATING TEMPORAL ANALYSIS SECTION")
    print("="*70)
    
    # Load notebook
    print(f"\n[1/3] Loading notebook: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        notebook = json.load(f)
    
    print(f"  [OK] Loaded {len(notebook['cells'])} cells")
    
    # Translate
    print(f"\n[2/3] Translating Spanish text to English...")
    translations_applied = 0
    
    for cell_idx, cell in enumerate(notebook['cells']):
        if cell['cell_type'] in ['code', 'markdown']:
            # Join source lines
            if isinstance(cell['source'], list):
                source = ''.join(cell['source'])
            else:
                source = cell['source']
            
            original_source = source
            
            # Apply translations
            for spanish, english in TRANSLATIONS.items():
                if spanish in source:
                    source = source.replace(spanish, english)
                    translations_applied += 1
            
            # Update cell if changed
            if source != original_source:
                # Split back into lines preserving original structure
                if isinstance(cell['source'], list):
                    cell['source'] = source.splitlines(keepends=True)
                else:
                    cell['source'] = source
    
    print(f"  [OK] Applied {translations_applied} translations")
    
    # Save translated notebook
    print(f"\n[3/3] Saving translated notebook: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1, ensure_ascii=False)
    
    print(f"  [OK] Saved successfully")
    
    print("\n" + "="*70)
    print("TRANSLATION COMPLETE")
    print("="*70)
    print(f"\nOriginal: {input_file}")
    print(f"Translated: {output_file}")
    print(f"Translations applied: {translations_applied}")
    
    return output_file

if __name__ == "__main__":
    # Translate the notebook
    output = translate_notebook()
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("\n1. Review translated notebook")
    print("2. If satisfactory, replace original:")
    print(f"   mv {output} Cost_of_Speed-3.ipynb")
    print("\n3. Or keep both and test translated version first")
    print("\n" + "="*70)


