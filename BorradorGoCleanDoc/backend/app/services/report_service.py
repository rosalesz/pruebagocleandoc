from typing import Optional
from app.models.processing_job import ProcessingJob
from app.utils.metrics import calculate_roi
import pandas as pd
from io import BytesIO
import json
import logging

logger = logging.getLogger(__name__)

class ReportService:
    """Servicio para generar reportes en múltiples formatos"""
    
    def __init__(self):
        pass
    
    def generate_pdf_report(self, job: ProcessingJob) -> bytes:
        """Genera reporte en PDF (WeasyPrint + Jinja2)"""
        
        try:
            from jinja2 import Template
            from weasyprint import HTML, CSS
            
            # Datos para el template
            agent_stats = job.agent_stats or {}
            roi = calculate_roi(
                records_count=job.records_processed or 0,
                data_quality_score=job.data_quality_score or 0,
                processing_time_seconds=job.processing_time_seconds or 0
            )
            
            html_content = self._build_html_report(job, agent_stats, roi)
            
            # Generar PDF
            pdf = HTML(string=html_content).write_pdf()
            
            return pdf
        
        except Exception as e:
            logger.error(f"Error generando PDF: {str(e)}")
            raise
    
    def generate_excel_report(self, job: ProcessingJob) -> bytes:
        """Genera reporte en Excel con múltiples sheets"""
        
        try:
            agent_stats = job.agent_stats or {}
            roi = calculate_roi(
                records_count=job.records_processed or 0,
                data_quality_score=job.data_quality_score or 0,
                processing_time_seconds=job.processing_time_seconds or 0
            )
            
            # Crear Excel con múltiples sheets
            output = BytesIO()
            
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # Sheet 1: Resumen
                summary_data = {
                    'Métrica': [
                        'Total de registros procesados',
                        'Registros válidos',
                        'Registros con problemas',
                        'Score de calidad (0-100)',
                        'Tiempo de procesamiento (segundos)',
                        'Ahorros estimados (USD)',
                        'ROI (múltiples)',
                    ],
                    'Valor': [
                        job.records_processed or 0,
                        job.records_valid or 0,
                        job.records_with_issues or 0,
                        job.data_quality_score or 0,
                        job.processing_time_seconds or 0,
                        roi.get('savings_usd', 0),
                        roi.get('roi_multiplier', 0)
                    ]
                }
                df_summary = pd.DataFrame(summary_data)
                df_summary.to_excel(writer, sheet_name='Resumen', index=False)
                
                # Sheet 2: Detalles de Agentes
                agent_details = []
                for agent_name, agent_data in agent_stats.items():
                    agent_details.append({
                        'Agente': agent_name,
                        'Estado': agent_data.get('status', 'unknown'),
                        'Duración (s)': agent_data.get('duration_seconds', 0),
                        'Registros procesados': agent_data.get('records_processed', 0)
                    })
                
                if agent_details:
                    df_agents = pd.DataFrame(agent_details)
                    df_agents.to_excel(writer, sheet_name='Agentes', index=False)
                
                # Sheet 3: ROI
                roi_data = {
                    'Concepto': list(roi.keys()),
                    'Valor': list(roi.values())
                }
                df_roi = pd.DataFrame(roi_data)
                df_roi.to_excel(writer, sheet_name='ROI', index=False)
            
            output.seek(0)
            return output.getvalue()
        
        except Exception as e:
            logger.error(f"Error generando Excel: {str(e)}")
            raise
    
    def _build_html_report(self, job: ProcessingJob, agent_stats: dict, roi: dict) -> str:
        """Construye HTML para el reporte PDF"""
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #333; border-bottom: 3px solid #007bff; }}
                h2 {{ color: #555; margin-top: 30px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #007bff; color: white; }}
                tr:nth-child(even) {{ background-color: #f9f9f9; }}
                .metric {{ display: inline-block; width: 23%; margin: 10px; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #007bff; }}
                .metric-label {{ font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <h1>Reporte de Procesamiento de Datos</h1>
            <p><strong>Job ID:</strong> {job.id}</p>
            <p><strong>Archivo:</strong> {job.file.original_filename}</p>
            <p><strong>Fecha:</strong> {job.completed_at.strftime('%Y-%m-%d %H:%M:%S') if job.completed_at else 'N/A'}</p>
            
            <h2>Métricas Clave</h2>
            <div class="metric">
                <div class="metric-value">{job.data_quality_score or 0:.1f}</div>
                <div class="metric-label">Score de Calidad (0-100)</div>
            </div>
            <div class="metric">
                <div class="metric-value">{job.records_processed or 0:,}</div>
                <div class="metric-label">Registros Procesados</div>
            </div>
            <div class="metric">
                <div class="metric-value">${roi.get('savings_usd', 0):.2f}</div>
                <div class="metric-label">Ahorros Estimados</div>
            </div>
            <div class="metric">
                <div class="metric-value">{roi.get('roi_multiplier', 0):.1f}x</div>
                <div class="metric-label">ROI Múltiples</div>
            </div>
            
            <h2>Resumen por Agente</h2>
            <table>
                <tr>
                    <th>Agente</th>
                    <th>Estado</th>
                    <th>Duración (s)</th>
                    <th>Registros Procesados</th>
                </tr>
        """
        
        for agent_name, agent_data in agent_stats.items():
            html += f"""
                <tr>
                    <td>{agent_name}</td>
                    <td>{agent_data.get('status', 'unknown')}</td>
                    <td>{agent_data.get('duration_seconds', 0)}</td>
                    <td>{agent_data.get('records_processed', 0):,}</td>
                </tr>
            """
        
        html += """
            </table>
            
            <h2>Análisis de ROI</h2>
            <table>
                <tr>
                    <th>Concepto</th>
                    <th>Valor</th>
                </tr>
        """
        
        for key, value in roi.items():
            html += f"""
                <tr>
                    <td>{key.replace('_', ' ').title()}</td>
                    <td>{value}</td>
                </tr>
            """
        
        html += """
            </table>
        </body>
        </html>
        """
        
        return html
