from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
from unidecode import unidecode
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)

class NormalizerAgent(BaseAgent):
    """Normalizador de datos (trimming, casing, encoding)"""
    
    def __init__(self):
        super().__init__("normalizer")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            initial_rows = len(data)
            data_normalized = data.copy()
            config = config or {}
            
            normalized_fields = 0
            inconsistencies_fixed = 0
            
            # Normalizar texto
            for col in data_normalized.select_dtypes(include=['object']).columns:
                if col not in config.get('skip_columns', []):
                    # Trim whitespace
                    data_normalized[col] = data_normalized[col].str.strip()
                    
                    # Remove diacritics
                    data_normalized[col] = data_normalized[col].apply(
                        lambda x: unidecode(str(x)) if pd.notna(x) else x
                    )
                    
                    # Lowercase (excepto si es email o URL)
                    if 'email' not in col.lower():
                        data_normalized[col] = data_normalized[col].str.lower()
                    
                    normalized_fields += 1
            
            # Normalizar fechas
            date_columns = config.get('date_columns', [])
            for col in date_columns:
                if col in data_normalized.columns:
                    try:
                        data_normalized[col] = pd.to_datetime(data_normalized[col], errors='coerce')
                        data_normalized[col] = data_normalized[col].dt.strftime('%Y-%m-%d')
                        normalized_fields += 1
                        inconsistencies_fixed += 1
                    except Exception as e:
                        logger.warning(f"No se pudo normalizar fecha en {col}: {str(e)}")
            
            # Normalizar teléfonos
            phone_columns = config.get('phone_columns', [])
            for col in phone_columns:
                if col in data_normalized.columns:
                    data_normalized[col] = data_normalized[col].apply(
                        lambda x: self._normalize_phone(x) if pd.notna(x) else x
                    )
                    normalized_fields += 1
            
            stats = {
                'rows_processed': initial_rows,
                'fields_normalized': normalized_fields,
                'inconsistencies_fixed': inconsistencies_fixed,
                'transformation_percentage': round((normalized_fields / len(data_normalized.columns)) * 100, 2)
            }
            
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="success",
                duration_seconds=duration,
                records_processed=initial_rows,
                stats=stats,
                output_data=data_normalized
            )
        
        except Exception as e:
            logger.error(f"Error en NormalizerAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
    
    def _normalize_phone(self, phone: str) -> str:
        """Normaliza formato de teléfono básico"""
        phone_str = str(phone)
        # Remover caracteres no numéricos excepto +
        cleaned = re.sub(r'[^\d+]', '', phone_str)
        return cleaned
