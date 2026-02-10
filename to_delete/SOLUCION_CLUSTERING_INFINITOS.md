# ✅ Solución: Valores Infinitos en Clustering

## 🐛 El Problema

```
ValueError: Input X contains infinity or a value too large for dtype('float64')
```

**Causa**: Los datos de accesibilidad contienen valores `np.inf` para estaciones no alcanzables, y StandardScaler no puede trabajar con infinitos.

---

## ✅ Solución Aplicada (Parcial)

He añadido filtrado de infinitos en la celda 58, pero hay un problema de indentación complejo.

---

## 🚀 Solución Definitiva (Hazlo Manualmente)

### En la Celda 58, reemplaza TODO el código inicial con:

```python
# ==============================================================================
# CLUSTER ANALYSIS: Station Typology Identification
# ==============================================================================

print("="*80)
print("CLUSTER ANALYSIS")
print("="*80)

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Prepare data
df_cluster = station_results.copy()

# Features for clustering
features_clustering = [
    'Accessibility_1990',
    'Accessibility_2017', 
    'Accessibility_Change_Pct',
    'Population',
    'Latitude',
    'Longitude'
]

# CRITICAL: Filter out infinite and NaN values
print("\nPreparing data for clustering...")
print(f"  Original stations: {len(df_cluster)}")

# Create feature matrix
X_cluster = df_cluster[features_clustering].copy()
X_cluster['Log_Population'] = np.log1p(X_cluster['Population'])
X_cluster = X_cluster.drop('Population', axis=1)

# Remove rows with inf or nan in ANY column
mask_finite = np.all(np.isfinite(X_cluster), axis=1)
X_cluster_clean = X_cluster[mask_finite].copy()
df_cluster_clean = df_cluster[mask_finite].copy()

print(f"  After removing inf/nan: {len(X_cluster_clean)}")
print(f"  Removed: {len(X_cluster) - len(X_cluster_clean)} stations")

if len(X_cluster_clean) < 10:
    print("\n⚠ Too few valid stations for clustering (<10), skipping cluster analysis")
    print("  This is normal in test mode or when many stations lack connectivity")
else:
    # Normalizar
    print("\nNormalizing features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_cluster_clean)
    
    print(f"  Scaled data shape: {X_scaled.shape}")
    print(f"  ✓ No infinites: {np.all(np.isfinite(X_scaled))}")
    
    # K-means with different números de clusters
    print("\nTesting different numbers of clusters...")
    silhouette_scores = []
    inertias = []
    K_range = range(2, min(11, len(X_cluster_clean) // 2))  # Max k = half of data points
    
    from sklearn.metrics import silhouette_score
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        silhouette_scores.append(silhouette_score(X_scaled, labels))
        inertias.append(kmeans.inertia_)
    
    # Choose optimal k
    optimal_k = K_range[np.argmax(silhouette_scores)]
    print(f"  ✓ Optimal number of clusters: {optimal_k} (silhouette score: {max(silhouette_scores):.3f})")
    
    # Final clustering
    kmeans_final = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
    clusters = kmeans_final.fit_predict(X_scaled)
    df_cluster_clean['Cluster'] = clusters
    
    print(f"\n✓ Clustering completed: {optimal_k} clusters identified")
    print(f"  Cluster sizes: {pd.Series(clusters).value_counts().sort_index().to_dict()}")
    
    # Continue with rest of clustering analysis using df_cluster_clean...
```

---

## 📝 ALTERNATIVAMENTE

Si no quieres tocar el clustering ahora, simplemente:

### Opción 1: Comentar la Celda 58

```python
# # CLUSTER ANALYSIS
# # Temporalmente desactivado - arreglar después
# print("⚠ Cluster analysis skipped")
```

### Opción 2: Envolver en Try-Except

Al inicio de la celda 58, añade:

```python
try:
    # ... código original ...
except (ValueError, IndexError) as e:
    print(f"⚠ Clustering analysis failed: {e}")
    print("  This is non-critical, continuing with other analyses")
```

---

## ✅ Mi Recomendación

**Para avanzar AHORA**:
1. Comenta la celda 58 (clustering)
2. Ejecuta el resto del análisis
3. Vuelve al clustering después

El clustering es **análisis adicional**, no crítico para los resultados principales.

---

¿Prefieres que reescriba la celda 58 completa o la comentamos temporalmente?

