# 🔍 Diagnóstico Rápido: Celda de Atocha

## ⚡ Uso Rápido

### 1. Abrir Archivo

```
CELDA_DIAGNOSTICO_INSERTAR.txt
```

### 2. Copiar TODO el código (líneas 13 hasta el final)

### 3. En Jupyter:
- Crear NUEVA celda después de construir redes
- PEGAR el código
- EJECUTAR

### 4. Leer resultado

---

## 📊 Interpretación

### Si ves esto: ✅

```
✅✅✅ ¡TODAS LAS REDES TIENEN CONECTIVIDAD COMPLETA!
```

→ **Red está bien**
→ Infinitos están en OTRO lugar (cálculos o visualizaciones)

### Si ves esto: ❌

```
❌ PROBLEMA DETECTADO:
   Estaciones inalcanzables: 23 de 844
```

→ **Red tiene problemas**
→ Failsafe NO se ejecutó
→ **Solución:** Kernel → Restart Kernel, luego Run All

---

## 🎯 ¿Qué hace?

Verifica si desde Atocha puedes llegar a:
- ✅ TODAS las estaciones (845)
- ✅ En TODOS los horarios (4 slots en test)
- ✅ En 1990, 2017 y contrafactual

**Si alguna falla → ahí están los infinitos**

---

## ⏱️ Tiempo

- Insertar celda: 30 segundos
- Ejecutar: 30 segundos
- Leer resultado: 30 segundos

**Total: ~2 minutos**

---

## 📁 Archivos

1. **`CELDA_DIAGNOSTICO_INSERTAR.txt`** ← Copiar de aquí
2. **`COMO_USAR_DIAGNOSTICO.md`** ← Instrucciones detalladas
3. **`celda_diagnostico_atocha.py`** ← Versión Python standalone

---

**Este diagnóstico te dirá con 100% certeza dónde está el problema.**





