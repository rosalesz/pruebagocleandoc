import { useState, useEffect } from 'react';
import { Download, BarChart3, TrendingUp, AlertCircle, CheckCircle } from 'lucide-react';
import apiClient from '../utils/api';

interface Result {
  job_id: string;
  processing_time_seconds: number;
  data_quality_score: number;
  records_processed: number;
  records_valid: number;
  records_with_issues: number;
  agent_stats: Record<string, any>;
  roi: Record<string, number>;
  download_links: Record<string, string>;
}

interface ResultsPageProps {
  jobId: string;
}

export default function ResultsPage({ jobId }: ResultsPageProps) {
  const [result, setResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadResults();
    const interval = setInterval(loadResults, 3000); // Poll cada 3s
    return () => clearInterval(interval);
  }, [jobId]);

  const loadResults = async () => {
    try {
      const response = await apiClient.get<Result>(`/processing/results/${jobId}`);
      setResult(response.data);
      setError(null);
      setLoading(false);
    } catch (err: any) {
      if (err.response?.status === 400) {
        // Job aún no está completo
        const statusResponse = await apiClient.get(`/processing/jobs/${jobId}`);
        if (statusResponse.data.status === 'processing') {
          // Esperar a que complete
          return;
        }
      }
      setError(err.response?.data?.detail || 'Error cargando resultados');
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center pt-20">
        <div className="bg-white rounded-lg shadow p-8 max-w-md w-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-center text-gray-700">Procesando archivo...</p>
          <p className="text-center text-sm text-gray-500 mt-2">Esto puede tomar unos minutos</p>
        </div>
      </div>
    );
  }

  if (error || !result) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center pt-20">
        <div className="bg-white rounded-lg shadow p-8 max-w-md w-full">
          <AlertCircle className="w-12 h-12 text-red-600 mx-auto mb-4" />
          <p className="text-center text-gray-700">{error}</p>
        </div>
      </div>
    );
  }

  const handleDownload = (format: string) => {
    const link = result.download_links[format];
    if (link) {
      window.open(link, '_blank');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pt-24 pb-12">
      <div className="max-w-6xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Resultados del Procesamiento
          </h1>
          <p className="text-gray-600">Job ID: {result.job_id}</p>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm font-medium mb-2">Score de Calidad</p>
            <p className="text-3xl font-bold text-blue-600">
              {result.data_quality_score.toFixed(1)}%
            </p>
            <p className="text-xs text-gray-500 mt-2">
              {result.data_quality_score > 80 ? '✓ Excelente' : 'Bueno'}
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm font-medium mb-2">Registros Procesados</p>
            <p className="text-3xl font-bold text-green-600">
              {result.records_processed.toLocaleString()}
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm font-medium mb-2">Problemas Encontrados</p>
            <p className="text-3xl font-bold text-red-600">
              {result.records_with_issues}
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm font-medium mb-2">Ahorro Estimado</p>
            <p className="text-3xl font-bold text-purple-600">
              ${result.roi.savings_usd.toFixed(0)}
            </p>
          </div>
        </div>

        {/* ROI Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-green-600" />
              <span>Análisis de ROI</span>
            </h2>

            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600">Tiempo manual estimado</span>
                <span className="font-medium text-gray-900">
                  {result.roi.time_manual_processing_hours.toFixed(1)} horas
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Tiempo con GoCleanDoc</span>
                <span className="font-medium text-gray-900">
                  {(result.processing_time_seconds / 60).toFixed(1)} minutos
                </span>
              </div>
              <div className="border-t pt-3 flex justify-between">
                <span className="text-gray-600 font-medium">Ahorros totales</span>
                <span className="text-2xl font-bold text-green-600">
                  ${result.roi.savings_usd.toFixed(0)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">ROI (múltiples)</span>
                <span className="font-bold text-blue-600">
                  {result.roi.roi_multiplier.toFixed(1)}x
                </span>
              </div>
            </div>
          </div>

          {/* Agent Breakdown */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
              <BarChart3 className="w-5 h-5 text-blue-600" />
              <span>Detalles por Agente</span>
            </h2>

            <div className="space-y-3 max-h-64 overflow-y-auto">
              {Object.entries(result.agent_stats).map(([agent, stats]: [string, any]) => (
                <div key={agent} className="p-3 bg-gray-50 rounded">
                  <div className="flex justify-between items-start mb-1">
                    <p className="font-medium text-gray-900 capitalize">{agent}</p>
                    <span
                      className={`
                        text-xs px-2 py-1 rounded
                        ${
                          stats.status === 'success'
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }
                      `}
                    >
                      {stats.status}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500">
                    Duración: {stats.duration_seconds}s
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Downloads */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Descargar Resultados</h2>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => handleDownload('cleaned_data')}
              className="flex items-center justify-center space-x-2 bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition"
            >
              <Download className="w-5 h-5" />
              <span>Datos Limpios (CSV)</span>
            </button>

            <button
              onClick={() => handleDownload('report_pdf')}
              className="flex items-center justify-center space-x-2 bg-purple-600 text-white py-3 rounded-lg hover:bg-purple-700 transition"
            >
              <Download className="w-5 h-5" />
              <span>Reporte (PDF)</span>
            </button>

            <button
              onClick={() => handleDownload('report_excel')}
              className="flex items-center justify-center space-x-2 bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 transition"
            >
              <Download className="w-5 h-5" />
              <span>Reporte (Excel)</span>
            </button>
          </div>
        </div>

        {/* Back Button */}
        <div className="mt-8">
          <a
            href="/dashboard"
            className="text-blue-600 hover:text-blue-700 font-medium"
          >
            ← Volver al Dashboard
          </a>
        </div>
      </div>
    </div>
  );
}
