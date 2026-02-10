# 🔧 Instrucciones: Identificar y Solucionar Error de Matplotlib

## 📍 Identificar la Celda Problemática

El error de matplotlib viene de una celda específica. Para identificarla:

### **Método 1: Ejecutar Celda por Celda** (Recomendado)

1. **Reinicia el kernel**: `Kernel → Restart`

2. **Ejecuta una celda a la vez**:
   - Celda 1 (CONFIG) → Enter
   - Celda 2 (Imports con safe_savefig) → Enter
   - Celda 3 → Enter
   - ...continúa...

3. **Cuando aparezca el error**:
   - Anota el **número de celda** (aparece en el error como "Cell In[X]")
   - **Dime ese número** y arreglaré esa celda específicamente

---

### **Método 2: Información del Error**

Mira tu error - dice:
```
Cell In[25], line 74
```

Pero el stack trace muestra que el error real viene de una celda ANTERIOR que tiene una visualización.

**¿Qué celda se ejecutó justo ANTES de la celda 25?**
- Probablemente celda 2, 3, o 4 (visualizaciones iniciales)

---

## 🚀 Solución Temporal: Saltar Visualizaciones

Si quieres que el análisis continúe sin detenerse en visualizaciones:

### Añade al Principio (Celda 1, después de imports):

```python
# TEMPORAL: Ejecutar análisis sin visualizaciones
SKIP_VISUALIZATIONS = True  # Cambiar a False cuando quieras generar figuras
```

Luego, en cada celda de visualización, añade:

```python
if not SKIP_VISUALIZATIONS:
    # ... código de visualización ...
    fig, ax = plt.subplots(...)
    # ...
else:
    print("⚠ Visualization skipped (SKIP_VISUALIZATIONS=True)")
```

---

## 🎯 Solución Específica por Celda

### Si el Error es en Celda 2 o 3 (Temporal Weighting Schemes):

El problema podría ser que en `mode='test'` hay solo 4 slots pero la visualización espera más.

**Arreglo**:
```python
# Al inicio de la celda de visualización
if CONFIG.slots_per_day < 12:
    print("⚠ Skipping visualization - insufficient time slots in test mode")
    print("  Switch to mode='full' to generate this figure")
else:
    # ... código de visualización original ...
```

---

### Si el Error es en Otra Celda:

**Dime el número exacto de celda** y la arreglaré específicamente.

---

## ✅ Solución Ya Implementada

He añadido en la Celda 1:
- ✅ `safe_savefig()` - función helper para guardar figuras sin errores
- ✅ Warnings de matplotlib silenciados

Esto ayudará con errores de savefig, pero no con plt.show().

---

## 🚀 ACCIÓN INMEDIATA

**Opción A** (Identificar la celda):
```
1. Restart Kernel
2. Ejecutar celdas 1, 2, 3, 4... una por una
3. Cuando falle, anotarme el número
4. Arreglaré esa celda
```

**Opción B** (Saltar visualizaciones):
```python
# En celda 1, añadir:
SKIP_VISUALIZATIONS = True

# Luego Run All
# El análisis se ejecutará, visualizaciones se saltarán
```

**Opción C** (Cambiar a modo que funcione):
```python
# A veces el error solo ocurre en test mode con pocos slots
# Probar con more slots:
CONFIG = AnalysisConfig(mode='test')
CONFIG.slots_per_day = 24  # En lugar de 4
CONFIG.slot_duration_minutes = 60  # En lugar de 360
```

---

## 💬 Dime

**¿Qué número de celda causa el error?**

Mira en el error original - debería decir algo como:
```
Cell In[X], line Y
```

Donde X es el número de celda que se estaba ejecutando.

Con ese número puedo arreglar la celda específica inmediatamente.

---

## 📝 Mientras Tanto

Para que el análisis PRINCIPAL continúe (sin visualizaciones):

### Solución Ultra-Rápida:

Añade esto justo después de la celda 1:

```python
# TEMPORAL: Saltar todas las visualizaciones para debug
import matplotlib
matplotlib.use('Agg')  # Backend sin display
```

Esto hará que el análisis se ejecute completo, solo que las figuras no se mostrarán (pero sí se guardarán en Output/).

Luego, cuando sepamos qué celda falla, la arreglo y vuelves a ejecutar con visualizaciones.

---

¿Qué opción prefieres? ¿O prefieres decirme qué celda específica falla?

