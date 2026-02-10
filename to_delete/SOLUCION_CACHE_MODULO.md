# ✅ Solución: IndexError por Caché de Módulo

## 🐛 El Problema

El error persiste:
```
IndexError: index 427 is out of bounds for axis 0 with size 100
```

**PERO** el archivo `src/analysis/counterfactual_builder.py` **YA ESTÁ CORREGIDO**.

---

## 🔍 Diagnóstico

**Causa**: Python tiene el módulo `counterfactual_builder` en **caché en memoria**.

Cuando ejecutaste la celda 41:
```python
from analysis.counterfactual_builder import CounterfactualBuilder
```

Python cargó el módulo en memoria. Aunque arreglé el archivo, **Python sigue usando la versión vieja en caché**.

---

## ✅ SOLUCIÓN (3 opciones)

### Opción 1: RELOAD del Módulo (Rápida - 30 segundos)

**Añade esta celda JUSTO DESPUÉS de la Celda 41**:

```python
# ============================================================================
# RELOAD COUNTERFACTUAL MODULE (after fixes)
# ============================================================================

import importlib
import sys

# Force reload of the module
if 'analysis.counterfactual_builder' in sys.modules:
    importlib.reload(sys.modules['analysis.counterfactual_builder'])
    print("✓ Counterfactual module reloaded (latest version)")
else:
    print("✓ Module not yet loaded")

# Re-import to get latest version
from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig

print("✓ Using latest CounterfactualBuilder with IndexError fix")
```

Luego ejecuta desde esta celda hacia adelante.

---

### Opción 2: Restart Kernel (Estándar - 2 minutos)

```
1. Kernel → Restart
2. Run All
```

Esto limpia toda la memoria de Python y recarga todos los módulos.

---

### Opción 3: Restart Python Completamente (Si Options 1-2 fallan)

```
1. Cerrar el notebook
2. Cerrar VS Code/Jupyter
3. Reabrir
4. Run All
```

---

## 🎯 RECOMENDACIÓN

**Usa Opción 1** (añadir celda de reload):
- Más rápido
- No pierdes el estado de otras variables
- Específico para este módulo

---

## 📝 Código para Añadir

**Nueva celda entre 41 y 43**:

```python
# RELOAD: Force Python to use latest version of counterfactual_builder.py
import importlib
import sys

if 'analysis.counterfactual_builder' in sys.modules:
    importlib.reload(sys.modules['analysis.counterfactual_builder'])
    from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig
    print("✓ Module reloaded - using latest version with fixes")
else:
    from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig
    print("✓ Module loaded")

print("  IndexError fix: reset_index() applied in build_enhanced_schedule")
```

---

## 🔬 Verificación

El archivo `src/analysis/counterfactual_builder.py` tiene:

**Línea 286-289**:
```python
# Reset index to ensure alignment with optimal_additional array
df_routes_reset = df_routes.reset_index(drop=True)

for idx, row in df_routes_reset.iterrows():
    n_add = int(optimal_additional[idx])  # ✅ CORRECTO
```

El error dice línea 286:
```python
for idx, row in df_routes.iterrows():  # ❌ VERSIÓN VIEJA
```

→ Python usa caché. Solución: reload.

---

## ✅ Ejecuta Esto

**AHORA MISMO, en una celda nueva después de celda 41**:

```python
import importlib, sys
if 'analysis.counterfactual_builder' in sys.modules:
    importlib.reload(sys.modules['analysis.counterfactual_builder'])
from analysis.counterfactual_builder import CounterfactualBuilder, CounterfactualConfig
print("✓ Reloaded")
```

**Luego ejecuta celda 43** (contrafactual).

Debería funcionar sin IndexError.

