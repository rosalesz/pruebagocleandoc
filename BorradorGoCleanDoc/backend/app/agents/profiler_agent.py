from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
import numpy as np
from scipy.stats import pearsonr
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ProfilerAgent(BaseAgent):
    """Perfilador estadístico de datos"""
    
    def __init__(self):
        super().__init__("profiler")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            initial_rows = len(data)
            config = config or {}
            
            # Estadísticas descriptivas
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            categorical_cols = data.select_dtypes(include=['object']).columns
            
            statistical_profile = {}
            for col in numeric_cols:
                statistical_profile[col] = {
                    'mean': float(data[col].mean()) if data[col].notna().any() else None,
                    'median': float(data[col].median()) if data[col].notna().any() else None,
                    'std': float(data[col].std()) if data[col].notna().any() else None,
                    'min': float(data[col].min()) if data[col].notna().any() else None,
                    'max': float(data[col].max()) if data[col].notna().any() else None,
                    'missing_count': int(data[col].isna().sum()),
                    'missing_percentage': round((data[col].isna().sum() / len(data)) * 100, 2)
                }
            
            # Análisis de correlación
            correlations = {}
            if len(numeric_cols) > 1:
                try:
                    for i, col1 in enumerate(numeric_cols):
                        for col2 in numeric_cols[i+1:]:
                            valid_data = data[[col1, col2]].dropna()
                            if len(valid_data) > 1:
                                corr, pvalue = pearsonr(valid_data[col1], valid_data[col2])
                                if abs(corr) > 0.5:  # Solo correlaciones significativas
                                    correlations[f'{col1}_vs_{col2}'] = {
                                        'correlation': round(corr, 3),
                                        'p_value': round(pvalue, 4)
                                    }
                except Exception as e:
                    logger.warning(f"Error calculando correlaciones: {str(e)}")
            
            # Data Quality Score (0-100)
            completeness = (1 - (data.isna().sum().sum() / (len(data) * len(data.columns)))) * 100
            uniqueness = 100 - ((data.duplicated().sum() / len(data)) * 100) if len(data) > 0 else 100
            consistency = 80  # Placeholder; en producción calcular basado en reglas
            
            data_quality_score = round((completeness + uniqueness + consistency) / 3, 2)
            
            stats = {
                'rows_analyzed': initial_rows,
                'columns_analyzed': len(data.columns),
                'data_quality_score': data_quality_score,
                'completeness_percentage': round(completeness, 2),
                'uniqueness_percentage': round(uniqueness, 2),
                'consistency_score': consistency,
                'statistical_profile': statistical_profile,
                'significant_correlations': correlations,
                'numeric_columns': len(numeric_cols),
                'categorical_columns': len(categorical_cols)
            }
            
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
            logger.error(f"Error en ProfilerAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
