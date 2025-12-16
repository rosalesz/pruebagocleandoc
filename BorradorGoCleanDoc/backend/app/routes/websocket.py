from fastapi import APIRouter, WebSocket, Depends, Query
from sqlalchemy.orm import Session
import json
import logging

from app.database import get_db
from app.models.processing_job import ProcessingJob
from app.models.user import User
from app.auth.jwt_handler import JWTHandler
from app.models.agent_log import AgentLog

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["websocket"])

# Almacenar conexiones activas
active_connections: dict = {}

@router.websocket("/ws/jobs/{job_id}")
async def websocket_job_progress(
    websocket: WebSocket,
    job_id: str,
    token: str = Query(...)
):
    """WebSocket para monitorear progreso de jobs en tiempo real"""
    
    await websocket.accept()
    
    # Validar token
    payload = JWTHandler.decode_token(token)
    if not payload:
        await websocket.close(code=1008, reason="Token inválido")
        return
    
    user_id = payload.get("sub")
    
    # Verificar que el job pertenece al usuario
    db = SessionLocal()
    try:
        job = db.query(ProcessingJob).join(Project).filter(
            ProcessingJob.id == job_id,
            Project.user_id == user_id
        ).first()
        
        if not job:
            await websocket.close(code=1008, reason="Job no encontrado")
            return
        
        # Registrar conexión
        if job_id not in active_connections:
            active_connections[job_id] = []
        active_connections[job_id].append(websocket)
        
        # Enviar estado actual
        await websocket.send_json({
            'type': 'job_status',
            'job_id': job_id,
            'status': job.status,
            'progress': 0  # Será actualizado por tasks
        })
        
        # Mantener conexión abierta
        while True:
            data = await websocket.receive_text()
            # Procesar mensajes del cliente si es necesario
            logger.info(f"Mensaje WebSocket recibido: {data}")
    
    except Exception as e:
        logger.error(f"Error en WebSocket: {str(e)}")
    
    finally:
        # Limpiar conexión
        if job_id in active_connections:
            active_connections[job_id].remove(websocket)
        db.close()

async def broadcast_job_progress(job_id: str, message: dict):
    """Emite progreso a todos los clientes conectados a un job"""
    
    if job_id in active_connections:
        disconnected = []
        for websocket in active_connections[job_id]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.warning(f"Error enviando mensaje WebSocket: {str(e)}")
                disconnected.append(websocket)
        
        # Limpiar conexiones desconectadas
        for ws in disconnected:
            active_connections[job_id].remove(ws)
