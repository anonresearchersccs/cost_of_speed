# ✅ Corrección: IndexError en CounterfactualBuilder

## 🐛 Error Encontrado

```
IndexError: index 427 is out of bounds for axis 0 with size 100
```

**Ubicación**: `src/analysis/counterfactual_builder.py`, línea 287

**Causa**: 
- `df_routes` tiene índices del DataFrame original (0-N, con gaps)
- `optimal_additional` es un array de solo 100 elementos (top 100 rutas)
- Al iterar con `iterrows()`, el índice puede ser 427, pero `optimal_additional[427]` no existe

---

## ✅ Solución Aplicada

### Cambio 1: build_enhanced_schedule (línea 286-289)

**ANTES**:
```python
for idx, row in df_routes.iterrows():
    n_add = int(optimal_additional[idx])  # ❌ idx puede ser > 99
```

**DESPUÉS**:
```python
# Reset index to ensure alignment with optimal_additional array
df_routes_reset = df_routes.reset_index(drop=True)

for idx, row in df_routes_reset.iterrows():
    n_add = int(optimal_additional[idx])  # ✅ idx siempre 0-99
```

---

### Cambio 2: build_counterfactual - cálculo de coste (línea 396-398)

**ANTES**:
```python
for idx, row in df_routes.iterrows():
    additional = optimal_additional[idx] if idx < len(optimal_additional) else 0  # ⚠️ Parche
```

**DESPUÉS**:
```python
df_routes_reset = df_routes.reset_index(drop=True)
for idx, row in df_routes_reset.iterrows():
    additional = optimal_additional[idx]  # ✅ Sin necesidad de parche
```

---

## 🔍 Explicación Técnica

### Por Qué Ocurría:

```python
# Cuando hacemos nlargest(), el DataFrame mantiene índices originales:
df_all = pd.DataFrame({...}, index=range(1000))  # Índices 0-999
df_top = df_all.nlargest(100, 'value')            # Puede tener índices [5, 427, 89, ...]

# El array de optimización tiene tamaño 100:
optimal_additional = np.array([...])  # shape: (100,)

# Al iterar:
for idx, row in df_top.iterrows():
    print(idx)  # Puede imprimir: 5, 427, 89, ... (índices originales)
    optimal_additional[idx]  # ❌ Error cuando idx > 99
```

### La Solución:

```python
# Resetear índices a 0, 1, 2, ..., 99
df_top_reset = df_top.reset_index(drop=True)

# Ahora iterar garantiza índices 0-99:
for idx, row in df_top_reset.iterrows():
    print(idx)  # Siempre: 0, 1, 2, ..., 99
    optimal_additional[idx]  # ✅ Siempre válido
```

---

## ✅ Estado

**Bug corregido en 2 ubicaciones:**
- ✅ Línea 286-289: `build_enhanced_schedule`
- ✅ Línea 396-398: Cálculo de coste en `build_counterfactual`

**Archivo modificado**: `src/analysis/counterfactual_builder.py`

---

## 🚀 EJECUTA AHORA

El error está corregido. Ejecuta el notebook de nuevo:

```
1. Guarda todos los archivos (Ctrl+S)
2. Kernel → Restart
3. Run Cells hasta la celda 43 (contrafactual)
```

**Debería ejecutarse sin errores ahora.**

---

## 📊 Salida Esperada

```
COUNTERFACTUAL: Enhanced Conventional Rail
======================================================================
Budget: €3.00 billion/year
Priority routes identified: 100

Service classification (1990 base):
  Express: X routes
  Regional: Y routes
  Slow: Z routes

Optimizing service allocation...

Building enhanced schedule...
  ✓ Processing 100 routes... (sin IndexError)

✓ Counterfactual successfully built:
  Base services (1990): XXXX
  Added services: YYYY
  Budget used: €X.XXB (XX.X%)
```

**Sin IndexError** ✅

---

¡El bug está corregido! Ejecuta el notebook ahora.

