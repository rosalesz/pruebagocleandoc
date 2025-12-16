from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ValidatorAgent(BaseAgent):
    """Validador de esquema y integridad de datos"""
    
    def __init__(self):
        super().__init__("validator")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            if data.empty:
                raise ValueError("Dataset vacío")
            
            initial_rows = len(data)
            stats = {
                'total_rows': initial_rows,
                'total_columns': len(data.columns),
                'column_types': {},
                'missing_values': {},
                'type_anomalies': 0,
                'validity_percentage': 0
            }
            
            # Detectar tipos de datos
            for col in data.columns:
                col_dtype = str(data[col].dtype)
                stats['column_types'][col] = col_dtype
                
                # Contar valores faltantes
                missing_count = data[col].isna().sum()
                stats['missing_values'][col] = {
                    'count': int(missing_count),
                    'percentage': float((missing_count / initial_rows) * 100)
                }
                
                # Detectar anomalías de tipo
                if col_dtype == 'object':
                    try:
                        pd.to_numeric(data[col].dropna(), errors='coerce')
                    except:
                        pass
            
            # Validez general
            valid_rows = data.dropna().shape[0]
            validity_percentage = (valid_rows / initial_rows) * 100 if initial_rows > 0 else 0
            stats['validity_percentage'] = round(validity_percentage, 2)
            
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="success",
                duration_seconds=duration,
                records_processed=initial_rows,
                stats=stats,
                output_data=data.copy()
            )
        
        except Exception as e:
            logger.error(f"Error en ValidatorAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
