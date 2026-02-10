# Metodología Detallada: Escenario Contrafactual

## Pregunta de Investigación

**¿Qué habría ocurrido si España hubiera invertido los €60 mil millones del AVE en mejorar el ferrocarril convencional en lugar de construir alta velocidad?**

## Restricciones Fundamentales del Contrafactual

### 1. Red Base: Infraestructura 1990
- **NO se crean nuevas líneas** (diferencia clave vs AVE que creó corredores nuevos)
- **NO se alcanzan velocidades de alta velocidad** (300 km/h)
- **SÍ se pueden añadir servicios en rutas existentes en 1990**
- **SÍ se puede modernizar material rodante** (trenes convencionales más rápidos)
- **SÍ se puede mejorar infraestructura convencional** (electrificación, doble vía, señalización)

### 2. Topología de Red Fija
- Solo se pueden añadir servicios en pares de estaciones (i,j) que YA tenían conexión en 1990
- Mantiene estructura de paradas intermedias de 1990
- No crea conexiones directas nuevas (ej: Madrid-Barcelona sin parar en Zaragoza)

## Estado de Implementación

✅ **COMPLETAMENTE IMPLEMENTADO** en `src/analysis/counterfactual_builder.py`
- Incluye todas las restricciones metodológicas
- Parámetro β configurable para penalización temporal
- Restricciones de capacidad por tipo de vía (12/48 servicios/día)
- Clasificación de servicios (Express/Regional/Slow)
- Optimización SLSQP con restricciones de presupuesto y capacidad

## Procedimiento Paso a Paso

### PASO 1: Cuantificación de Recursos

**Inversión AVE real (1990-2017):**
- Infraestructura: ~3,100 km líneas alta velocidad
- Coste: €51-70 mil millones (euros 2017)
- Fuente: Ministerio de Fomento, Tribunal de Cuentas

**Presupuesto contrafactual:**
- Total: €60 mil millones
- Amortización: 5% anual sobre 20 años
- Disponible anual: €3 mil millones/año para operación y mejoras

### PASO 2: Modelo de Costes

**Coste por servicio adicional (anual):**
```
C_ij = (C_fixed + C_variable × d_ij) × 365 días
```

Donde:
- C_fixed = €50,000/servicio (personal, mantenimiento material)
- C_variable = €0.50/km (energía, desgaste)
- d_ij = distancia ruta en km

**Capacidad de infraestructura:**
- Vía única: máx 12 servicios/día
- Vía doble: máx 48 servicios/día
- (Límites técnicos señalización convencional 1990)

### PASO 3: Clasificación de Servicios 1990

**Identificar tipos de tren en red base:**

Para cada ruta (i,j) con servicio en 1990:
1. Extraer servicios existentes
2. Clasificar por velocidad:
   - **Rápido/Express**: velocidad > 75 km/h promedio
   - **Regional**: velocidad 55-75 km/h
   - **Lento/Cercanías**: velocidad < 55 km/h
3. Identificar paradas intermedias

### PASO 4: Optimización de Asignación

**Problema de optimización:**
```
max Σ_ij p_i × p_j × [τ_ij(f_ij)]^(-β)

sujeto a:
  Σ_ij C_ij × Δf_ij ≤ B_anual
  f_ij^{CF} = f_ij^{1990} + Δf_ij ≥ f_ij^{1990}  (mantener servicio base)
  f_ij^{CF} ≤ f_max(línea_ij)  (capacidad)
  Δf_ij > 0 solo si existe servicio en 1990  (topología fija)
```

Donde:
- Δf_ij = servicios adicionales en ruta (i,j)
- τ_ij(f) = tiempo de viaje efectivo (función de frecuencia vía esperas)
- B_anual = €3 mil millones

**Método:** Sequential Least Squares Programming (SLSQP) via scipy.optimize

### PASO 5: Construcción de Nuevos Servicios

**Para cada ruta (i,j) que recibe Δf_ij servicios adicionales:**

```python
# 1. Obtener plantilla (servicio más rápido en 1990 para esa ruta)
template = servicios_1990[(origen=i) & (destino=j)].sort_by(velocidad).first()

# 2. Mejorar tiempo de viaje (modernización material)
tiempo_viaje_nuevo = tiempo_viaje_plantilla × 0.85  # 15% reducción

# 3. Para cada servicio adicional k = 1...Δf_ij:
for k in range(Δf_ij):
    # Distribuir uniformemente en 24h
    hora_salida_nueva = (k + 1) × 24 / (f_ij^{1990} + Δf_ij)
    
    # Crear nuevo servicio:
    nuevo_servicio = {
        'DepStat': i,
        'ArrStat': j,
        'DepHour': int(hora_salida_nueva),
        'DepMin': int((hora_salida_nueva % 1) × 60),
        'TravelTime': tiempo_viaje_nuevo,
        'ArrHour': calcular_llegada(hora_salida_nueva, tiempo_viaje_nuevo),
        'ArrMin': ...,
        'Train': f'CF_{i}_{j}_{k}',
        'Type': 'Enhanced_Conventional'  # Marca como servicio contrafactual
    }
    
    # Añadir a horario contrafactual
    schedule_CF.append(nuevo_servicio)
```

**Características clave:**
1. **Mantiene topología**: solo rutas con servicio en 1990
2. **Mejora velocidad**: 15% más rápido (límite convencional mejorado)
3. **Distribución uniforme**: minimiza esperas promedio
4. **Mantiene paradas**: usa estructura de la plantilla

### PASO 6: Construcción del Grafo Temporal Contrafactual

```python
# Usar horarios mejorados
G_CF = construir_grafo_temporal(
    horarios=schedule_CF,
    estaciones=stations_1990,
    config=config_temporal  # Mismo que análisis principal
)

# Calcular accesibilidad
A_CF[i,j,t] = min_path(G_CF, origen=(i,t), destino=j)
```

**Mismo procedimiento que red actual:**
- Nodos: (estación, tiempo)
- Aristas: espera + tren + (opcional) carretera
- Algoritmo: Dijkstra para cada (i,t)

### PASO 7: Métricas de Comparación

**A. Eficiencia Agregada:**
```
E_actual = Σ_ij p_i p_j [A_2017_ij]^(-β)
E_CF = Σ_ij p_i p_j [A_CF_ij]^(-β)

Diferencia_eficiencia = (E_actual - E_CF) / E_CF × 100%
```

**B. Equidad Espacial:**
```
Gini_actual = Gini(cambios_accesibilidad_2017_vs_1990)
Gini_CF = Gini(cambios_accesibilidad_CF_vs_1990)

% estaciones_mejoradas_actual
% estaciones_mejoradas_CF
```

**C. Bienestar Social (con aversión a desigualdad):**
```
W(ε) = [Σ_i p_i × A_i^(1-ε)]^(1/(1-ε))

Evaluar para ε ∈ {0, 0.5, 1.0, 1.5, 2.0}
```

Donde:
- ε=0: solo eficiencia (utilitarismo puro)
- ε=1: balanceado
- ε=2: alta aversión a desigualdad (prioriza estaciones peor conectadas)

## Supuestos y Limitaciones

### Supuestos Clave:

1. **Mejora de velocidad = 15%**
   - Basado en: Talgo convencional (1990: ~100 km/h) vs Talgo modernizado (2017: ~120 km/h)
   - NO alcanza velocidades AVE (300 km/h)
   - Literatura: trenes convencionales modernos 15-25% más rápidos (UIC 2015)

2. **Distribución uniforme de servicios**
   - Minimiza tiempo de espera promedio
   - Contrasta con AVE real: concentración en horas punta
   - Más equitativo temporalmente

3. **Topología fija**
   - No captura que inversión convencional podría haber creado ALGUNAS rutas nuevas
   - Conservador: subestima beneficios potenciales del contrafactual

4. **Costes simplificados**
   - No captura: diferencias por orografía, necesidad de túneles/viaductos
   - No modela: mejoras de infraestructura (electrificación costosa en montaña)

### Limitaciones Reconocidas:

1. **No modela inversión en infraestructura**: se enfoca en servicios
2. **Optimización estilizada**: función objetivo simplificada
3. **Demanda endógena**: no captura que mejores servicios inducen demanda
4. **Efectos de red**: asume beneficios independientes por ruta
5. **Variación temporal**: mismo supuesto de "día representativo"

## Interpretación de Resultados

**Si E_actual > E_CF:**
→ AVE fue más eficiente en términos agregados

**Si Gini_actual > Gini_CF:**
→ AVE fue menos equitativo espacialmente

**Posible resultado:**
- AVE: alta eficiencia, baja equidad
- Contrafactual: menor eficiencia (~70-90% de AVE), mayor equidad

**Trade-off eficiencia-equidad:**
La elección entre escenarios depende de preferencias sociales sobre desigualdad (parámetro ε en función de bienestar).

## Referencias de Parámetros

- Velocidades convencionales: UIC (2015), Railway Gazette
- Costes operativos: informes RENFE, estudios sector ferroviario español
- Capacidad de infraestructura: Señalización convencional española (ADIF)
- Penalización intermodal: Wardman (2004), Small & Verhoef (2007)
- Mejora de velocidad (15%): Comparativa Talgo 1990 vs 2010-2017




