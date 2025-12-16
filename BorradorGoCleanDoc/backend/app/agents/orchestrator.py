from typing import Dict, List, Any, Callable, Optional
import pandas as pd
from app.agents.base_agent import BaseAgent, AgentResult
from app.agents.validator_agent import ValidatorAgent
from app.agents.deduplicator_agent import DeduplicatorAgent
from app.agents.normalizer_agent import NormalizerAgent
from app.agents.anomaly_agent import AnomalyDetectorAgent
from app.agents.enricher_agent import EnricherAgent
from app.agents.profiler_agent import ProfilerAgent
from app.agents.export_agent import ExportAgent
import logging

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Orquestador de agentes - ejecuta pipeline secuencial"""
    
    def __init__(self):
        self.agents: List[BaseAgent] = [
            ValidatorAgent(),
            DeduplicatorAgent(),
            NormalizerAgent(),
            AnomalyDetectorAgent(),
            EnricherAgent(),
            ProfilerAgent(),
            ExportAgent()
        ]
    
    async def execute_pipeline(
        self, 
        data: pd.DataFrame, 
        config: Dict[str, Any] = None,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Ejecuta pipeline completo de agentes
        
        Args:
            data: DataFrame de entrada
            config: Configuración para los agentes
            progress_callback: Callback para reportar progreso
            
        Returns:
            Resultado consolidado con stats de todos los agentes
        """
        config = config or {}
        current_data = data.copy()
        all_results = {}
        total_duration = 0
        
        for i, agent in enumerate(self.agents):
            try:
                logger.info(f"Ejecutando agente: {agent.name}")
                
                # Reportar inicio del agente
                if progress_callback:
                    await progress_callback({
                        'type': 'agent_started',
                        'agent': agent.name,
                        'index': i,
                        'total': len(self.agents)
                    })
                
                # Ejecutar agente
                agent_config = config.get(agent.name, {})
                result: AgentResult = await agent.execute(current_data, agent_config)
                
                all_results[agent.name] = {
                    'status': result.status,
                    'duration_seconds': result.duration_seconds,
                    'records_processed': result.records_processed,
                    'stats': result.stats,
                    'error': result.error_message
                }
                
                total_duration += result.duration_seconds
                
                # Reportar completion del agente
                if progress_callback:
                    await progress_callback({
                        'type': 'agent_completed',
                        'agent': agent.name,
                        'duration': result.duration_seconds,
                        'stats': result.stats
                    })
                
                # Si hay error, detener pipeline
                if result.status == "error":
                    logger.error(f"Error en agente {agent.name}: {result.error_message}")
                    break
                
                # Usar salida del agente como entrada del siguiente
                if result.output_data is not None:
                    current_data = result.output_data
            
            except Exception as e:
                logger.error(f"Error ejecutando agente {agent.name}: {str(e)}")
                all_results[agent.name] = {
                    'status': 'error',
                    'error': str(e)
                }
                break
        
        # Compilar resultados finales
        final_result = {
            'success': all(r.get('status') == 'success' for r in all_results.values()),
            'total_duration_seconds': total_duration,
            'agent_results': all_results,
            'final_data': current_data,
            'final_record_count': len(current_data) if current_data is not None else 0
        }
        
        # Reportar completion de pipeline
        if progress_callback:
            await progress_callback({
                'type': 'pipeline_completed',
                'result': final_result
            })
        
        return final_result
