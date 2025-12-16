import { useState, useEffect } from 'react';
import { Plus, Trash2, BarChart3, FileText } from 'lucide-react';
import apiClient from '../utils/api';
import FileUploadSection from './FileUploadSection';

interface Project {
  id: string;
  name: string;
  description?: string;
  total_records_processed: number;
  total_files_processed: number;
  created_at: string;
}

interface Job {
  id: string;
  file_id: string;
  status: string;
  data_quality_score?: number;
  records_processed?: number;
  created_at: string;
}

export default function Dashboard() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedProject, setSelectedProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [showNewProject, setShowNewProject] = useState(false);
  const [newProjectName, setNewProjectName] = useState('');

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (selectedProject) {
      loadJobs(selectedProject.id);
    }
  }, [selectedProject]);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get<Project[]>('/projects/');
      setProjects(response.data);
      if (response.data.length > 0) {
        setSelectedProject(response.data[0]);
      }
    } catch (error) {
      console.error('Error loading projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadJobs = async (projectId: string) => {
    try {
      const response = await apiClient.get<Job[]>('/processing/jobs', {
        params: { project_id: projectId },
      });
      setJobs(response.data);
    } catch (error) {
      console.error('Error loading jobs:', error);
    }
  };

  const handleCreateProject = async () => {
    if (!newProjectName.trim()) return;

    try {
      const response = await apiClient.post<Project>('/projects/', {
        name: newProjectName,
      });
      setProjects([...projects, response.data]);
      setSelectedProject(response.data);
      setNewProjectName('');
      setShowNewProject(false);
    } catch (error) {
      console.error('Error creating project:', error);
    }
  };

  const handleDeleteProject = async (projectId: string) => {
    if (!confirm('¿Estás seguro de que deseas eliminar este proyecto?')) return;

    try {
      await apiClient.delete(`/projects/${projectId}`);
      setProjects(projects.filter((p) => p.id !== projectId));
      if (selectedProject?.id === projectId) {
        setSelectedProject(projects[0] || null);
      }
    } catch (error) {
      console.error('Error deleting project:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 pt-20">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Proyectos */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow">
              <div className="p-6 border-b">
                <h2 className="text-xl font-bold text-gray-900">Proyectos</h2>
              </div>

              <div className="p-4 space-y-2 max-h-96 overflow-y-auto">
                {projects.map((project) => (
                  <div
                    key={project.id}
                    onClick={() => setSelectedProject(project)}
                    className={`
                      p-3 rounded-lg cursor-pointer transition-colors
                      ${
                        selectedProject?.id === project.id
                          ? 'bg-blue-100 border-2 border-blue-600'
                          : 'hover:bg-gray-100'
                      }
                    `}
                  >
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <p className="font-medium text-gray-900">{project.name}</p>
                        <p className="text-xs text-gray-500">
                          {project.total_files_processed} archivos procesados
                        </p>
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteProject(project.id);
                        }}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>

              <div className="p-4 border-t">
                {showNewProject ? (
                  <div className="space-y-2">
                    <input
                      type="text"
                      placeholder="Nombre del proyecto"
                      value={newProjectName}
                      onChange={(e) => setNewProjectName(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                    />
                    <div className="flex space-x-2">
                      <button
                        onClick={handleCreateProject}
                        className="flex-1 bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
                      >
                        Crear
                      </button>
                      <button
                        onClick={() => setShowNewProject(false)}
                        className="flex-1 bg-gray-200 text-gray-700 py-2 rounded hover:bg-gray-300"
                      >
                        Cancelar
                      </button>
                    </div>
                  </div>
                ) : (
                  <button
                    onClick={() => setShowNewProject(true)}
                    className="w-full flex items-center justify-center space-x-2 bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
                  >
                    <Plus className="w-5 h-5" />
                    <span>Nuevo Proyecto</span>
                  </button>
                )}
              </div>
            </div>
          </div>

          {/* Contenido Principal */}
          <div className="lg:col-span-2 space-y-8">
            {selectedProject ? (
              <>
                {/* Upload */}
                <div className="bg-white rounded-lg shadow p-6">
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    Procesar Archivo
                  </h2>
                  <FileUploadSection
                    projectId={selectedProject.id}
                    onUploadStart={(jobId) => {
                      loadJobs(selectedProject.id);
                    }}
                  />
                </div>

                {/* Jobs */}
                <div className="bg-white rounded-lg shadow">
                  <div className="p-6 border-b">
                    <h2 className="text-xl font-bold text-gray-900">
                      Historial de Procesamiento
                    </h2>
                  </div>

                  <div className="divide-y">
                    {jobs.length === 0 ? (
                      <div className="p-8 text-center text-gray-500">
                        <FileText className="w-12 h-12 mx-auto mb-2 text-gray-400" />
                        <p>No hay trabajos en este proyecto</p>
                      </div>
                    ) : (
                      jobs.map((job) => (
                        <div
                          key={job.id}
                          className="p-4 hover:bg-gray-50 cursor-pointer transition-colors"
                          onClick={() => {
                            if (job.status === 'completed') {
                              window.location.href = `/results/${job.id}`;
                            }
                          }}
                        >
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <p className="font-medium text-gray-900">
                                Job ID: {job.id.substring(0, 8)}...
                              </p>
                              <p className="text-sm text-gray-500">
                                {new Date(job.created_at).toLocaleDateString()}
                              </p>
                            </div>
                            <div className="text-right">
                              <span
                                className={`
                                  px-3 py-1 rounded-full text-xs font-medium
                                  ${
                                    job.status === 'completed'
                                      ? 'bg-green-100 text-green-800'
                                      : job.status === 'processing'
                                      ? 'bg-blue-100 text-blue-800'
                                      : 'bg-gray-100 text-gray-800'
                                  }
                                `}
                              >
                                {job.status}
                              </span>
                              {job.data_quality_score && (
                                <p className="text-sm font-bold text-blue-600 mt-1">
                                  {job.data_quality_score.toFixed(1)}%
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </>
            ) : (
              <div className="bg-white rounded-lg shadow p-12 text-center">
                <BarChart3 className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                <p className="text-gray-700 mb-4">No hay proyectos</p>
                <button
                  onClick={() => setShowNewProject(true)}
                  className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700"
                >
                  Crear primer proyecto
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
