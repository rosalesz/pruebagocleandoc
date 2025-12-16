from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import uuid
import os
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.file import File as FileModel, FileFormatEnum
from app.models.processing_job import ProcessingJob, JobStatusEnum
from app.schemas.processing import ProcessingJobResponse, ProcessingResultResponse
from app.auth.oauth2 import get_current_user
from app.tasks.processing_tasks import process_file_task
from app.utils.file_parsers import FileParser
from app.utils.metrics import calculate_roi

router = APIRouter(prefix="/api/v1/processing", tags=["processing"])

@router.post("/start")
async def start_processing(
    project_id: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Inicia procesamiento de un archivo"""
    
    # Verificar proyecto pertenece al usuario
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado"
        )
    
    # Validar tamaño de archivo según plan
    file_content = await file.read()
    file_size = len(file_content)
    
    max_file_sizes = {
        'starter': 100 * 1024 * 1024,      # 100MB
        'professional': 5 * 1024 * 1024 * 1024,  # 5GB
        'enterprise': None  # Ilimitado
    }
    
    max_size = max_file_sizes.get(current_user.plan)
    if max_size and file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Archivo excede límite para plan {current_user.plan}"
        )
    
    # Detectar formato y guardar archivo
    file_format = FileParser.detect_format(file.filename)
    file_path = f"/tmp/uploads/{uuid.uuid4()}_{file.filename}"
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    # En producción, subir a S3
    s3_path = file_path  # Placeholder
    
    # Crear registros en DB
    file_obj = FileModel(
        id=str(uuid.uuid4()),
        project_id=project_id,
        original_filename=file.filename,
        file_format=FileFormatEnum(file_format),
        file_size_bytes=file_size,
        s3_path=s3_path
    )
    
    job = ProcessingJob(
        id=str(uuid.uuid4()),
        project_id=project_id,
        file_id=file_obj.id,
        status=JobStatusEnum.PENDING
    )
    
    db.add(file_obj)
    db.add(job)
    db.commit()
    
    # Disparar tarea Celery
    process_file_task.delay(job.id)
    
    return {
        'job_id': job.id,
        'status': 'STARTED',
        'message': 'Procesamiento iniciado'
    }

@router.get("/jobs/{job_id}", response_model=ProcessingJobResponse)
async def get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtiene estado de un job"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    return job

@router.get("/results/{job_id}")
async def get_processing_results(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtiene resultados completos de un job"""
    
    job = db.query(ProcessingJob).join(Project).filter(
        ProcessingJob.id == job_id,
        Project.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job no encontrado"
        )
    
    if job.status != JobStatusEnum.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job aún no ha completado"
        )
    
    # Calcular ROI
    roi = calculate_roi(
        records_count=job.records_processed or 0,
        data_quality_score=job.data_quality_score or 0,
        processing_time_seconds=job.processing_time_seconds or 0
    )
    
    return {
        'job_id': job.id,
        'processing_time_seconds': job.processing_time_seconds,
        'data_quality_score': job.data_quality_score,
        'records_processed': job.records_processed,
        'records_valid': job.records_valid,
        'records_with_issues': job.records_with_issues,
        'agent_stats': job.agent_stats,
        'roi': roi,
        'download_links': {
            'cleaned_data': f'/api/v1/processing/download/{job.id}/cleaned',
            'report_pdf': f'/api/v1/processing/download/{job.id}/report.pdf',
            'report_excel': f'/api/v1/processing/download/{job.id}/report.xlsx'
        }
    }

@router.get("/jobs", response_model=list[ProcessingJobResponse])
async def list_jobs(
    project_id: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista jobs del usuario"""
    
    query = db.query(ProcessingJob).join(Project).filter(
        Project.user_id == current_user.id
    )
    
    if project_id:
        query = query.filter(ProcessingJob.project_id == project_id)
    
    if status:
        query = query.filter(ProcessingJob.status == status)
    
    jobs = query.order_by(ProcessingJob.created_at.desc()).all()
    
    return jobs
