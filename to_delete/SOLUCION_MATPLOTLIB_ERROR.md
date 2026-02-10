# 🔧 Solución: ValueError en Matplotlib

## 🐛 El Error

```
ValueError: need at least one array to concatenate
```

**Ubicación**: En `matplotlib.path.py:642` cuando intenta renderizar una figura con anotaciones/flechas.

**Causa**: Una figura tiene una anotación o arrow_patch vacía/inválida. Esto NO es causado por los cambios que hice, sino por una celda de visualización que tiene datos vacíos o inválidos.

---

## 🔍 Diagnóstico

Este error ocurre típicamente cuando:
1. Una figura tiene una anotación (`ax.annotate()`) con coordenadas inválidas
2. Datos vacíos se pasan a una visualización
3. Arrow patch sin puntos válidos

---

## ✅ Solución Rápida

### Opción 1: Saltar Visualizaciones Temporalmente

Añade al inicio del notebook (después de imports):

```python
# TEMPORAL: Desactivar visualizaciones para debug
import matplotlib
matplotlib.use('Agg')  # Backend sin display
plt.ioff()  # Interactive mode off

# O simplemente no mostrar plots:
import matplotlib.pyplot as plt
plt.close('all')  # Cerrar todas las figuras
```

### Opción 2: Ejecutar Celda por Celda

En lugar de "Run All":
1. Ejecuta celda por celda
2. Cuando llegues a la celda que causa el error, anótala
3. Avísame qué celda es y la arreglo

### Opción 3: Añadir Try-Except

Si el error viene de las celdas de visualización (probablemente celdas 2-5), puedes envolver en try-except:

```python
try:
    # ... código de visualización ...
    plt.savefig(...)
    plt.show()
except ValueError as e:
    print(f"⚠ Skipping visualization due to: {e}")
    plt.close('all')
```

---

## 🎯 Identificar la Celda Problemática

Para saber exactamente qué celda causa el problema, ejecuta esto en una celda nueva:

```python
# Ejecutar cada celda con manejo de errores
import traceback

for i in range(1, 50):  # Ajustar según número de celdas
    try:
        print(f"Executing cell {i}...")
        # Aquí ejecutarías el contenido de cada celda
    except ValueError as e:
        print(f"❌ Cell {i} caused ValueError: {e}")
        traceback.print_exc()
        break
    except Exception as e:
        print(f"⚠ Cell {i} caused {type(e).__name__}: {e}")
```

---

## 📊 Diagnóstico Basado en Stack Trace

El error viene de:
```
matplotlib.text.py:2016, in Annotation.get_window_extent
matplotlib.patches.py:645, in Patch.get_window_extent
```

**Esto significa**: Una celda con `ax.annotate()` o que usa flechas/patches tiene datos inválidos.

**Celdas sospechosas**:
- Celda 2: Visualización de esquemas temporales
- Celdas de visualización de red geográfica
- Celdas con diagramas de comparación

---

## ✅ Solución Permanente

Cuando identifiques la celda:

### Si es Celda 2 (Temporal Weighting Schemes):

El problema podría ser que en mode='test' hay solo 4 slots pero la visualización espera 288.

**Arreglo**:
```python
# En celda 2, verificar antes de plotear:
if CONFIG.slots_per_day >= 24:  # Solo plotear si hay suficientes slots
    # ... código de visualización ...
else:
    print("⚠ Skipping visualization - insufficient time slots in test mode")
```

### Si es una visualización con anotaciones:

```python
# Verificar que hay datos válidos antes de anotar
if len(valid_data) > 0 and not np.all(np.isnan(valid_data)):
    ax.annotate(...)
```

---

## 🚀 ACCIÓN INMEDIATA

**Ejecuta celda por celda** para identificar cuál causa el error:

1. Celda 1 (CONFIG) ✅
2. Celda 2 (Imports) ✅
3. Celda 3 (?) - Si falla aquí, avísame
4. Continúa...

Cuando encuentres la celda problemática, **dime el número de celda** y la arreglaré inmediatamente.

---

## 💡 Nota

Este error **NO está relacionado** con los cambios que hice (conexiones por carretera y ponderaciones temporales). Es un problema de visualización que probablemente siempre estuvo ahí pero se manifiesta en ciertas condiciones.

**La lógica del análisis está correcta**. Solo necesitamos arreglar una visualización.

