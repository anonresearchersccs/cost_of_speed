# ✅ Solución: NameError 'analysis_results' not defined

## 🐛 El Error

```
NameError: name 'analysis_results' is not defined
```

**Causa**: Estás ejecutando la celda 43 (contrafactual) sin haber ejecutado las celdas anteriores que definen `analysis_results`.

---

## ✅ SOLUCIÓN

### Opción 1: Ejecutar en Orden Correcto (Recomendada)

**Debes ejecutar TODAS las celdas desde el principio**:

```
1. Kernel → Restart
2. Run All
```

O ejecutar celdas en orden:
```
Celda 1  → CONFIG
Celda 2  → Matplotlib config
Celda 3  → Imports
...
Celda 25 → Aquí se define analysis_results = {}
...
Celda 42 → Reload counterfactual module
Celda 43 → Contrafactual analysis (usa analysis_results)
```

---

### Opción 2: Inicializar Manualmente (Temporal)

Si solo quieres probar el contrafactual rápidamente, añade al inicio de la celda 43:

```python
# Temporal: inicializar si no existe
if 'analysis_results' not in globals():
    analysis_results = {}
    print("⚠ analysis_results initialized (run full notebook for complete analysis)")
```

---

## 🎯 RECOMENDACIÓN

**Usa Opción 1** - Ejecutar el notebook completo:

```
Kernel → Restart & Run All
```

Esto garantiza:
- ✅ Todas las variables definidas correctamente
- ✅ Datos cargados (loader.schedules, etc.)
- ✅ Redes construidas (network_1990_multi, network_2017_multi)
- ✅ NetworkAnalyzer con resultados
- ✅ analysis_results con todos los análisis previos

**Tiempo**: 10-15 minutos en test mode

---

## 📋 Orden de Dependencias

La celda 43 (contrafactual) necesita:

| Variable | Definida en | Necesaria para |
|----------|-------------|----------------|
| `loader` | Celda ~4 | Datos (schedules, stations, distances) |
| `builder` | Celda ~25 | TemporalNetworkBuilder |
| `network_2017_multi` | Celda ~25 | Comparación |
| `analyzer` | Celda ~25 | _schemes_cache con esquemas 1990/2017 |
| `temporal_calc` | Celda 1 | Esquemas temporales |
| `analysis_results` | Celda ~25 | Almacenar resultados |
| `CONFIG` | Celda 1 | Configuración |

**Todas estas** deben ejecutarse ANTES de la celda 43.

---

## ✅ HAZLO AHORA

```
1. Kernel → Restart & Run All
2. Espera 10-15 minutos
3. Todo debería funcionar sin errores
```

El IndexError ya está corregido, solo necesitas ejecutar en el orden correcto.

