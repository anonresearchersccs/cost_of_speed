# Cómo Usar la Celda de Diagnóstico

## Objetivo

Esta celda verifica **exhaustivamente** si desde Madrid-Atocha se puede llegar a **TODAS** las estaciones en **TODOS** los slots temporales, para las tres redes (1990, 2017, contrafactual).

Te dirá exactamente:
- ✅ Qué redes están OK
- ❌ Qué redes tienen problemas
- 🔍 Qué estaciones son inalcanzables
- ⏰ En qué horarios fallan las conexiones

---

## Paso 1: Insertar la Celda

### Opción A: Crear Nueva Celda en Jupyter

1. Abrir `Cost_of_Speed-6.ipynb` en Jupyter
2. Ir a una celda **DESPUÉS** de donde se construyen las redes
   - Buscar donde dice `network_2017_multi = builder.build_network(...)`
   - Crear celda nueva DESPUÉS de eso
3. Copiar TODO el código de `CELDA_DIAGNOSTICO_INSERTAR.txt`
4. Pegar en la nueva celda
5. Ejecutar la celda

### Opción B: Usar el Script Python

También puedes ejecutar directamente:
```bash
# Primero ejecuta el notebook hasta construir las redes
# Luego en una celda nueva:
exec(open('celda_diagnostico_atocha.py').read())
```

---

## Paso 2: Ejecutar y Leer Resultados

### Resultado Esperado (SI TODO ESTÁ BIEN)

```
================================================================================
DIAGNÓSTICO: CONECTIVIDAD DESDE MADRID-ATOCHA
================================================================================

✓ Atocha encontrada:
  Índice: 34
  Leo: 34
  Nombre: Chamartín

████████████████████████████████████████████████████████████████████████████████
RED: 1990
Desde: Chamartín (índice 34)
================================================================================

Dimensiones de red:
  Estaciones: 845
  Slots temporales: 4
  Nodos temporales: 3,380
  Edges en matriz: 55,662

────────────────────────────────────────────────────────────────────────────────
RESULTADOS:
────────────────────────────────────────────────────────────────────────────────
✅ ¡PERFECTO! Desde Chamartín se puede llegar a TODAS las estaciones
   en TODOS los slots temporales (4 slots)

[... similar para 2017 y CF ...]

================================================================================
RESUMEN FINAL
================================================================================
  1990: ✅ OK
  2017: ✅ OK
  CF: ✅ OK

✅✅✅ ¡TODAS LAS REDES TIENEN CONECTIVIDAD COMPLETA!
```

### Resultado SI HAY PROBLEMAS

```
❌ PROBLEMA DETECTADO:
   Estaciones inalcanzables: 23 de 844
   Slots problemáticos: 2 de 4

   Estaciones NUNCA alcanzables (desde ningún slot):
   ⚠️ 15 estaciones NUNCA alcanzables:
      - Estación Remota 1 (Leo: 123)
      - Estación Remota 2 (Leo: 456)
      ... etc ...

   Slots con más problemas:
      Slot 0 (00:00): 23 inalcanzables
      Slot 2 (12:00): 18 inalcanzables
```

---

## Paso 3: Interpretar Resultados

### Caso 1: Todo OK (✅✅✅)

Si ves `¡TODAS LAS REDES TIENEN CONECTIVIDAD COMPLETA!`:

→ **El problema NO está en construcción de red**
→ Los infinitos están en otro lugar:
  - Cálculo de accesibilidad agregada
  - Transformaciones de matrices
  - Código de visualización

**Acción:**
1. Buscar en el código donde se calculan métricas agregadas
2. Añadir `print(np.isinf(matriz).sum())` después de cada transformación
3. Identificar dónde aparecen los infinitos

### Caso 2: Hay Estaciones Inalcanzables (❌)

Si ves `PROBLEMA DETECTADO: Hay estaciones inalcanzables`:

→ **El problema SÍ está en construcción de red**
→ El método failsafe no se ejecutó correctamente

**Acciones:**
1. **Verificar que el kernel se reinició:**
   - Kernel → Restart Kernel
   - Los cambios en Cell 24 NO se aplican sin reiniciar

2. **Verificar que failsafe se ejecutó:**
   - En el output de construcción de red debe decir:
     `Added X failsafe connections`
   - Si NO lo dice → el kernel no se reinició

3. **Re-ejecutar desde el principio:**
   - Kernel → Restart Kernel
   - Cell → Run All
   - Esperar a que termine

4. **Ejecutar diagnóstico de nuevo:**
   - Volver a ejecutar esta celda
   - Verificar resultados

---

## Paso 4: Si Sigue Fallando

Si después de reiniciar kernel y re-ejecutar TODO, la celda de diagnóstico todavía muestra estaciones inalcanzables:

### Solución Temporal: Aumentar Umbral

Editar Cell 1 (CONFIG):

```python
# ANTES:
CONFIG = AnalysisConfig(mode='test')

# DESPUÉS:
CONFIG = AnalysisConfig(
    mode='test',
    road_threshold_km=100.0  # ← Aumentar de 50 a 100
)
```

Esto conectará estaciones más remotas.

### Verificar Matriz de Distancias

Puede haber estaciones con distancias infinitas en la matriz base:

```python
# Añadir en una celda:
import numpy as np
dist_matrix = loader.distance_matrix

print(f"Distancias infinitas: {np.isinf(dist_matrix).sum()}")
print(f"Distancias cero (diagonal): {(dist_matrix == 0).sum()}")
print(f"Max distancia finita: {dist_matrix[np.isfinite(dist_matrix)].max():.1f} km")
```

---

## Información Técnica

### Qué Hace la Celda

1. **Encuentra Atocha** (o Chamartín) en la lista de estaciones
2. **Para cada red** (1990, 2017, CF):
   - **Para cada slot de salida** (0, 1, 2, 3 en test mode):
     - Ejecuta Dijkstra desde (Atocha, slot)
     - Verifica si puede llegar a cada destino
     - Registra estaciones inalcanzables
3. **Reporta resultados** detallados

### Tiempo de Ejecución

- Test mode (4 slots): ~10-30 segundos por red
- Full mode (288 slots): ~5-10 minutos por red

### Recursos

- Usa Dijkstra (scipy)
- Memoria: ~50-200 MB por red
- CPU: Un solo core

---

## Resumen

| Paso | Acción | Tiempo |
|------|--------|--------|
| 1 | Insertar celda en notebook | 1 min |
| 2 | Ejecutar celda | 30 seg |
| 3 | Leer resultados | 1 min |
| 4 | Actuar según resultados | Variable |

**Total: ~3-5 minutos para diagnosticar completamente**

---

**Este diagnóstico te dirá con certeza si el problema está en la construcción de red o en otro lugar.**





