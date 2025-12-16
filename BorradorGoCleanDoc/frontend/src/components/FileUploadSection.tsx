import { useState, useRef } from 'react';
import { Upload, AlertCircle, CheckCircle } from 'lucide-react';
import apiClient from '../utils/api';

interface FileUploadProps {
  projectId: string;
  onUploadStart?: (jobId: string) => void;
  onError?: (error: string) => void;
}

export default function FileUploadSection({
  projectId,
  onUploadStart,
  onError,
}: FileUploadProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const MAX_FILE_SIZE = 100 * 1024 * 1024; // 100MB

  const handleFile = async (file: File) => {
    setError(null);
    setSuccess(null);

    // Validar tamaño
    if (file.size > MAX_FILE_SIZE) {
      const error = `Archivo demasiado grande. Máximo: ${MAX_FILE_SIZE / 1024 / 1024}MB`;
      setError(error);
      onError?.(error);
      return;
    }

    // Validar formato
    const validFormats = ['.csv', '.json', '.xlsx', '.xls', '.parquet'];
    const fileName = file.name.toLowerCase();
    if (!validFormats.some((fmt) => fileName.endsWith(fmt))) {
      const error = `Formato no válido. Use: ${validFormats.join(', ')}`;
      setError(error);
      onError?.(error);
      return;
    }

    setUploading(true);
    setUploadProgress(0);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('project_id', projectId);

      const response = await apiClient.post('/processing/start', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / (progressEvent.total || 1)
          );
          setUploadProgress(percentCompleted);
        },
      });

      const { job_id } = response.data;
      setSuccess(`Procesamiento iniciado: ${job_id}`);
      onUploadStart?.(job_id);

      // Redirigir a página de resultados
      setTimeout(() => {
        window.location.href = `/results/${job_id}`;
      }, 1000);
    } catch (err: any) {
      const errorMessage =
        err.response?.data?.detail || 'Error al subir archivo';
      setError(errorMessage);
      onError?.(errorMessage);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      {/* ...existing error/success alerts... */}
      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-red-600 mt-0.5" />
          <p className="text-red-700">{error}</p>
        </div>
      )}

      {success && (
        <div className="mb-4 p-4 bg-green-50 border border-green-200 rounded-lg flex items-start space-x-3">
          <CheckCircle className="w-5 h-5 text-green-600 mt-0.5" />
          <p className="text-green-700">{success}</p>
        </div>
      )}

      {/* Upload Area */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`
          relative border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
          transition-colors duration-200
          ${
            isDragging
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-300 bg-gray-50 hover:border-blue-400'
          }
          ${uploading ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        <input
          ref={fileInputRef}
          type="file"
          onChange={handleInputChange}
          disabled={uploading}
          className="hidden"
          accept=".csv,.json,.xlsx,.xls,.parquet"
        />

        <Upload className="w-12 h-12 text-gray-400 mx-auto mb-3" />
        
        {uploading ? (
          <>
            <p className="text-gray-700 font-medium mb-2">
              Subiendo y procesando...
            </p>
            <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
              <div
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
            <p className="text-sm text-gray-500">{uploadProgress}%</p>
          </>
        ) : (
          <>
            <p className="text-gray-700 font-medium">
              Arrastra tu archivo aquí o haz clic para seleccionar
            </p>
            <p className="text-sm text-gray-500 mt-2">
              Soportados: CSV, JSON, Excel, Parquet (máx. 100MB)
            </p>
          </>
        )}
      </div>
    </div>
  );
}
