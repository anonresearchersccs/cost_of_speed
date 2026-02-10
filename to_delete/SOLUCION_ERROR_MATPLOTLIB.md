# Solución: ValueError en Matplotlib

## Error Actual

```python
ValueError: need at least one array to concatenate
```

Este error ocurre en `matplotlib` al intentar calcular bounding boxes de figuras con **anotaciones que tienen valores infinitos**.

---

## 🔍 Paso 1: Verificar Estado de Redes

**Ejecuta esto primero:**

```python
# ¿Las redes se construyeron correctamente?
for name in ['network_1990_multi', 'network_2017_multi', 'network_cf']:
    if name in globals():
        net = globals()[name]
        edges = net.nnz if hasattr(net, 'nnz') else 0
        print(f"{name}: {edges:,} edges")
    else:
        print(f"{name}: NO encontrada")
```

**Resultado esperado:**
```
network_1990_multi: ~55,000 edges (test) o ~300,000 (full)
network_2017_multi: ~55,000 edges (test) o ~300,000 (full)
network_cf: ~55,000 edges (test) o ~300,000 (full)
```

---

## Escenario A: Pocas Edges (~18,000)

**Problema:** Redes sin failsafe

**Solución:**
1. Kernel → Restart & Clear Output
2. Cell → Run All
3. Esperar completar

---

## Escenario B: Edges Correctas (~55,000)

**Problema:** Infinitos se introducen en cálculos posteriores o visualizaciones

### Solución: Añadir Filtrado de Infinitos

**Opción 1: Fix Rápido en Visualizaciones**

Antes de las celdas de visualización, añadir:

```python
# FIX: Filtrar infinitos en visualizaciones
import numpy as np

def safe_savefig(fig, filepath, **kwargs):
    """Guardar figura sin bbox_inches si falla"""
    try:
        fig.savefig(filepath, bbox_inches='tight', **kwargs)
        print(f"✓ Guardado: {filepath}")
    except (ValueError, RuntimeError) as e:
        print(f"⚠️ Error con bbox_inches, intentando sin él...")
        kwargs_clean = {k:v for k,v in kwargs.items() if k != 'bbox_inches'}
        fig.savefig(filepath, **kwargs_clean)
        print(f"✓ Guardado: {filepath}")

# Reemplazar todas las llamadas:
# fig.savefig(...) → safe_savefig(fig, ...)
```

**Opción 2: Filtrar Datos Antes de Visualizar**

```python
# Antes de crear visualizaciones con datos de accesibilidad:

# Filtrar infinitos de diccionarios
def clean_dict(data_dict):
    """Elimina valores infinitos de diccionario"""
    return {k: v for k, v in data_dict.items() if np.isfinite(v)}

# Uso:
accessibility_1990_clean = clean_dict(accessibility_1990)
accessibility_2017_clean = clean_dict(accessibility_2017)

# Luego usar *_clean en las visualizaciones
```

**Opción 3: Fix Global para Matplotlib**

Añadir al inicio del notebook (después de imports):

```python
# Configuración matplotlib para evitar errores con bbox_inches
import matplotlib
matplotlib.rcParams['savefig.bbox'] = 'standard'  # En lugar de 'tight'
```

---

## 🔍 Encontrar DÓNDE Se Introducen Infinitos

Añade verificaciones después de cada cálculo:

```python
# Después de calcular accesibilidad:
print(f"Infinitos en matriz: {np.isinf(accessibility_matrix).sum()}")
print(f"NaN en matriz: {np.isnan(accessibility_matrix).sum()}")

# Si hay infinitos, identificar qué estaciones:
if np.any(np.isinf(accessibility_matrix)):
    inf_indices = np.where(np.isinf(accessibility_matrix))
    print(f"Posiciones con infinitos: {len(inf_indices[0])}")
    # Mostrar primeras 10:
    for i in range(min(10, len(inf_indices[0]))):
        row, col = inf_indices[0][i], inf_indices[1][i]
        print(f"  A[{row}, {col}] = inf")
```

---

## 🎯 Solución Rápida (Recomendada)

**Si quieres continuar sin resolver la causa raíz:**

1. Buscar todas las líneas con `fig.savefig(...)`
2. Reemplazar con:
   ```python
   try:
       fig.savefig(..., bbox_inches='tight')
   except:
       fig.savefig(...)  # Sin bbox_inches
   ```

3. O más simple, cambiar todas a:
   ```python
   fig.savefig(filepath, dpi=300)  # Sin bbox_inches='tight'
   ```

---

## 📊 Verificar Después del Fix

Después de aplicar el fix, la celda de visualización debe:

1. ✅ Completar sin errores
2. ✅ Generar las figuras
3. ⚠️ Posiblemente mostrar advertencias sobre valores filtrados
4. ✅ Guardar los archivos en Output/

---

## 💡 Resumen

| Si ves... | Significa... | Solución... |
|-----------|-------------|-------------|
| ~18,000 edges | Redes mal construidas | Restart & Run All |
| ~55,000 edges + error matplotlib | Visualización con infinitos | Filtrar o quitar bbox_inches |
| Error en cálculo antes de viz | Infinitos en procesamiento | Añadir verificaciones |

---

**El fix más rápido:** Quitar `bbox_inches='tight'` de todas las llamadas a `savefig()`.

**El fix correcto:** Filtrar valores infinitos antes de visualizar.

**El fix definitivo:** Asegurar que las redes tienen failsafe y NO generan infinitos desde el principio.





