from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from io import BytesIO
import json
import logging

from app.database import get_db
from app.models.user import User
from app.models.processing_job import ProcessingJob
from app.models.project import Project
from app.auth.oauth2 import get_current_user
from app.services.report_service import ReportService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/reports", tags=["reports"])

@router.get("/jobs/{job_id}/pdf")
async def get_report_pdf(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Descarga reporte en PDF"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    if job.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job aún no ha completado"
        )
    
    try:
        report_service = ReportService()
        pdf_bytes = report_service.generate_pdf_report(job)
        
        return StreamingResponse(
            BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=report_{job_id}.pdf"}
        )
    except Exception as e:
        logger.error(f"Error generando PDF: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al generar reporte"
        )

@router.get("/jobs/{job_id}/excel")
async def get_report_excel(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Descarga reporte en Excel"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    if job.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job aún no ha completado"
        )
    
    try:
        report_service = ReportService()
        excel_bytes = report_service.generate_excel_report(job)
        
        return StreamingResponse(
            BytesIO(excel_bytes),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=report_{job_id}.xlsx"}
        )
    except Exception as e:
        logger.error(f"Error generando Excel: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al generar reporte"
        )

@router.post("/jobs/{job_id}/export")
async def export_cleaned_data(
    job_id: str,
    format: str = "csv",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Exporta datos limpios en diferentes formatos"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    if job.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job aún no ha completado"
        )
    
    # En producción, obtener datos desde S3
    # Para MVP, retornar placeholder
    
    valid_formats = ['csv', 'json', 'parquet', 'excel']
    if format not in valid_formats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Formato no válido. Use uno de: {valid_formats}"
        )
    
    return {
        'message': 'Exportación iniciada',
        'job_id': job_id,
        'format': format,
        'download_url': f'/api/v1/downloads/{job_id}/{format}'
    }

@router.get("/jobs/{job_id}/summary")
async def get_job_summary(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtiene resumen ejecutivo del job"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    if job.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job aún no ha completado"
        )
    
    # Construir resumen
    agent_stats = job.agent_stats or {}
    
    summary = {
        'job_id': job.id,
        'file_name': job.file.original_filename,
        'processing_time': job.processing_time_seconds,
        'data_quality_score': job.data_quality_score,
        'records_processed': job.records_processed,
        'issues_found': {
            'duplicates': agent_stats.get('deduplicator', {}).get('stats', {}).get('total_removed', 0),
            'anomalies': agent_stats.get('anomaly_detector', {}).get('stats', {}).get('anomalies_detected', 0),
            'normalization_issues': agent_stats.get('normalizer', {}).get('stats', {}).get('inconsistencies_fixed', 0)
        },
        'improvements': {
            'rows_cleaned': (job.records_processed or 0) - (agent_stats.get('deduplicator', {}).get('stats', {}).get('total_removed', 0) or 0),
            'quality_improvement': (job.data_quality_score or 0) - 50
        }
    }
    
    return summary
