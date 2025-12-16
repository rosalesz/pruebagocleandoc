/**
 * DASHBOARD DE RESULTADOS - Componentes React a Crear
 * 
 * Estructura:
 * Dashboard/
 *   ├── ImpactSummary.tsx        // KPI cards grandes
 *   ├── QualityScoreMeter.tsx     // Gauge animado 0-100
 *   ├── CostSavingsChart.tsx      // Gráfico barras (manual vs GoCleanDoc)
 *   ├── TimelinessChart.tsx       // Timeline comparativo
 *   ├── DataQualityBreakdown.tsx  // Donut chart por categoría
 *   ├── AgentProgressTracker.tsx  // Cards con progress de cada agente
 *   ├── AnomalyHeatmap.tsx        // Heatmap de anomalías
 *   ├── DownloadReport.tsx        // Export a PDF/Excel
 *   └── ComparisonBefore.tsx      // Antes/Después
 */

// Estructura de datos a retornar del backend
interface ProcessingResult {
  jobId: string;
  projectName: string;
  fileName: string;
  processingTime: number; // segundos
  
  // Quality Metrics
  dataQualityScore: number; // 0-100
  recordsProcessed: number;
  recordsValid: number;
  recordsWithIssues: number;
  
  // Agentes execution
  agentStats: {
    validator: {
      duration: number;
      recordsValid: number;
      invalidityRate: number;
    };
    deduplicator: {
      duration: number;
      duplicatesFound: number;
      duplicateRate: number;
      mergedRecords: number;
    };
    normalizer: {
      duration: number;
      fieldsNormalized: number;
      inconsistenciesFixed: number;
    };
    anomalyDetector: {
      duration: number;
      anomaliesDetected: number;
      anomalyRate: number;
      byType: { [key: string]: number };
    };
    enricher: {
      duration: number;
      fieldsAdded: number;
      enrichmentCoverage: number;
    };
  };
  
  // ROI Calculations
  roi: {
    timeManualProcessing: number; // horas
    timeSavedPercentage: number;
    costManualProcessing: number; // USD
    costGoCleanDoc: number; // USD
    savingsUSD: number;
    roiMultiplier: number;
  };
  
  // Download links
  downloadLinks: {
    cleanedData: string; // URL S3
    report_pdf: string;
    report_excel: string;
    detailedLog: string;
  };
}

/**
 * KPIs para mostrar prominentemente:
 * 
 * 1. "Data Quality Score" (Gauge animado)
 *    - Antes: 45%
 *    - Después: 97%
 *    - Mejora: +52 puntos
 * 
 * 2. "Time & Cost Savings" (Cards lado a lado)
 *    - Manual: 120 horas × $50/h = $6,000
 *    - GoCleanDoc: $299
 *    - ROI: 20x en un mes
 * 
 * 3. "Data Issues Fixed" (Números grandes)
 *    - Duplicados removidos: 12,453
 *    - Anomalías detectadas: 3,210
 *    - Campos normalizados: 450,000
 * 
 * 4. "Processing Timeline" (Comparación)
 *    - Manual: 2-3 semanas
 *    - GoCleanDoc: 3 minutos
 * 
 * 5. "Agent Performance" (Cards con progreso)
 *    Mostrar duración + items procesados por cada agente
 */
