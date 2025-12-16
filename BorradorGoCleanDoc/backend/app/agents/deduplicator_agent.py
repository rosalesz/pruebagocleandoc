from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
from fuzzywuzzy import fuzz
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class DeduplicatorAgent(BaseAgent):
    """Eliminador de duplicados exactos y fuzzy"""
    
    def __init__(self):
        super().__init__("deduplicator")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            initial_rows = len(data)
            config = config or {}
            
            # Deduplicación exacta
            exact_duplicates = data.duplicated().sum()
            data_deduped = data.drop_duplicates(keep='first')
            
            # Fuzzy matching (opcional, basado en config)
            fuzzy_threshold = config.get('fuzzy_threshold', 90)
            fuzzy_columns = config.get('fuzzy_columns', [])
            
            fuzzy_duplicates = 0
            if fuzzy_columns:
                # Implementación simplificada de fuzzy matching
                for col in fuzzy_columns:
                    if col in data_deduped.columns:
                        # Este es un ejemplo; en producción usar logica más robusta
                        fuzzy_duplicates += self._count_fuzzy_duplicates(
                            data_deduped[col], 
                            fuzzy_threshold
                        )
            
            final_rows = len(data_deduped)
            removed_rows = initial_rows - final_rows
            duplicate_percentage = (removed_rows / initial_rows) * 100 if initial_rows > 0 else 0
            
            stats = {
                'initial_rows': initial_rows,
                'final_rows': final_rows,
                'exact_duplicates_found': int(exact_duplicates),
                'fuzzy_duplicates_found': fuzzy_duplicates,
                'total_removed': removed_rows,
                'duplicate_percentage': round(duplicate_percentage, 2),
                'fuzzy_threshold': fuzzy_threshold
            }
            
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="success",
                duration_seconds=duration,
                records_processed=initial_rows,
                stats=stats,
                output_data=data_deduped.reset_index(drop=True)
            )
        
        except Exception as e:
            logger.error(f"Error en DeduplicatorAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
    
    def _count_fuzzy_duplicates(self, series: pd.Series, threshold: int) -> int:
        """Cuenta duplicados fuzzy en una serie"""
        count = 0
        seen = set()
        
        for i, val1 in enumerate(series):
            if pd.isna(val1) or str(val1) in seen:
                continue
            
            for val2 in series[i+1:]:
                if pd.isna(val2):
                    continue
                
                similarity = fuzz.ratio(str(val1), str(val2))
                if similarity >= threshold:
                    count += 1
                    seen.add(str(val2))
        
        return count
