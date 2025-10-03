#!/usr/bin/env python3
"""
Script to translate all Spanish text in Costos_of_Speed-2.ipynb to English.
This includes comments, plot labels, titles, and output messages.
"""

import json
import re
from pathlib import Path

# Translation dictionary (Spanish -> English)
TRANSLATIONS = {
    # Analysis terms
    "ANÁLISIS": "ANALYSIS",
    "Análisis": "Analysis",
    "análisis": "analysis",
    
    # Method terms
    "Método": "Method",
    "método": "method",
    "Métodos": "Methods",
    
    # Numbers and optimization
    "Número": "Number",
    "número": "number",
    "óptimo": "optimal",
    "Óptimo": "Optimal",
    
    # Calculation terms
    "Calcular": "Calculate",
    "calcular": "calculate",
    "Cálculo": "Calculation",
    
    # Clustering terms
    "del Codo": "Elbow",
    "método del codo": "elbow method",
    "Identificar tipologías": "Identify typologies",
    "tipologías de estaciones": "station typologies",
    
    # Time-related terms
    "Hora del Día": "Hour of Day",
    "Horas": "Hours",
    "servicios": "services",
    "Servicios": "Services",
    "suavizado": "smoothed",
    "Suavizar": "Smooth",
    
    # Figure-related
    "Generando Figura": "Generating Figure",
    "Figura": "Figure",
    "guardada": "saved",
    "Guardar": "Save",
    
    # Patterns and profiles
    "Patrones": "Patterns",
    "patrones": "patterns",
    "Perfil Temporal": "Temporal Profile",
    
    # Summary and interpretation
    "RESUMEN": "SUMMARY",
    "Resumen": "Summary",
    "INTERPRETACIÓN DE RESULTADOS": "RESULTS INTERPRETATION",
    "Interpretación": "Interpretation",
    "Resultados": "Results",
    "disponibles en": "available in",
    
    # Quality terms
    "MEJORA": "IMPROVEMENT",
    "Mejora": "Improvement",
    "mejoras": "improvements",
    "Aumento": "Increase",
    "Disminución": "Decrease",
    "Reducción": "Reduction",
    
    # Status terms
    "COMPLETO": "COMPLETE",
    "Completo": "Complete",
    "FINALIZADO": "FINISHED",
    "Finalizado": "Finished",
    
    # Concentration terms
    "Concentración": "Concentration",
    "concentración": "concentration",
    "Franjas": "Bands",
    
    # Efficiency terms
    "Eficiencia": "Efficiency",
    "Utilización": "Utilization",
    "utilización": "utilization",
    "Cobertura": "Coverage",
    "cobertura": "coverage",
    
    # Frequency terms
    "Frecuencia": "Frequency",
    "frecuencias": "frequencies",
    "Intervalo": "Interval",
    "intervalos": "intervals",
    "Regularidad": "Regularity",
    
    # Peak terms
    "Picos": "Peaks",
    "pico": "peak",
    "Pico de salidas": "Departure peak",
    "horas pico": "peak hours",
    
    # Change terms
    "Cambio": "Change",
    "cambios": "changes",
    "Cambio en": "Change in",
    
    # Description terms
    "CELDA": "CELL",
    "DEL": "OF",
    "para": "for",
    "entre": "between",
    "por": "by",
    "con": "with",
    "desde": "from",
    "hasta": "to",
    
    # Evaluation terms
    "VALORACIÓN": "ASSESSMENT",
    "Valoración": "Assessment",
    "SIGNIFICATIVA": "SIGNIFICANT",
    "significativa": "significant",
    "MIXTA": "MIXED",
    "DETERIORO": "DETERIORATION",
    
    # Indicator terms
    "indicadores": "indicators",
    "indicador": "indicator",
    "muestran": "show",
    "progreso": "progress",
    "positivo": "positive",
    
    # Additional terms
    "Estas rutas fueron omitidas del análisis": "These routes were omitted from the analysis",
    "total para análisis": "total for analysis",
    "UNIÓN": "UNION",
    "diferentes": "different",
    "clusters": "clusters",
    "Elegir": "Choose",
    "Identificación de Tipologías": "Typology Identification",
    "Estaciones": "Stations",
    "estaciones": "stations",
    
    # Data processing
    "Datos temporales procesados correctamente": "Temporal data processed correctly",
    "procesados": "processed",
    "correctamente": "correctly",
    
    # Resolution
    "Resolución temporal": "Temporal resolution",
    "Resolución": "Resolution",
    "minutos": "minutes",
    "slots/día": "slots/day",
    
    # Optimization
    "optimizadas": "optimized",
    "operacionales": "operational",
    
    # Principal indicators
    "principal": "main",
    "principales": "main",
    
    # Figure descriptions (longer phrases)
    "Análisis de Clustering de Estaciones": "Station Clustering Analysis",
    "Análisis de Frecuencias y Regularidad": "Frequency and Regularity Analysis",
    "Análisis de Picos de Tráfico": "Traffic Peak Analysis",
    "Análisis de Eficiencia Temporal": "Temporal Efficiency Analysis",
    "Análisis de Eficiencia y Concentración Temporal de la Red": "Network Temporal Efficiency and Concentration Analysis",
    "Patrones Temporales Diarios": "Daily Temporal Patterns",
    "Análisis de Frecuencias y Regularidad del Servicio Ferroviario": "Railway Service Frequency and Regularity Analysis",
    "Análisis de Picos de Tráfico y Patrones de Capacidad": "Traffic Peak and Capacity Pattern Analysis",
}


def translate_text(text: str) -> tuple:
    """
    Translate Spanish text to English using the translation dictionary.
    Preserves formatting and special characters.
    
    Returns
    -------
    tuple of (translated_text, was_changed)
    """
    result = text
    was_changed = False
    
    # Sort by length (longest first) to avoid partial replacements
    for spanish, english in sorted(TRANSLATIONS.items(), key=lambda x: -len(x[0])):
        # Skip if translation not needed
        if spanish == english:
            continue
            
        # Count occurrences before replacement
        count_before = result.count(spanish)
        
        if count_before > 0:
            # Use word boundaries for whole word replacement when appropriate
            # For phrases, just replace directly
            if ' ' in spanish or spanish.isupper():
                result = result.replace(spanish, english)
                was_changed = True
            else:
                # For single words, use regex with word boundaries
                pattern = r'\b' + re.escape(spanish) + r'\b'
                new_result = re.sub(pattern, english, result)
                if new_result != result:
                    result = new_result
                    was_changed = True
    
    return result, was_changed


def translate_notebook(input_path: Path, output_path: Path = None):
    """
    Translate a Jupyter notebook from Spanish to English.
    
    Parameters
    ----------
    input_path : Path
        Path to input notebook
    output_path : Path, optional
        Path to output notebook. If None, overwrites input.
    """
    if output_path is None:
        output_path = input_path
    
    print(f"Loading notebook: {input_path}")
    
    # Load notebook
    with open(input_path, 'r', encoding='utf-8') as f:
        notebook = json.load(f)
    
    translated_count = 0
    
    # Translate all cells
    for cell_idx, cell in enumerate(notebook['cells']):
        cell_type = cell.get('cell_type')
        
        if cell_type == 'code':
            # Translate code cell source
            if 'source' in cell:
                original_source = ''.join(cell['source'])
                translated_source, changed = translate_text(original_source)
                
                if changed:
                    translated_count += 1
                    # Split back into lines
                    cell['source'] = translated_source.splitlines(keepends=True)
                    print(f"  Cell {cell_idx+1} (code): Translated")
            
            # Translate outputs
            if 'outputs' in cell:
                for output in cell['outputs']:
                    if 'text' in output:
                        original_text = ''.join(output['text'])
                        translated_text, changed = translate_text(original_text)
                        if changed:
                            output['text'] = translated_text.splitlines(keepends=True)
                            print(f"  Cell {cell_idx+1} (output text): Translated")
                    
                    if 'data' in output and 'text/plain' in output['data']:
                        original = ''.join(output['data']['text/plain'])
                        translated, changed = translate_text(original)
                        if changed:
                            output['data']['text/plain'] = translated.splitlines(keepends=True)
                            print(f"  Cell {cell_idx+1} (output data): Translated")
        
        elif cell_type == 'markdown':
            # Translate markdown cell source
            if 'source' in cell:
                original_source = ''.join(cell['source'])
                translated_source, changed = translate_text(original_source)
                
                if changed:
                    translated_count += 1
                    cell['source'] = translated_source.splitlines(keepends=True)
                    print(f"  Cell {cell_idx+1} (markdown): Translated")
    
    # Save translated notebook
    print(f"Saving translated notebook: {output_path}")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, ensure_ascii=False, indent=1)
    
    print(f"[OK] Translation complete: {translated_count} cells modified")
    return translated_count


if __name__ == "__main__":
    import sys
    import shutil
    
    # Set UTF-8 encoding for Windows console
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    # Translate the notebook
    notebook_path = Path("Costos_of_Speed-2.ipynb")
    
    if not notebook_path.exists():
        print(f"Error: {notebook_path} not found")
        exit(1)
    
    # Create backup first
    backup_path = Path("Costos_of_Speed-2_BACKUP_BEFORE_TRANSLATION.ipynb")
    if not backup_path.exists():
        print(f"Creating backup: {backup_path}")
        shutil.copy2(notebook_path, backup_path)
    
    # Translate
    count = translate_notebook(notebook_path)
    
    print(f"\n[SUCCESS] Done! Translated {count} cells")
    print(f"   Original backed up to: {backup_path}")
    print(f"   Translated notebook: {notebook_path}")

