from celery import shared_task, current_task
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.processing_job import ProcessingJob, JobStatusEnum
from app.models.agent_log import AgentLog, AgentStatusEnum
from app.agents.orchestrator import AgentOrchestrator
from app.utils.file_parsers import FileParser
from app.utils.metrics import calculate_roi
import pandas as pd
import logging
import asyncio
from datetime import datetime
import json

logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@shared_task(bind=True)
def process_file_task(self, job_id: str):
    """
    Tarea Celery principal que orquesta todo el procesamiento
    """
    db = SessionLocal()
    
    try:
        # Obtener job
        job: ProcessingJob = db.query(ProcessingJob).filter(
            ProcessingJob.id == job_id
        ).first()
        
        if not job:
            logger.error(f"Job no encontrado: {job_id}")
            return
        
        # Marcar como PROCESSING
        job.status = JobStatusEnum.PROCESSING
        job.started_at = datetime.utcnow()
        job.celery_task_id = self.request.id
        db.commit()
        
        # Cargar archivo
        file_obj = job.file
        s3_path = file_obj.s3_path
        
        # En producción, descargar desde S3
        # Para MVP, asumir archivo local
        logger.info(f"Cargando archivo: {s3_path}")
        
        parser = FileParser()
        data = parser.parse_file(s3_path, file_obj.file_format)
        
        # Ejecutar orchestrator
        orchestrator = AgentOrchestrator()
        
        # Callback para reportar progreso
        async def progress_callback(event):
            await report_agent_progress(job_id, event, db)
        
        # Ejecutar pipeline (convertir async a sync)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            pipeline_result = loop.run_until_complete(
                orchestrator.execute_pipeline(data, progress_callback=progress_callback)
            )
        finally:
            loop.close()
        
        # Procesar resultados
        if pipeline_result['success']:
            # Guardar datos finales
            final_data = pipeline_result['final_data']
            
            # Extraer métricas
            profiler_stats = pipeline_result['agent_results'].get('profiler', {}).get('stats', {})
            
            # Guardar en job
            job.status = JobStatusEnum.COMPLETED
            job.completed_at = datetime.utcnow()
            job.processing_time_seconds = int(pipeline_result['total_duration_seconds'])
            job.records_processed = pipeline_result['final_record_count']
            job.data_quality_score = profiler_stats.get('data_quality_score', 0)
            job.agent_stats = pipeline_result['agent_results']
            job.result_data = {
                'records_processed': pipeline_result['final_record_count'],
                'quality_score': profiler_stats.get('data_quality_score', 0)
            }
            
            # Generar reporte (tarea async)
            generate_report_task.delay(job_id)
            
            logger.info(f"Job {job_id} completado exitosamente")
        else:
            job.status = JobStatusEnum.FAILED
            job.completed_at = datetime.utcnow()
            logger.error(f"Job {job_id} falló en pipeline")
        
        db.commit()
    
    except Exception as e:
        logger.error(f"Error en process_file_task {job_id}: {str(e)}")
        job.status = JobStatusEnum.FAILED
        job.completed_at = datetime.utcnow()
        db.commit()
    
    finally:
        db.close()

@shared_task
def generate_report_task(job_id: str):
    """
    Genera reportes (PDF, Excel) del job completado
    """
    db = SessionLocal()
    
    try:
        job: ProcessingJob = db.query(ProcessingJob).filter(
            ProcessingJob.id == job_id
        ).first()
        
        if not job:
            logger.error(f"Job no encontrado para reporte: {job_id}")
            return
        
        logger.info(f"Generando reportes para job {job_id}")
        
        # En MVP, crear reportes básicos JSON
        # En producción, usar ReportGenerator con Jinja2 + WeasyPrint
        
        report_data = {
            'job_id': job_id,
            'processing_time': job.processing_time_seconds,
            'data_quality_score': job.data_quality_score,
            'records_processed': job.records_processed,
            'agent_stats': job.agent_stats
        }
        
        # Guardar en S3 o filesystem
        logger.info(f"Reportes generados para {job_id}")
    
    except Exception as e:
        logger.error(f"Error generando reportes: {str(e)}")
    
    finally:
        db.close()

async def report_agent_progress(job_id: str, event: dict, db: Session):
    """Reporta progreso de agentes a la DB"""
    
    try:
        if event['type'] == 'agent_started':
            agent_log = AgentLog(
                id=f"{job_id}_{event['agent']}_{datetime.utcnow().timestamp()}",
                job_id=job_id,
                agent_name=event['agent'],
                status=AgentStatusEnum.RUNNING,
                started_at=datetime.utcnow()
            )
            db.add(agent_log)
            db.commit()
        
        elif event['type'] == 'agent_completed':
            agent_log = db.query(AgentLog).filter(
                AgentLog.job_id == job_id,
                AgentLog.agent_name == event['agent']
            ).first()
            
            if agent_log:
                agent_log.status = AgentStatusEnum.COMPLETED
                agent_log.completed_at = datetime.utcnow()
                agent_log.duration_seconds = int(event.get('duration', 0))
                agent_log.stats = event.get('stats', {})
                agent_log.progress_percentage = 100
                db.commit()
    
    except Exception as e:
        logger.error(f"Error reportando progreso: {str(e)}")
