## Agent Specifications

### 1. **Validator Agent** (Validador de Esquema)
- **Responsabilidad:** Verificar integridad de datos, tipos de dato, campos requeridos
- **Entrada:** Archivo RAW (CSV, JSON, Excel)
- **Salida:** 
  - Reporte de validación (% filas válidas)
  - Mapeo de esquema detectado
  - Lista de errores/advertencias
- **Métodos:**
  - `validate_schema()`: Infiere y valida estructura
  - `detect_column_types()`: ML para detectar tipos (int, float, date, email, etc.)
  - `identify_missing_values()`: % de nulos por columna
- **Tecnología:** Pandas + Great Expectations + Pydantic
- **Métricas generadas:**
  - Validez general (%)
  - Campos faltantes (%)
  - Anomalías de tipo (%)

### 2. **Deduplicator Agent** (Eliminador de Duplicados)
- **Responsabilidad:** Detectar y eliminar registros duplicados (exactos y fuzzy)
- **Entrada:** Datos validados
- **Salida:**
  - Dataset sin duplicados
  - Reporte de duplicados encontrados
  - Matriz de similitud (fuzzy matching)
- **Métodos:**
  - `exact_dedup()`: Hash-based exact matching
  - `fuzzy_dedup()`: Levenstein/Jaro-Winkler para campos clave
  - `merge_duplicates()`: Estrategia de merge configurable
- **Tecnología:** Pandas + FuzzyWuzzy + Polars (para speed)
- **Métricas generadas:**
  - Duplicados encontrados (%)
  - Rows eliminadas (#)
  - Confianza de fuzzy match (%)

### 3. **Normalizer Agent** (Normalizador)
- **Responsabilidad:** Estandarizar formato de datos (trimming, casing, encoding)
- **Entrada:** Datos deduplicados
- **Salida:** Datos normalizados
- **Métodos:**
  - `normalize_text()`: Trim, lowercase/uppercase, remove diacritics
  - `standardize_dates()`: Detecta formato, convierte a ISO-8601
  - `standardize_phone()`: Formatos internacionales
  - `standardize_currency()`: Conversión a formato estándar
  - `encode_categorical()`: One-hot encoding, label encoding
- **Tecnología:** Pandas + Unidecode + Arrow para parsing
- **Métricas generadas:**
  - Filas transformadas (%)
  - Campos estandarizados (#)
  - Inconsistencias corregidas (%)

### 4. **Anomaly Detector Agent** (Detección de Anomalías)
- **Responsabilidad:** Identificar outliers, valores inusuales, patrones sospechosos
- **Entrada:** Datos normalizados
- **Salida:**
  - Dataset anotado (con flags de anomalía)
  - Reporte de anomalías por tipo
  - Sugerencias de acción
- **Métodos:**
  - `detect_statistical_outliers()`: IQR, Z-score
  - `detect_business_logic_anomalies()`: Reglas custom (ej: edad > 150)
  - `detect_pattern_anomalies()`: Isolation Forest, LOF
  - `segment_anomalies()`: Clasificación por severidad
- **Tecnología:** Scikit-learn + PyOD + Custom rules engine
- **Métricas generadas:**
  - Anomalías detectadas (#)
  - Porcentaje por tipo
  - Confianza del modelo (%)

### 5. **Enricher Agent** (Enriquecedor de Datos)
- **Responsabilidad:** Agregar información contextual (geocodificación, categorización, rankings)
- **Entrada:** Datos limpios
- **Salida:** Dataset enriquecido
- **Métodos:**
  - `geocode_addresses()`: Lat/Lon, región, país (APIs: Nominatim, Google Maps)
  - `categorize_products()`: ML clasificación automática
  - `sentiment_analysis()`: Si hay campos de texto
  - `company_data_enrichment()`: Datos B2B (empleados, ingresos, industria)
- **Tecnología:** Geopy + Transformers (Hugging Face) + APIs externas
- **Métricas generadas:**
  - Campos enriquecidos (#)
  - Cobertura de enrichment (%)
  - Confianza de enriquecimiento (%)

### 6. **Profiler Agent** (Perfilador)
- **Responsabilidad:** Generar perfil estadístico completo del dataset
- **Entrada:** Datos procesados
- **Salida:** Reportes detallados de distribución, correlaciones, etc.
- **Métodos:**
  - `statistical_profiling()`: Medias, medianas, distribuciones
  - `correlation_analysis()`: Pearson, Spearman
  - `data_quality_scoring()`: Métrica compuesta 0-100
  - `bias_detection()`: Detección de sesgos demográficos
- **Tecnología:** Pandas-profiling + Scipy + Plotly
- **Métricas generadas:**
  - Data Quality Score (0-100)
  - Distribuciones por columna
  - Correlaciones significativas

### 7. **Export Agent** (Exportador)
- **Responsabilidad:** Convertir a múltiples formatos y optimizar para uso
- **Entrada:** Dataset final
- **Salida:** Archivos en diferentes formatos
- **Métodos:**
  - `export_to_format()`: CSV, JSON, Parquet, Excel, SQL dump
  - `optimize_for_ml()`: Normalización para modelos, train/test split
  - `generate_schema_yaml()`: DBT-compatible schema
- **Tecnología:** Pandas + Pyarrow + SQLAlchemy
- **Métricas:** Tamaño de archivo, compresión lograda

## Comunicación entre Agentes

