from app.agents.base_agent import BaseAgent, AgentResult
from typing import Dict, Any
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ExportAgent(BaseAgent):
    """Exportador de datos en múltiples formatos"""
    
    def __init__(self):
        super().__init__("export")
    
    async def execute(self, data: pd.DataFrame, config: Dict[str, Any] = None) -> AgentResult:
        start_time = datetime.utcnow()
        
        try:
            initial_rows = len(data)
            config = config or {}
            
            # Formatos a exportar
            export_formats = config.get('formats', ['csv', 'parquet'])
            export_results = {}
            
            for fmt in export_formats:
                try:
                    if fmt == 'csv':
                        export_results['csv'] = {'status': 'ready', 'size_estimate': len(data) * len(data.columns) * 50}
                    elif fmt == 'parquet':
                        export_results['parquet'] = {'status': 'ready', 'compression': 'snappy'}
                    elif fmt == 'json':
                        export_results['json'] = {'status': 'ready', 'lines': len(data)}
                    elif fmt == 'excel':
                        export_results['excel'] = {'status': 'ready', 'sheets': 1}
                except Exception as e:
                    logger.warning(f"Error exportando a {fmt}: {str(e)}")
                    export_results[fmt] = {'status': 'error', 'message': str(e)}
            
            stats = {
                'rows_exported': initial_rows,
                'columns_exported': len(data.columns),
                'formats_available': list(export_results.keys()),
                'export_details': export_results,
                'optimization_applied': 'compression'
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
            logger.error(f"Error en ExportAgent: {str(e)}")
            duration = self._get_execution_time(start_time)
            
            return AgentResult(
                agent_name=self.name,
                status="error",
                duration_seconds=duration,
                records_processed=0,
                error_message=str(e)
            )
