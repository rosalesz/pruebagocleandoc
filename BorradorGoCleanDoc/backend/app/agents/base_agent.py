from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class AgentResult:
    agent_name: str
    status: str  # "success" | "error"
    duration_seconds: float
    records_processed: int
    progress_percentage: float = 100
    stats: Dict[str, Any] = None
    error_message: Optional[str] = None
    output_data: Optional[pd.DataFrame] = None

class BaseAgent(ABC):
    """Clase base abstracta para todos los agentes"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        """
        Ejecuta el agente
        
        Args:
            data: DataFrame de entrada
            config: Configuración opcional para el agente
            
        Returns:
            AgentResult con resultados y métricas
        """
        pass
    
    def _get_execution_time(self, start_time: datetime) -> float:
        """Calcula tiempo de ejecución en segundos"""
        return (datetime.utcnow() - start_time).total_seconds()
    
    async def report_progress(self, progress: float, records: int, callback=None):
        """Reporta progreso (usado por orquestador)"""
        if callback:
            await callback({
                'agent': self.name,
                'progress': progress,
                'records_processed': records
            })
